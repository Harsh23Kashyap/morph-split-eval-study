# Baseline fidelity

Written on 2026-12-02 before the development-slice baseline ran. One smoke cell (draw 0, split 0) ran first to time the pipeline; it is logged in results/exposure-ledger.md and is part of the development slice below.

## Reported

Liu and Dorr, NAACL 2024, Table 4 (adversarially drawn new test samples, mean over 19 languages, 5 sample sizes, 10 draws and 3 splits each): CRF trained on random splits scores 0.80 F1 on eval sets and 0.65 on new test samples; CRF trained on adversarial splits scores 0.67 and 0.59. The ordering tested here is random above adversarial on new test samples, plus the eval to new test drop being positive for both strategies. Table 6 reports a significant positive strategy coefficient for Indonesian (0.29, p < 0.001), so Indonesian is a language where the paper says random splits do better.

The paper releases no outputs, logs, predictions or checkpoints, so this baseline is a reimplementation run, not a replay.

## Ours

- Language: Indonesian only. Data: the 7,720 of 10,119 word types in the canonical-segmentation files (commit 427be91) whose segments concatenate back to the word, used as surface segmentations. The paper's Indonesian set has 3,500 types (Table 2) from a source we could not match exactly.
- New test size: 20 percent only (paper: 10 to 50 percent). Draws: 3 new-test draws by 3 residual splits per strategy, 9 cells (paper: 10 by 3 per size).
- Adversarial partitions: seeded swap hill climb, 3,000 proposals, maximizing total variation distance between train and test morpheme count distributions. The paper names Wasserstein distance and cites Søgaard et al. 2021 without giving the search procedure.
- CRF: python-crfsuite 0.9.12, BMES plus START and END labels, character n-gram features up to length 4 on each side, c1 0.1, c2 0.01, 100 iterations. The paper gives no CRF hyperparameters.
- Metric: micro F1 over morpheme spans. The paper says F1 without naming the unit.

## Tolerance

Fixed before running. Absolute F1 is not expected to match, because the data size, feature set and hyperparameters differ.

- Pass: mean new-test F1 for random splits minus adversarial splits is above 0 over the 9 cells, and mean eval F1 minus new-test F1 is above 0 for both strategies.
- Partial: one of the two orderings holds.
- Fail: neither holds. A fail means the reimplementation does not reproduce the paper's Indonesian ordering at this scale, and the extension is then a test of the mechanism on our pipeline, not a follow-up on a reproduced effect.

## Verdict

Run on 2026-12-02, 9 cells, 30.6 seconds, receipt results/receipts/dev-baseline.json.gz, cells in results/dev/dev-cells.json. Label: actual local execution, development slice.

| Strategy | Eval F1 | New-test F1 | New-test words with an unseen morpheme |
|---|---|---|---|
| random | 0.9372 | 0.9272 | 0.4339 |
| adversarial (hill climb) | 0.9174 | 0.9276 | 0.4472 |

- Random minus adversarial new-test F1: mean -0.0004 over 9 cells (SD 0.0046; 3 of 9 cells positive). The paper's ordering (0.65 above 0.59) does not hold.
- Eval minus new-test F1: random +0.0100, adversarial -0.0102. Holds for random only.
- What does reproduce: adversarial splits lower eval F1 (0.9174 vs 0.9372, the direction of Table 4's 0.67 vs 0.80), so adversarial eval sets underestimate new-test F1 while random eval sets overestimate it.

Verdict: fail against the tolerance fixed above (neither ordering holds for both strategies). Decision: the absolute gap between strategies on new test data is not reproduced at this scale with our split procedure, so the extension does not build on that gap. It builds on the part that did reproduce, the eval-set bias in opposite directions, and tests whether morpheme coverage explains it. Possible causes, not tested: our data are 2.2 times the paper's Indonesian size; the hill climb may separate distributions differently from the paper's unpublished procedure; one sample size instead of five.
