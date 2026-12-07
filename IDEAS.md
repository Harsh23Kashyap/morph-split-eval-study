# Ideas

## Candidates

1. Coverage reweighting. Split each eval set into words whose morphemes all occur in training and words with at least one unseen morpheme, and reweight the two eval F1 values to the unseen rate expected under a random split. Tests whether morpheme coverage explains the adversarial eval bias. Cost: one extra CRF prediction pass per split.
2. Split strength dose response. Add a whole-morpheme holdout split (every eval word contains a held-out morpheme) as a stronger adversarial split and compare eval bias across random, hill climb and holdout. Cost: one extra CRF per draw. Kept as a secondary arm.
3. Sample-size check. Repeat the baseline at 10 and 50 percent new-test sizes to see whether the new-test gap the paper reports appears at other sizes. Cost: 2 times the baseline. Not chosen: it re-runs the paper rather than testing a cause.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Søgaard, Ebert, Bastings and Filippova (2021), "We need to talk about random splits", EACL 2021 main volume, pages 1823 to 1832 (as cited in the paper's references; URL not checked at quick depth), which the paper cites as the source of the adversarial splits. We have not read it, so whether it already stratifies eval scores by coverage of unseen units is open.

## Chosen hypothesis

Candidate 1, with candidate 2 as a secondary measure. Mechanism: the hill-climb adversarial split puts a higher share of words with unseen morphemes into the eval set than the new test set has, and CRF F1 is lower on such words, so raw adversarial eval F1 underestimates new-test F1. Prediction: after reweighting the seen and unseen eval F1 to the unseen rate of a random reference split (computed from residual labels only, no new-test labels), the absolute error between the adversarial eval estimate and new-test F1 is no more than 0.02 F1 worse than the raw random-split error (upper 95 percent bound below 0.02). Outcomes that can be told apart: upper bound below 0.02 supports the mechanism; lower bound at or above 0.02 rejects it; anything between is inconclusive. Mechanism check: mean eval unseen rate minus new-test unseen rate under adversarial splits is above 0 (development draw 0: 0.5421 vs 0.4734).
