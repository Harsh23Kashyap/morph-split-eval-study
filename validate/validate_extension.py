"""Independent validator for the sealed extension.

Reads results/extension/draws.json, progress.jsonl, analysis.json, secondary.json and results/freeze.json.
Recomputes the primary endpoint from PROTOCOL.md (Primary endpoint, Analysis plan) using only the standard
library; does not import any module from src/ or scripts/. Writes results/extension-validation.json.
"""
import copy
import hashlib
import json
import math
import os
import statistics as st
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(PKG, "results", "extension")
OUT = os.path.join(PKG, "results", "extension-validation.json")
SEEDS = list(range(100, 130))
N_ITEMS = 7720
NEW_TEST_N = round(0.2 * N_ITEMS)  # 1544
RESIDUAL_N = N_ITEMS - NEW_TEST_N  # 6176
MARGIN = 0.02
T_CRIT = 2.045  # two-sided 95 percent, 29 degrees of freedom
TOL = 1e-9
STRATS = ("random", "adversarial", "holdout")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(name):
    with open(os.path.join(EXT, name)) as f:
        return json.load(f)


def close(a, b, tol=TOL):
    return a is not None and b is not None and abs(a - b) <= tol


def is_count(rate, n):
    k = rate * n
    return abs(k - round(k)) < 1e-6


def recompute(draws):
    diffs, mech, dropped = [], [], 0
    for d in draws:
        a, r = d["strategies"]["adversarial"], d["strategies"]["random"]
        u = d["u_hat"]
        if a["eval_seen_f1"] is None or a["eval_unseen_f1"] is None:
            dropped += 1
        else:
            rew = (1 - u) * a["eval_seen_f1"] + u * a["eval_unseen_f1"]
            diffs.append(abs(rew - a["new_test_f1"]) - abs(r["eval_f1"] - r["new_test_f1"]))
        mech.append(a["eval_unseen_rate"] - a["new_test_unseen_rate"])
    n = len(diffs)
    mean, sd = st.mean(diffs), st.stdev(diffs)
    half = T_CRIT * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    if dropped > 6:
        verdict = "inconclusive"
    elif hi < MARGIN:
        verdict = "supported"
    elif lo >= MARGIN:
        verdict = "not supported"
    else:
        verdict = "inconclusive"
    sec = {s: st.mean(abs(d["strategies"][s]["eval_f1"] - d["strategies"][s]["new_test_f1"]) for d in draws)
           for s in STRATS}
    return {"n": n, "n_dropped": dropped, "mean_diff": mean, "sd": sd, "ci95": [lo, hi], "verdict": verdict,
            "mechanism_mean": st.mean(mech), "mechanism_pass": st.mean(mech) > 0, "secondary_raw_abs_error": sec,
            "diffs": diffs}


def eval_size(draws):
    rates = [d["u_hat"] for d in draws] + [d["strategies"][s]["eval_unseen_rate"] for d in draws
                                           for s in ("random", "adversarial")]
    for n in (round(0.1 * RESIDUAL_N), round(0.1 * RESIDUAL_N) - 1, round(0.1 * RESIDUAL_N) + 1):
        if all(is_count(x, n) for x in rates):
            return n
    return None


def validate(doc, progress, analysis, secondary):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    draws = doc["draws"]
    check("n_items is 7720", doc.get("n_items") == N_ITEMS, str(doc.get("n_items")))
    seeds = [d["draw_seed"] for d in draws]
    check("draw seeds are exactly 100 to 129 in order", seeds == SEEDS, "%d draws" % len(seeds))
    check("progress.jsonl equals draws.json record by record", progress == draws,
          "%d progress lines vs %d draws" % (len(progress), len(draws)))
    check("every draw has all three strategies", all(set(d["strategies"]) == set(STRATS) for d in draws))
    check("new test size is 20 percent (1544) in every draw", all(d["new_test_n"] == NEW_TEST_N for d in draws))

    m = eval_size(draws)
    check("eval and reference unseen rates are integer counts over one eval size", m is not None, "eval size %s" % m)
    nt_ok = all(is_count(d["strategies"][s]["new_test_unseen_rate"], NEW_TEST_N) for d in draws for s in STRATS)
    check("new-test unseen rates are integer counts over 1544", nt_ok)

    vals = [v for d in draws for s in STRATS for k, v in d["strategies"][s].items()
            if k.endswith("f1") and v is not None]
    check("all F1 values in [0, 1]", all(0 <= v <= 1 for v in vals), "%d values" % len(vals))

    bad_raw = [d["draw_seed"] for d in draws for s in STRATS
               if not close(d["strategies"][s]["raw_abs_error"],
                            abs(d["strategies"][s]["eval_f1"] - d["strategies"][s]["new_test_f1"]))]
    check("raw_abs_error equals |eval_f1 - new_test_f1|", not bad_raw, "mismatched draws %s" % bad_raw[:5])

    bad_rew = []
    for d in draws:
        for s in ("random", "adversarial"):
            x = d["strategies"][s]
            rew = (1 - d["u_hat"]) * x["eval_seen_f1"] + d["u_hat"] * x["eval_unseen_f1"]
            if not (close(x["reweighted_eval"], rew) and close(x["reweighted_abs_error"], abs(rew - x["new_test_f1"]))):
                bad_rew.append((d["draw_seed"], s))
    check("reweighted estimate equals (1 - u) seen F1 + u unseen F1", not bad_rew, "mismatched %s" % bad_rew[:5])

    hold = all(d["strategies"]["holdout"]["eval_unseen_rate"] == 1.0 and
               d["strategies"]["holdout"]["reweighted_eval"] is None for d in draws)
    check("holdout eval sets are 100 percent unseen with no reweighted estimate", hold)

    lab = sum(d["strategies"]["adversarial"]["split_tv"] > d["strategies"]["random"]["split_tv"] for d in draws)
    check("adversarial split TV exceeds random split TV in every draw (label identity)", lab == len(draws),
          "%d of %d" % (lab, len(draws)))

    rc = recompute(draws)
    prim = all([rc["n"] == analysis["n"], rc["n_dropped"] == analysis["n_dropped"],
                close(rc["mean_diff"], analysis["mean_diff"]), close(rc["sd"], analysis["sd"]),
                close(rc["ci95"][0], analysis["ci95"][0]), close(rc["ci95"][1], analysis["ci95"][1]),
                rc["verdict"] == analysis["verdict"]])
    check("recomputed primary endpoint matches analysis.json", prim,
          "mean D %.6f, CI [%.6f, %.6f], n %d, dropped %d, verdict %s" % (
              rc["mean_diff"], rc["ci95"][0], rc["ci95"][1], rc["n"], rc["n_dropped"], rc["verdict"]))
    check("mechanism check matches analysis.json",
          close(rc["mechanism_mean"], analysis["mechanism_mean"]) and rc["mechanism_pass"] == analysis["mechanism_pass"],
          "mean %.6f" % rc["mechanism_mean"])
    check("secondary raw errors match analysis.json and secondary.json",
          all(close(rc["secondary_raw_abs_error"][s], analysis["secondary_raw_abs_error"][s]) and
              close(rc["secondary_raw_abs_error"][s], secondary[s]["raw_abs_error"]) for s in STRATS))
    sec_means = all(close(st.mean(d["strategies"][s][k] for d in draws), secondary[s][k])
                    for s in STRATS for k in ("eval_f1", "new_test_f1", "eval_unseen_rate", "new_test_unseen_rate"))
    check("secondary means (eval F1, new-test F1, unseen rates) match secondary.json", sec_means)
    check("secondary.json reports 30 draws", secondary.get("n_draws") == len(SEEDS))
    passed = all(c["ok"] for c in checks)
    return passed, checks, rc


def corruptions(doc):
    out = []
    d = copy.deepcopy(doc)
    d["draws"][0], d["draws"][1] = d["draws"][1], d["draws"][0]
    out.append(("reorder: swap draws 100 and 101", d))
    d = copy.deepcopy(doc)
    d["draws"][5]["strategies"]["adversarial"]["eval_seen_f1"] += 0.01
    out.append(("score change: adversarial seen F1 of draw 105 plus 0.01", d))
    d = copy.deepcopy(doc)
    d["draws"][7]["strategies"]["random"]["eval_f1"] -= 0.005
    out.append(("score change: random eval F1 of draw 107 minus 0.005", d))
    d = copy.deepcopy(doc)
    d["draws"][29] = copy.deepcopy(d["draws"][28])
    d["draws"][29]["draw_seed"] = 129
    out.append(("membership change: draw 129 replaced by a copy of draw 128", d))
    d = copy.deepcopy(doc)
    d["draws"].pop(12)
    out.append(("membership change: draw 112 removed", d))
    d = copy.deepcopy(doc)
    s = d["draws"][3]["strategies"]
    s["random"], s["adversarial"] = s["adversarial"], s["random"]
    out.append(("label flip: random and adversarial swapped in draw 103", d))
    return out


def main():
    files = ["results/extension/draws.json", "results/extension/progress.jsonl",
             "results/extension/analysis.json", "results/extension/secondary.json", "PROTOCOL.md"]
    inputs = {f: sha(os.path.join(PKG, f)) for f in files}
    doc = load("draws.json")
    with open(os.path.join(EXT, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    analysis, secondary = load("analysis.json"), load("secondary.json")
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        freeze = json.load(f)

    passed, checks, rc = validate(doc, progress, analysis, secondary)
    proto_ok = freeze["files"]["PROTOCOL.md"] == inputs["PROTOCOL.md"]
    checks.append({"name": "PROTOCOL.md sha256 matches results/freeze.json", "ok": proto_ok,
                   "detail": inputs["PROTOCOL.md"]})
    passed = passed and proto_ok

    tests = []
    for name, bad in corruptions(doc):
        ok, cks, _ = validate(bad, progress, analysis, secondary)
        tests.append({"name": name, "rejected": not ok,
                      "failed_checks": [c["name"] for c in cks if not c["ok"]]})
    passed = passed and all(t["rejected"] for t in tests)

    rec = {"validator": "validate/validate_extension.py", "inputs": inputs, "passed": passed, "checks": checks,
           "corruption_tests": tests,
           "recomputed": {"primary_endpoint": rc["mean_diff"], "sd": rc["sd"], "ci95": rc["ci95"], "n": rc["n"],
                          "n_dropped": rc["n_dropped"], "verdict": rc["verdict"],
                          "mechanism_mean": rc["mechanism_mean"],
                          "secondary_raw_abs_error": rc["secondary_raw_abs_error"]}}
    if os.path.exists(OUT):
        sys.exit("results/extension-validation.json exists; a validation record is never overwritten")
    with open(OUT, "w") as f:
        json.dump(rec, f, indent=1)
    print("passed" if passed else "FAILED", "| checks %d of %d ok | corruptions rejected %d of %d" % (
        sum(c["ok"] for c in checks), len(checks), sum(t["rejected"] for t in tests), len(tests)))


if __name__ == "__main__":
    main()
