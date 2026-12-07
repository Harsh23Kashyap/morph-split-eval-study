"""Compare the clean rerun (results/rerun/) with the sealed run (results/extension/) by PROTOCOL.md Rerun tolerance.

Rule: mean D within 0.001 and the same verdict. Every per-draw field is also compared exactly and reported.
Writes results/rerun.json. Standard library only.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PKG, "results", "rerun.json")


def load(*p):
    with open(os.path.join(PKG, *p)) as f:
        return json.load(f)


def flatten(x, prefix=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flatten(v, "%s/%s" % (prefix, k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flatten(v, "%s/%d" % (prefix, i))
    else:
        yield prefix, x


def main():
    a0, a1 = load("results", "extension", "analysis.json"), load("results", "rerun", "analysis.json")
    d0 = dict(flatten(load("results", "extension", "draws.json")))
    d1 = dict(flatten(load("results", "rerun", "draws.json")))
    diffs = []
    if set(d0) != set(d1):
        diffs.append({"field": "draws.json keys", "original": len(d0), "rerun": len(d1)})
    exact_draw_fields = sum(1 for k in d0 if k in d1 and d0[k] == d1[k])
    for k in sorted(set(d0) & set(d1)):
        if d0[k] != d1[k]:
            diffs.append({"field": "draws.json#" + k, "original": d0[k], "rerun": d1[k]})
    md = abs(a0["mean_diff"] - a1["mean_diff"])
    tol_ok = md <= 0.001 and a0["verdict"] == a1["verdict"]
    if a0["verdict"] != a1["verdict"]:
        diffs.append({"field": "analysis.json#/verdict", "original": a0["verdict"], "rerun": a1["verdict"]})
    rec = {
        "label": "clean rerun",
        "environment": "existing locked environment (environment/uv.lock, environment/.venv), no new build; "
                       "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, UV_NO_CACHE=1; "
                       "fresh temporary CRF model directory",
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
            "PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 UV_NO_CACHE=1 "
            "./environment/.venv/bin/python -B "
            "./scripts/rerun_clean.py",
            "python3 -B validate/compare_rerun.py",
        ],
        "output_dir": "results/rerun/",
        "methods_rerun": ["random", "adversarial", "holdout", "random reference split (u_hat)",
                          "reweighted adversarial estimate", "random-split raw eval control"],
        "compared": ["analysis.json#/mean_diff", "analysis.json#/verdict", "draws.json (every field, exact)"],
        "excluded_fields": ["timings (none recorded in draws.json)", "progress.jsonl (not written by the rerun)"],
        "tolerances": {"analysis.json#/mean_diff": 0.001, "analysis.json#/verdict": "exact"},
        "original": {"mean_diff": a0["mean_diff"], "ci95": a0["ci95"], "verdict": a0["verdict"]},
        "rerun": {"mean_diff": a1["mean_diff"], "ci95": a1["ci95"], "verdict": a1["verdict"]},
        "mean_diff_abs_difference": md,
        "draw_fields_exact": "%d of %d" % (exact_draw_fields, len(d0)),
        "matched": tol_ok,
        "bitwise_identical_draws": not [x for x in diffs if x["field"].startswith("draws.json")],
        "differences": diffs[:50],
        "n_differences": len(diffs),
    }
    if os.path.exists(OUT):
        sys.exit("results/rerun.json exists; the first rerun record is never edited")
    with open(OUT, "w") as f:
        json.dump(rec, f, indent=1)
    print("matched" if tol_ok else "NOT matched", "| |delta mean D| %.3g | exact fields %s" % (
        md, rec["draw_fields_exact"]))


if __name__ == "__main__":
    main()
