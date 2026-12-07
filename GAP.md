# Gap

## Demonstrated

Liu and Dorr (NAACL 2024) train a CRF and three seq2seq models for morphological segmentation in 19 languages, splitting the residual data randomly or adversarially (maximum Wasserstein distance between train and eval morpheme distributions), and score each model on its eval set and on new test samples drawn randomly or adversarially from the original data. Averaged over languages, random splits give eval scores closer to new-test scores under random new test samples, and higher new-test scores under adversarial new test samples (Table 4: CRF 0.65 vs 0.59). The regression in Table 6 favours random splits in 16 of 19 languages, including Indonesian (0.29). Assumptions: one data domain per language, no tuning set, default model settings.

## Reproducible here

The CRF branch on Indonesian, from public files with no stated license (kept in the shared cache, not redistributed). No code, outputs or checkpoints are released, so the split search, features and metric are reimplemented. On a development slice of 9 cells (BASELINE_FIDELITY.md) the new-test F1 gap between strategies is -0.0004, so the headline gap did not reproduce; the eval-set bias did: adversarial eval F1 sits 0.0102 below new-test F1 and random eval F1 0.0100 above it.

## Weakness

The paper reports that adversarial eval sets give misleading estimates but does not say why. Its adversarial splits move rare morphemes into the eval set, so eval words carry morphemes the model never saw at a higher rate than new-test words do. If that coverage mismatch is the cause, the bias is a composition effect that a reweighting by unseen-morpheme rate would remove, and an adversarial split would still be usable for estimation. The paper does not measure morpheme coverage of eval or new-test sets.

## Prior work

Søgaard et al. (2021, EACL, "We need to talk about random splits") introduced adversarial and heuristic splits and argued random splits overestimate performance; Liu and Dorr report the opposite ordering for segmentation. Liu and Dorr do not stratify eval scores by morpheme coverage. We have not read Søgaard et al., and no further search was made at quick depth, so whether this has been done before is open.

## Outcomes

- Useful: the coverage-reweighted adversarial eval estimate is as close to new-test F1 as the random-split eval estimate (within 0.02 F1), and adversarial eval sets show a higher unseen-morpheme rate than new test sets.
- Tie: the confidence interval straddles the 0.02 margin; coverage neither clearly explains nor clearly fails to explain the bias.
- Failure: the reweighted estimate stays more than 0.02 F1 worse than the random-split estimate, so coverage is not the main cause.
