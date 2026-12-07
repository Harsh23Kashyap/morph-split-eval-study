"""Development-slice baseline: draws 0 to 2, splits 0 to 2, new test size 20 percent. Runs before the seal."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import segsplit  # noqa: E402
from prt import integrity  # noqa: E402

DATA = os.path.join(PKG, "..", "..", "cache", "repos", "canonical-segmentation", "indonesian")
OUT = os.path.join(PKG, "results", "dev")


def main():
    items = segsplit.load_surface(DATA)
    os.makedirs(os.path.join(OUT, "models"), exist_ok=True)
    progress = os.path.join(OUT, "progress.jsonl")
    cells = []
    for d in range(3):
        for s in range(3):
            cell = segsplit.run_cell(items, 0.2, d, s, os.path.join(OUT, "models"))
            integrity.append_progress(progress, cell)
            cells.append(cell)
    with integrity.open_new(os.path.join(OUT, "dev-cells.json")) as f:
        json.dump({"n_items": len(items), "cells": cells}, f, indent=1)


if __name__ == "__main__":
    main()
