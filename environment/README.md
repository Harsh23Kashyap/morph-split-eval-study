# Environment

Python 3.12.13 managed by uv 0.11.31 (Homebrew, aarch64 macOS). Pins live in environment/pyproject.toml and environment/uv.lock.

Fresh machine:

```
cd environment
uv sync --python 3.12
```

Data: clone https://github.com/ryancotterell/canonical-segmentation at commit 427be91b8cc9f15c043261645e43445d09031dd9 into ../../cache/repos/canonical-segmentation (13 MB). The files carry no license, so they are read in place and never copied into this package.

Tests: `cd tests && ../environment/.venv/bin/python -m pytest -q .`
