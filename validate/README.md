# validate

- validate_extension.py: standard-library validator that recomputes the primary endpoint from results/extension/ and PROTOCOL.md without importing src/ or scripts/; writes results/extension-validation.json once.
- compare_rerun.py: compares results/rerun/ with results/extension/ under the PROTOCOL.md tolerance (mean D within 0.001, same verdict); writes results/rerun.json once.

Run from the package folder: `python3 -B validate/validate_extension.py`.
