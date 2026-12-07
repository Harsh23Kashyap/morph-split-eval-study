# scripts

- run_dev.py: development-slice baseline (draws 0 to 2), run before the seal; writes results/dev/.
- run_extension.py: sealed extension, draws 100 to 129; refuses to start if the seal is broken or results exist.
- analyze_extension.py: primary analysis fixed in PROTOCOL.md; writes results/extension/analysis.json.
- rerun_clean.py: clean rerun into results/rerun/, leaving results/extension/ unchanged.

Run from the package folder with environment/.venv/bin/python -B. All read the data from ../../cache/repos/canonical-segmentation/indonesian.
