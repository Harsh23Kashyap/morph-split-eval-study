# Protocol: does morpheme coverage explain the adversarial eval-set bias?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`. The development slice (draw seeds 0 to 2) ran before the seal; every look is listed in results/exposure-ledger.md. The baseline verdict was fail on the paper's new-test ordering (BASELINE_FIDELITY.md).

## Question

For a CRF segmenter on Indonesian, adversarial residual splits give eval F1 below new-test F1 (development slice: 0.9174 vs 0.9276) while random splits give eval F1 above it (0.9372 vs 0.9272). Is the adversarial underestimate explained by the eval set holding more words with morphemes unseen in training than the new test set holds?

## Hypothesis

After reweighting adversarial eval F1 on seen-morpheme and unseen-morpheme words to the unseen rate of a random reference split, its absolute error against new-test F1 is no more than 0.02 F1 worse than the raw absolute error of the random-split eval estimate.

## Data

Indonesian word types from https://github.com/ryancotterell/canonical-segmentation at commit 427be91b8cc9f15c043261645e43445d09031dd9, restricted to the 7,720 types whose segments concatenate back to the word. No license is stated; the files are read from the shared cache and not redistributed. Only aggregate scores are published.

## Evaluation cohort

30 draws, draw seeds 100 to 129, fixed now. Each draw: an adversarial new test sample of 20 percent (seed 5000 + d), a random reference split of the residual (seed 6000 + d), and one 9:1 residual split per strategy (seed 7000 + d). The development slice used draw seeds 0 to 2 with seed offsets 1000, 2000 and 97 times d plus split; no cohort seed was used before the seal. Every draw resamples from the same 7,720 types, so draws are independent resamples, not disjoint subsets.

## Methods

src/segsplit.py, run by scripts/run_extension.py and scored by scripts/analyze_extension.py.

- CRF: python-crfsuite 0.9.12, BMES labels plus START and END, character n-gram features up to length 4 left and right, c1 0.1, c2 0.01, 100 iterations.
- Splits: random; adversarial by a seeded swap hill climb (3,000 proposals) maximizing total variation distance between morpheme count distributions, which equals 1-Wasserstein distance under the discrete metric; holdout, which fills the eval set with every word containing a held-out morpheme type.
- Metric: micro F1 over morpheme spans.
- Reweighted estimate: (1 - u) times eval F1 on seen-morpheme words plus u times eval F1 on unseen-morpheme words, where u is the unseen rate of the random reference split's eval set against its training set. u uses residual labels only; new-test labels are never used in the estimate.
- Mechanism check: mean over draws of (adversarial eval unseen rate minus new-test unseen rate against the same training set) must be above 0. If it is not, the primary result is reported but labelled as not supported by the mechanism.

## Control

The raw eval F1 of a random split of the same residual, which is the estimate the paper recommends and uses the same data and model. It is the strongest equally informed estimator: it sees the same residual and labels and no new-test labels.

## Primary endpoint

Per draw: D = |reweighted adversarial eval estimate minus adversarial new-test F1| minus |random eval F1 minus random new-test F1|. Target: upper bound of the two-sided 95 percent t interval of mean D below 0.02.

## Analysis plan

- Independent unit: the draw (30). Strategies within a draw share the new test sample and are paired.
- Clustering: none beyond the draw; one split per strategy per draw.
- Minimum detectable effect and sample size: development cells gave an SD of eval minus new-test F1 of 0.020 to 0.025. Taking a paired SD of 0.0355 (square root of 2 times 0.0251), one-sided alpha 0.05 and power 0.9 at margin 0.02 gives n = ((1.645 + 1.282) times 0.0355 / 0.02) squared = 27 draws; 30 are run. At margin 0.01 the same calculation gives 109 draws, which is why the margin is 0.02 (results/dev/power-check.txt).
- Discordant-pair floor: not applicable (continuous endpoint). Draws where the reweighted estimate is undefined (no seen or no unseen eval word) are dropped and counted; more than 6 of 30 dropped makes the result inconclusive.
- Equivalence margin: 0.02 F1.
- Method: mean D with t interval (critical value 2.045 at 29 degrees of freedom).
- Verdict: supported if the upper bound is below 0.02; not supported if the lower bound is at or above 0.02; inconclusive otherwise.
- Seeds: listed under Evaluation cohort.

## Secondary measures

- Mean raw absolute eval error per strategy (random, adversarial, holdout), as a dose response across split strength.
- Mean unseen-morpheme rates of eval and new-test sets per strategy.
- Mean new-test F1 per strategy, to restate the baseline ordering on the cohort.

## Costs

About 90 CRF trainings on 5,558 words each; estimated under 5 minutes on one laptop CPU core, run through `prt heavy`. No GPU, no network during the run.

## Rerun tolerance

The pipeline is seeded; python-crfsuite training is expected to be deterministic for fixed input order, which has not been checked. A clean rerun must reproduce mean D within 0.001 and the same verdict.

## Failure handling

The runner stops if the seal is broken, if results/extension/draws.json exists, or if the word-type count is not 7,720. A crash keeps progress.jsonl and the receipt; a rerun goes to a new directory with an AMENDMENT-1.md stating the reason. No draw is dropped except by the undefined-estimate rule above.

## Validation scope

The result covers one language, one new-test size (20 percent), one CRF configuration and our own split search. It says nothing about the seq2seq models, other languages or the paper's exact adversarial procedure.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`, then `environment/.venv/bin/python scripts/analyze_extension.py` from the package.
- Other languages and new-test sizes; the paper's seq2seq models.
- Novelty search beyond the paper's own references.
