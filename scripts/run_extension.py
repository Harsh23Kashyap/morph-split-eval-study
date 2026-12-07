"""Sealed extension runner: draws 100 to 129. Refuses to start if the seal is broken or results exist."""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import segsplit  # noqa: E402
from prt import integrity  # noqa: E402

DATA = os.path.join(PKG, "..", "..", "cache", "repos", "canonical-segmentation", "indonesian")
OUT = os.path.join(PKG, "results", "extension")
DRAWS = range(100, 130)
EXPECTED_ITEMS = 7720


def main():
    broken = integrity.check_seal(PKG)
    if broken:
        sys.exit("seal check failed: %s" % broken)
    if os.path.exists(os.path.join(OUT, "draws.json")):
        sys.exit("results/extension/draws.json exists; refusing to overwrite")
    items = segsplit.load_surface(DATA)
    if len(items) != EXPECTED_ITEMS:
        sys.exit("expected %d word types, found %d" % (EXPECTED_ITEMS, len(items)))
    os.makedirs(OUT, exist_ok=True)
    progress = os.path.join(OUT, "progress.jsonl")
    draws = []
    with tempfile.TemporaryDirectory() as work:
        for d in DRAWS:
            rec = segsplit.run_draw(items, d, work)
            integrity.append_progress(progress, rec)
            draws.append(rec)
    with integrity.open_new(os.path.join(OUT, "draws.json")) as f:
        json.dump({"n_items": len(items), "draws": draws}, f, indent=1)


if __name__ == "__main__":
    main()
