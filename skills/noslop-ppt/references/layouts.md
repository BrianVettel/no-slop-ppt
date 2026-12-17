# Grid and forms

All numbers in inches on a 13.333 x 7.5 in (16:9) slide. In python-pptx wrap them in `Inches()`.
In pptxgenjs use `LAYOUT_WIDE` (same size) and pass inches directly.

## The grid

- Margins: **0.6** left and right, **0.4** top and bottom. Safe area x 0.6-12.733, y 0.4-7.1.
- 12 columns, **0.828** wide, **0.2** gutters. Column left edges:

  `0.60  1.63  2.66  3.68  4.71  5.74  6.77  7.79  8.82  9.85  10.88  11.91`

- Spans (width of n columns with their gutters):

  | n | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 12 |
  |---|---|---|---|---|---|---|---|---|---|
  | width | 1.86 | 2.88 | 3.91 | 4.94 | 5.97 | 6.99 | 8.02 | 9.05 | 12.13 |

- Horizontal zones:
  - **Title zone:** y 0.4 to 1.6. The title box is `x 0.6, y 0.4, w 9.05 (9 cols), h 1.2`, top-anchored.
    Nine columns, not twelve: a title that runs the full width reads as a banner.
  - **Body zone:** y 1.9 to 6.6.
  - **Foot zone:** y 6.75 to 7.1. Source line bottom-left (`x 0.6, w 8.02`), slide number bottom-right
    (`x 11.91, w 0.83`, right-aligned). Nothing else lives here.
- **Bleed:** a picture or colour field may run past the slide edge (x 0, or to 13.333). It either bleeds
  or sits in the safe area. Nothing between.

Pick a vertical anchor and keep it: titles always at y 0.4, body always starts at y 1.9. The eye
learns the deck in three slides and then stops noticing the structure, which is the goal.

## Forms

Each form: what it is for, its geometry, and the mistake that kills it. Coordinates are a default,
not a cage: move along the grid, never off it.

### cover-claim
For: the first slide. A specific title (a claim or a precise promise) and one real sub-line (who,
for what meeting, the date).
Geometry: title `x 0.6, y 2.6, w 9.05`, at display size, left-aligned. Sub-line beneath, text size.
Optionally a full-bleed photo on cols 8-12 (`x 7.79 to 13.333, y 0 to 7.5`) with the title kept on
cols 1-7.
Kills it: a centred topic name on a gradient; "Presented by" on its own.

### divider
For: a change of section in decks over ~10 slides. Very little on it.
Geometry: the section's claim at display size, `x 0.6, y 2.6, w 8.02`; a section number or the thread
device (a progress mark, the map, the timeline) somewhere fixed. Paper changes (ink becomes the
ground) so the change is felt.
Kills it: "Section 2: Market Analysis". Same look as a content slide.

### chart-led
For: the workhorse when there is data. Title states what the chart shows.
Geometry: title zone; chart `x 0.6, y 1.9, w 8.02, h 4.7`; optional annotation column `x 8.82, w 3.91`
with 1-3 short notes pointing to parts of the chart. Or the chart full width, `w 12.13`.
Kills it: a chart with no highlighted part, a legend, a label title.

### big-number
For: one number that is the point.
Geometry: the number at 120-200 pt, `x 0.6, y 1.6, w 8.02`; under it one line saying what it counts
and compared with what. Source in the foot zone.
Kills it: three big numbers side by side (that is a table pretending), a number with no comparison
("2,400 users": versus what?).

### split
For: a claim with one strong visual (photo, screenshot, product).
Geometry: text on cols 1-5 (`x 0.6, w 4.94`), visual on cols 7-12 (`x 6.77, w 5.97`) or bleeding
(`x 6.77 to 13.333, y 0 to 7.5`). Swap sides from one split slide to the next if two are close.
Kills it: a 50/50 split with the image in a rounded box with a shadow.

### bleed-photo
For: a place, a person, a product in use. The image is the evidence.
Geometry: picture `x 0, y 0, w 13.333, h 7.5`, cropped not stretched. Title on a solid band
(`y 5.4 to 7.5`, full width, ink at 85-100%) or over a calm area with checked contrast.
Kills it: stock, text over the busy part.

### compare
For: before/after, us/them, option A/B. Exactly two sides.
Geometry: two columns `x 0.6, w 5.97` and `x 6.77, w 5.97`, same internal structure so differences
line up row by row. The winning side gets the accent; the other stays ink-on-paper.
Kills it: three or four columns of equal cards; the reader cannot tell who wins.

### table
For: several items over several attributes, when the reader must look things up.
Geometry: `x 0.6, y 1.9, w 12.13` (or 8 cols with a note column). See Data > Tables.
Kills it: the default banded style; a table that is really a list.

### sequence
For: a process, a timeline, a cause chain.
Geometry: steps placed along columns (e.g. 4 steps at cols 1, 4, 7, 10, each `w 2.88`), joined by thin
ink lines, not arrows-with-heads in the accent. The step the claim is about is the only accented one,
or larger. A cycle is drawn as a cycle, a branch as a branch.
Kills it: numbered circles with chevrons, all equal.

### quote
For: real words from a real person (customer, user interview, expert) with name and role.
Geometry: quote text at 32-44 pt, `x 1.63, y 1.9, w 9.05`; attribution below, text size, muted.
Kills it: an invented quote; a giant decorative quotation mark; a famous-person motivational quote.

### screenshot
For: showing the actual product.
Geometry: the screenshot on cols 1-8 or full width, cropped to the part that proves the claim, at
a size where its text is readable; 1-3 callouts (thin line + short label) in the free columns.
Kills it: a full screenshot scaled down until nothing is legible; a device mockup frame for its own sake.

### prose (Desk only)
For: a read deck slide that needs real explanation.
Geometry: text column `x 0.6, w 6.99` at 13-16 pt, line length 60-80 characters; a margin column
`x 8.82, w 3.91` for a small chart, a key number or definitions.
Kills it: the same text cut into bullets.

### ask
For: the last slide. What you want, from whom, by when.
Geometry: the ask as the title at display size `x 0.6, y 2.0, w 9.05`; 1-3 concrete next steps below
(owner, date); contact if it matters.
Kills it: "Thank you", "Questions?", a logo alone.

Charts, tables and numbers: `charts.md`.
