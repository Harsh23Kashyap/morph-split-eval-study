# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens viewed: desktop home, phone at 250 percent text (top crop), both from qa/screenshots/.

## Audit, first QA pass

- Components: the slip lists squeezed figures into a column a few characters wide ("0.9 / 329 / mis / ses"), so numbers read as broken text. Fixed: slip lists use a label column and a right-aligned figure column with the miss line below, and stack to one column on narrow screens.
- Chart: the mean and interval label sat on top of the interval bar, so the text looked struck through. Fixed: label moved below the bar.
- Copy: the "Saved results loaded" status line read as a second masthead line after load. Fixed: set in small secondary text. A visually hidden version failed the QA narrow-column check (1 px box), so it stays visible.
- Type at 250 percent on a phone: the h1 and slip headings were squeezed by rem padding. Fixed: page and slip padding in px, smaller h2 below 40rem.

## Signs checked and not found

No hue gradients, gradient text, glows, blobs or glass cards. One accent (blue pencil #2c35b3) used for the selected draw, the reweighted figure and the export button. No uppercase tracked labels; headings at weight 400. No emoji or icons. No badges, pills or hype copy; labels have no trailing periods; numbers in one mono tabular format with four decimals for F1 and errors. One chart, two neutral steps plus the accent on the selected draw. No load animation; the only motion is a user-started, finite walk through the draws.

## Remaining

The draw list scrolls inside a 36rem box on desktop, so 18 of the 30 seeds sit below the fold of the list. Kept: the chart shows all 30 at once.
