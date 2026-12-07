"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    analysis = json.load(open(os.path.join(PKG, "results", "extension", "analysis.json")))
    for k, v in data["summary"].items():
        if analysis[k] != v:
            problems.append(f"summary {k} differs from analysis.json")
    draws = json.load(open(os.path.join(PKG, "results", "extension", "draws.json")))["draws"]
    if len(draws) != len(data["draws"]):
        problems.append("draw count differs from draws.json")
    for src, d in zip(draws, data["draws"]):
        if src["draw_seed"] != d["seed"] or src["new_test_n"] != d["new_test_n"]:
            problems.append(f"draw {d['seed']}: seed or size differs")
        for strat in ("random", "adversarial"):
            for k, v in d[strat].items():
                if src["strategies"][strat][k] != v:
                    problems.append(f"draw {d['seed']} {strat} {k} differs")
        if abs(src["strategies"]["adversarial"]["reweighted_abs_error"] - src["strategies"]["random"]["raw_abs_error"] - d["d"]) > 1e-12:
            problems.append(f"draw {d['seed']}: D differs")
    if abs(sum(d["d"] for d in data["draws"]) / len(data["draws"]) - analysis["mean_diff"]) > 1e-9:
        problems.append("mean of projected D differs from analysis.json mean_diff")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
