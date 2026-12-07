# Claims

Every sentence and number intended for the site or the email, with its evidence label and source.

## C1

Over 30 of 30 sealed draws, the morpheme-coverage reweighted adversarial eval estimate had a mean absolute error of 0.0182 against new-test F1, and the random-split control had 0.0225.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/n, results/extension/secondary.json#/adversarial/reweighted_abs_error, results/extension/secondary.json#/random/raw_abs_error
- Display values: 30, 0.0182, 0.0225

## C2

The paired difference averaged -0.0043 with a 95 percent interval of [-0.0112, 0.0026], below the preregistered 0.02 margin, so non-inferiority is supported.

- Label: locally frozen
- Evidence: results/extension/analysis.json#/mean_diff, results/extension/analysis.json#/ci95, results/extension/analysis.json#/verdict, results/freeze.json
- Display values: -0.0043, 95, -0.0112, 0.0026, 0.02

## C3

Adversarial eval sets held more words with an unseen morpheme than new-test sets, 0.529 vs 0.454, a mean gap of 0.075.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/mechanism_mean, results/extension/secondary.json#/adversarial/eval_unseen_rate, results/extension/secondary.json#/adversarial/new_test_unseen_rate
- Display values: 0.529, 0.454, 0.075

## C4

The raw adversarial eval error was already 0.0188 before reweighting, so the verdict does not show the reweighting is what makes the estimate good.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/secondary_raw_abs_error/adversarial
- Display values: 0.0188

## C5

Adversarial eval F1 fell below new-test F1 in 17 of 30 draws, and random eval F1 sat above it in 26 of 30.

- Label: actual local execution
- Evidence: results/extension/secondary.json#/n_draws_adv_raw_below_new_test, results/extension/secondary.json#/n_draws_random_raw_above_new_test
- Display values: 17, 26, 30

## C6

The reweighted estimate was worse than the control in 11 of 30 draws.

- Label: actual local execution
- Evidence: results/extension/secondary.json#/n_draws_adv_reweighted_worse_than_random_raw
- Display values: 11, 30

## C7

An independent validator passed 18 of 18 checks and rejected 6 of 6 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/checks
- Display values: 18, 6

## C8

A clean rerun matched exactly: mean difference change 0, 1021 of 1021 draw fields identical.

- Label: clean rerun
- Evidence: results/rerun.json#/mean_diff_abs_difference, results/rerun.json#/draw_fields_exact
- Display values: 0, 1021

## C9

The paper reports CRF new-test F1 of 0.65 after random splits and 0.59 after adversarial splits; our Indonesian run gave 0.9166 vs 0.9151 over 30 draws, so the ordering did not reproduce in our setup.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/extension/secondary.json#/random/new_test_f1, results/extension/secondary.json#/adversarial/new_test_f1
- Display values: 0.65, 0.59, 0.9166, 0.9151, 30

## C10

On the development slice, adversarial splits lowered eval F1 to 0.9174 from 0.9372, the same direction as the paper's 0.67 vs 0.80.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/dev/dev-cells.json
- Display values: 0.9174, 0.9372, 0.67, 0.80

## C11

Our data are 7,720 Indonesian types, 2.2 times the paper's 3,500, at one new-test size of 20 percent.

- Label: actual local execution
- Evidence: results/extension-validation.json#/checks, BASELINE_FIDELITY.md
- Display values: 7,720, 2.2, 3,500, 20

## C12

Holdout eval sets were 100 percent unseen-morpheme words, with raw eval error 0.1257.

- Label: actual local execution
- Evidence: results/extension/secondary.json#/holdout/eval_unseen_rate, results/extension/secondary.json#/holdout/raw_abs_error
- Display values: 100, 0.1257
