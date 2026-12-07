# UI spec: data partitioning and morphological segmentation

## Audience and job

A reader who knows NLP evaluation, possibly one of the paper's authors, with five minutes. The page's job: show what Liu and Dorr (NAACL 2024) set out to test, what part of it we reproduced on Indonesian with a CRF, and what our extension measured, then let the reader open any of the 30 sealed draws and export one as a checked draw slip.

## Direction

- Product: a study page that compares how well eval F1 from random and adversarial splits predicts F1 on new test words, draw by draw.
- Character: exact, editorial, patient.
- World: a copy editor's galley proof. Morphological segmentation is the act of marking where a word breaks, which is what an editor's blue pencil does on a proof.
- Moment: the draw strip, 30 paired differences drawn as blue-pencil break marks against the 0.02 margin.
- Signature: the break mark, a thin vertical stroke with a short foot, used for each draw in the chart and as the marker beside the selected draw. Nothing else on the page uses it.

## Type pairing

Bodoni 72 for headings (falls back to Didot, then Georgia), Seravek for text and controls (falls back to Gill Sans, then system sans), Menlo for figures and seeds with tabular numerals. Weights 400 and 500 only. Sizes: 15, 17, 20, 26, 36 px steps in rem.

## Palette with contrast

Light: paper #fbfaf7, raised #f1efe9, ink #24201c (15.5 to 1), secondary #5e574f (6.82 to 1), accent blue pencil #2c35b3 (8.87 to 1 on paper, white on accent 9.26 to 1), random series neutral #5e574f, hairlines ink at 10 percent. Dark: #1b1a18, ink #ece8e1 (14.24 to 1), secondary #b3aca2 (7.73 to 1), accent #9aa3f0 (7.35 to 1). All pairs are listed in palette.json.

## Spacing

4 px grid: 4, 8, 12, 16, 24, 32, 48, 64. Page edge 24 on narrow screens, 32 on wide. Text column 40rem; the bench uses a two-column split that stacks below 56rem and at large text.

## Layout archetype

Galley proof split. First screen: the question, the paper's result and our finding with its control on the left, one saved draw's slip on the right (seed, three eval estimates and new-test F1). Then the paper half beside our half, each under a heading that names its setting. Then the draw bench: 30-draw list, evidence slip, compare picker, export, around one chart of paired differences with the 0.02 margin. Then closed disclosures for methods, limits, evidence, sources and licenses.

## Signature visualisation

An SVG strip with 30 break marks, one per draw, placed on a horizontal axis of D (reweighted adversarial error minus random control error). The 95 percent interval is a thin bar, the margin a dashed hairline labelled 0.02. The selected draw's mark is drawn in the accent and taller; the others are neutral.

## Control states

Buttons and list rows: rest (hairline border), hover (raised surface), focus (3 px outline in ink), pressed or selected (accent border on the left, aria-pressed or aria-current), disabled (secondary text, no pointer). All controls 44 px tall.

## Motion

One user-started walk through the 30 draws, 600 ms per step, pausable, stops at the last draw, stops when the tab is hidden, and is replaced by a jump to the last draw under reduced motion. No load animation.

## Copy tone

Plain declarative sentences, numbers with denominators, sentence case labels with no trailing periods, no exclamation marks. The paper's result is never called wrong; our differing baseline is described as a different setup.

## References and the decision each informed

1. Unslop by Damir Sokolovsky (CC BY 4.0), signs list: one accent used once or twice, no uppercase tracked labels, one main chart.
2. The paper's Table 4 layout (random vs adversarial columns): the bench keeps random on the left and adversarial on the right in every comparison.
3. Copy editor's proofreading marks (the break stroke): the signature mark.
4. Edward Tufte's strip plots: one mark per draw with no bars or fills.
