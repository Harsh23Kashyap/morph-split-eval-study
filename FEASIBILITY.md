# Feasibility

## Tools

- Python 3.12.13 (uv-managed), uv 0.11.31.
- python-crfsuite 0.9.12 (MIT), numpy 2.2.6, pytest 8.4.2. Lockfile environment/uv.lock, sha256 3c49b81774c2469f12a8c8e124afad38ed273f55f506819f5258eb78887650c0.
- Install commands used: `uv lock --python 3.12` then `uv sync --python 3.12`, with UV_CACHE_DIR set to the shared cache.

## Inputs

- canonical-segmentation, commit 427be91b8cc9f15c043261645e43445d09031dd9, cloned with `git clone --depth 1` into the shared cache. Indonesian file sha256 examples: indonesian/dev0 d231909bda9e31ae2d095acae8a471eadd121697a4aeacf6c7f60eb6fab60fa7, indonesian/dev1 df1845d04af7210299d49d81d5a35fe1ab57631b4ea6fa186b6131e00c4cb318. No license stated; local use only.
- 7,720 of 10,119 Indonesian types have segments that concatenate to the word and are used as surface segmentations. The runner stops if the count differs.

## Preflight

- 7 of 7 unit tests pass (tests/test_segsplit.py).
- One cell (2 CRFs) takes 3.6 s; the 9-cell development baseline took 30.6 s. One extension draw trains 3 CRFs; 30 draws are estimated at under 5 minutes. Estimate, not measured.
- Mexican polysynthetic data host returned HTTP 503 on 2026-12-02; those languages are out of scope.
