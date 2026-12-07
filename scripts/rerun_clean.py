"""Clean rerun of the sealed extension (draws 100 to 129) into results/rerun/, leaving results/extension/ untouched.

Run with python -B and PYTHONDONTWRITEBYTECODE=1 in the existing locked environment.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import segsplit  # noqa: E402
import analyze_extension  # noqa: E402
from prt import integrity  # noqa: E402

DATA = os.path.join(PKG, "..", "..", "cache", "repos", "canonical-segmentation", "indonesian")
OUT = os.path.join(PKG, "results", "rerun")


def main():
    broken = integrity.check_seal(PKG)
    if broken:
        sys.exit("seal check failed: %s" % broken)
    if os.path.exists(os.path.join(OUT, "draws.json")):
        sys.exit("results/rerun/draws.json exists; refusing to overwrite")
    items = segsplit.load_surface(DATA)
    if len(items) != 7720:
        sys.exit("expected 7720 word types, found %d" % len(items))
    os.makedirs(OUT, exist_ok=True)
    draws = []
    with tempfile.TemporaryDirectory() as work:
        for d in range(100, 130):
            draws.append(segsplit.run_draw(items, d, work))
    with integrity.open_new(os.path.join(OUT, "draws.json")) as f:
        json.dump({"n_items": len(items), "draws": draws}, f, indent=1)
    with integrity.open_new(os.path.join(OUT, "analysis.json")) as f:
        json.dump(analyze_extension.analyze(draws), f, indent=1)


if __name__ == "__main__":
    main()
