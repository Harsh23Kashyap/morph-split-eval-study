# Exposure ledger

Every look at data or results before the seal, in order.

| When (2026-12-02) | What ran | Seeds | What was seen | Effect on design |
|---|---|---|---|---|
| 1 | Word-type count of the canonical-segmentation files | none | 10,119 Indonesian types, 7,720 surface-consistent; English 9,914 and 7,652 | Chose Indonesian surface-consistent types |
| 2 | Smoke cell, random vs hill-climb adversarial | draw 0, split 0 | New-test F1 0.9256 vs 0.9260 | Timing only (3.6 s per cell) |
| 3 | Development baseline, 9 cells | draws 0 to 2, splits 0 to 2 | Table in BASELINE_FIDELITY.md | Baseline verdict fail; extension moved to eval-set bias |
| 4 | Holdout split probe | draw 0, split 0 | Holdout eval F1 0.676, new-test F1 0.9214 | Added holdout split as a secondary arm |
| 5 | Discriminating-power calculation | dev cells | Cell SD of eval minus new-test F1 0.020 to 0.025 | Margin 0.02, 30 draws (results/dev/power-check.txt) |
| 6 | One extension unit on a development draw | draw 0 | Holdout eval words all unseen, reweighting undefined; adversarial reweighted error 0.0172 vs random raw 0.0140 | Primary endpoint moved from holdout to the hill-climb adversarial split |

The evaluation cohort uses draw seeds 100 to 129 with seed offsets 5000, 6000 and 7000, which no development run used.
