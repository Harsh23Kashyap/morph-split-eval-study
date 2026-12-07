# Findings

Paper: Liu and Dorr, "The Effect of Data Partitioning Strategy on Model Generalizability: A Case Study of Morphological Segmentation", NAACL 2024 (https://aclanthology.org/2024.naacl-long.157). This study covers the CRF branch only, on Indonesian.

## Primary result

Question: does the share of eval words with morphemes unseen in training explain why adversarial eval sets underestimate new-test F1?

Over 30 of 30 sealed draws (seeds 100 to 129, 0 dropped), the morpheme-coverage reweighted adversarial eval estimate had a mean absolute error against new-test F1 of 0.0182. The control, the raw eval F1 of a random split of the same residual, had a mean absolute error of 0.0225. The per-draw paired difference D (reweighted adversarial error minus random control error) averaged -0.0043 (SD 0.0185), with a two-sided 95 percent t interval of [-0.0112, 0.0026]. The upper bound sits below the preregistered 0.02 margin, so the non-inferiority hypothesis is supported. The reweighted estimate was worse than the control in 11 of 30 draws.

Mechanism check: adversarial eval sets held more words with an unseen morpheme than the new-test sets did, by 0.075 on average (0.529 vs 0.454). The check passes.

Label: actual local execution, locally frozen protocol, separately implemented local validation (18 of 18 checks pass, 6 of 6 planted corruptions rejected), clean rerun (mean D difference 0, 1021 of 1021 draw fields identical).

## What the reweighting did and did not do

The raw adversarial eval error was already 0.0188, below the random control's 0.0225, before any reweighting. Reweighting moved it to 0.0182. So the non-inferiority verdict would also hold for the raw adversarial estimate, and this run does not show that the reweighting is what makes the estimate good. What the data do show is direction: adversarial eval F1 fell below new-test F1 in 17 of 30 draws, and random eval F1 sat above new-test F1 in 26 of 30.

## Baseline against the paper

The paper's Table 4 reports, averaged over 19 languages, CRF new-test F1 of 0.65 after random splits and 0.59 after adversarial splits. Our Indonesian reimplementation did not show that ordering. On the 9-cell development slice, new-test F1 was 0.9272 (random) vs 0.9276 (adversarial), and on the 30-draw cohort it was 0.9166 vs 0.9151. The baseline verdict against our preset tolerance is fail.

We read this as a difference in setup, not as evidence against the paper. Our data are 7,720 Indonesian types taken from a canonical-segmentation release, 2.2 times the paper's 3,500. We used one new-test size (20 percent), our own hill-climb adversarial search because the paper does not publish its procedure, and CRF settings the paper does not report. The part that did reproduce is the direction of the eval gap: adversarial splits lower eval F1 (0.9174 vs 0.9372 on the development slice), as in the paper's 0.67 vs 0.80.

## What failed

- The paper's random-above-adversarial ordering on new test data (baseline fail, above).
- The holdout split could not serve as a reweighting test, since all of its eval words contain an unseen morpheme. Its raw eval error was 0.1257, and it was reported only as a secondary measure.

## Limits

One language, one new-test size, one CRF configuration, our own split search. Draws resample the same 7,720 types, so they are not disjoint. The data source states no license. We read it from a local cache and publish only aggregate scores. Secondary means were computed after the run and were not sealed.

## Unrun

- Other languages and new-test sizes, and the paper's seq2seq models.
- The paper's exact Indonesian data and adversarial procedure, neither of which is public.
- A novelty search beyond the paper's own references.
