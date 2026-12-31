# Data partitioning and eval error in CRF morphological segmentation (Indonesian)

[Study website](https://harsh23kashyap.github.io/morph-split-eval-study/)

An independent study of Liu and Dorr, "The Effect of Data Partitioning Strategy on Model Generalizability: A Case Study of Morphological Segmentation", NAACL 2024 (https://aclanthology.org/2024.naacl-long.157); not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

## Question

The paper finds that adversarial splits give lower eval scores than random splits. This study asks whether the share of eval words with a morpheme unseen in training explains why adversarial eval sets underestimate F1 on new test samples, using the paper's CRF branch on Indonesian only.

## Finding

Over 30 of 30 sealed draws (seeds 100 to 129, 0 dropped), a morpheme-coverage reweighted adversarial eval estimate had a mean absolute error of 0.0182 against new-test F1. The control, the raw eval F1 of a random split of the same residual, had a mean absolute error of 0.0225. The paired difference averaged -0.0043 with a 95 percent interval of [-0.0112, 0.0026], below the preregistered 0.02 margin, so the non-inferiority hypothesis is supported.

Main limit: the raw adversarial eval error was already 0.0188 before reweighting, so this run does not show that the reweighting is what makes the estimate good. The reweighted estimate was worse than the control in 11 of 30 draws.

## What was reproduced, extended and built

- Reproduced in part: adversarial splits lower eval F1 (0.9174 vs 0.9372 on our development slice), the same direction as the paper's 0.67 vs 0.80. Not reproduced: the paper's random-above-adversarial ordering on new test data (paper 0.65 vs 0.59 over 19 languages; ours 0.9166 vs 0.9151 over 30 draws). Our data are 7,720 Indonesian types, 2.2 times the paper's 3,500, with one new-test size of 20 percent and our own hill-climb adversarial search, since the paper does not publish its procedure.
- Extended and measured: the morpheme-coverage reweighting, sealed in PROTOCOL.md before the run, then validated by a separate validator (18 of 18 checks, 6 of 6 planted corruptions rejected) and a clean rerun (1021 of 1021 draw fields identical).
- Built: a one-page site (website/) with a draw bench: a list of the 30 draws, a strip chart of the paired difference against the margin, a compare picker and a draw slip export that website/tools/check_export.py accepts only if it matches the site data.

## Run it

From this folder (the toolkit sits at ../../toolkit and the data cache at ../../cache):

```
cd environment && uv sync --python 3.12 && cd ..
git clone https://github.com/ryancotterell/canonical-segmentation ../../cache/repos/canonical-segmentation
git -C ../../cache/repos/canonical-segmentation checkout 427be91b8cc9f15c043261645e43445d09031dd9
cd tests && ../environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider . && cd ..
python3 -B validate/validate_extension.py
python3 -B validate/compare_rerun.py
environment/.venv/bin/python -B scripts/rerun_clean.py
```

The validator, the rerun comparison and the clean rerun each refuse to overwrite an existing record, so on this copy they exit with that message and the saved records in results/ are the evidence. To repeat them, work on a fresh copy without those records. The sealed run took 153.1 s of wall time.

Site:

```
cd website && npm ci && npm run build && npm run check
npm run preview
```

SITE_BASE sets the base path (default ./). Preview binds 127.0.0.1.

## Evidence labels

- Primary result: actual local execution, locally frozen, separately implemented local validation, clean rerun.
- Site: locally QA checked (40 of 40 checks), awaiting deployment.
- Other languages, new-test sizes and the paper's seq2seq models: unrun.

## Limits

One language, one new-test size, one CRF configuration, our own split search. Draws resample the same 7,720 types, so they are not disjoint. Secondary means were computed after the run and were not sealed. The data source states no license, so this repository holds only aggregate scores and per-draw metrics, never the word lists.

## Licenses and credits

Our code is MIT (LICENSE). Dependencies and design credits are in THIRD_PARTY_NOTICES.md; data terms in DATA_AND_LICENSES.md. The paper is CC BY 4.0 on the ACL Anthology.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
