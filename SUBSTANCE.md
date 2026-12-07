# Substance

## What an expert learns

On Indonesian with a CRF, adversarial eval sets underestimate new-test F1 while random eval sets overestimate it, and the adversarial eval error (0.0188 raw, 0.0182 after morpheme-coverage reweighting) is no worse than the random control's 0.0225 over 30 draws.

## Strongest objection

The reweighting is not shown to matter: the raw adversarial estimate already beats the control, so the supported verdict says more about our hill-climb split than about morpheme coverage as the cause. The baseline also failed to reproduce the paper's random-above-adversarial new-test ordering, on data 2.2 times larger than the paper's and with a split search the paper does not publish, so the setting may differ from the one the paper studied.

## Auditor verdict

Accept. All 12 claims in claims.json resolve to their evidence files and match the values on the built site; the validator passed 18 of 18 checks and the clean rerun matched 1021 of 1021 draw fields. The verdict is narrow: the reweighted adversarial estimate is non-inferior to the random control at the 0.02 margin over 30 draws, and the package states plainly that the raw adversarial estimate (0.0188) already beats the control, so the reweighting is not shown to be the cause.
