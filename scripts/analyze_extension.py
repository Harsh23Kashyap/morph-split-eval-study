"""Primary analysis fixed in PROTOCOL.md. Reads results/extension/draws.json, writes results/extension/analysis.json."""
import json
import math
import os
import statistics as st
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

MARGIN = 0.02
T_975 = {29: 2.045}


def analyze(draws):
    diffs = [d["strategies"]["adversarial"]["reweighted_abs_error"] - d["strategies"]["random"]["raw_abs_error"]
             for d in draws if d["strategies"]["adversarial"]["reweighted_abs_error"] is not None]
    mech = [d["strategies"]["adversarial"]["eval_unseen_rate"] - d["strategies"]["adversarial"]["new_test_unseen_rate"]
            for d in draws]
    secondary = {s: st.mean(d["strategies"][s]["raw_abs_error"] for d in draws) for s in ("random", "adversarial", "holdout")}
    n = len(diffs)
    mean, sd = st.mean(diffs), st.stdev(diffs)
    t = T_975.get(n - 1, 1.96)
    lo, hi = mean - t * sd / math.sqrt(n), mean + t * sd / math.sqrt(n)
    if hi < MARGIN:
        verdict = "supported"
    elif lo >= MARGIN:
        verdict = "not supported"
    else:
        verdict = "inconclusive"
    return {"n": n, "n_dropped": len(draws) - n, "mean_diff": mean, "sd": sd, "ci95": [lo, hi], "margin": MARGIN,
            "verdict": verdict, "mechanism_mean": st.mean(mech), "mechanism_pass": st.mean(mech) > 0,
            "secondary_raw_abs_error": secondary}


def main():
    src = os.path.join(PKG, "results", "extension", "draws.json")
    with open(src) as f:
        draws = json.load(f)["draws"]
    with integrity.open_new(os.path.join(PKG, "results", "extension", "analysis.json")) as f:
        json.dump(analyze(draws), f, indent=1)


if __name__ == "__main__":
    main()
