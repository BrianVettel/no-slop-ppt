---
name: noslop-ppt
description: >-
  Designs, builds and audits PowerPoint decks (.pptx) that do not look AI-generated. Plans the argument
  before the pixels (claim titles, a storyboard ledger), deals a tested theme preset or maps the
  client's brand and writes it into the deck's theme, builds on a fixed 16:9 grid with python-pptx,
  pptxgenjs, html2pptx or a client template, then measures the real file with a linter (engine-default
  fonts and colours, leftover placeholders, off-grid and edge-hugging shapes, repeated layouts, tiny
  text, bullet stacks, stretched images, chartjunk, shell slides) and renders it for a visual check.
  Use whenever you make, restyle, fix or review a presentation, pitch deck, report deck, keynote,
  training deck or slide, or when someone says slides look generic, templated, "corporate", or "made
  by AI". PPT only: not for web pages or documents.
---

# noslop-ppt

A generated deck is recognisable before anyone reads a word: the Office-blue theme, Calibri, a label
for a title, five bullets under it, the same layout twenty times, an icon in a circle, a "Thank you"
at the end. None of that is a decision. It is what the tool does when nobody decides.

This skill decides first, writes the decisions down, builds against them, then **measures the file**.
Order matters: argument, then system, then slides, then proof. `<skill>` means this folder.

## The three laws

1. **Every slide makes one claim.** Its title is that claim as a sentence. The rest is evidence for
   it, or it goes to the speaker notes.
2. **Every visual choice has a written reason** in the ledger. No technique is banned on its own; a
   technique with no reason but "it looks professional" is the default, and the default is the slop.
3. **Nothing is invented.** No made-up figures, quotes, customers, logos, team photos or sources. A
   gap is an honest visible placeholder (`[Q3 revenue: client to supply]`).

## Step 0. Read the room

Pick the mode from how the deck will be consumed and write it on the storyboard's first line.

| Mode | Consumed as | Words / slide | Smallest text |
|---|---|---|---|
| **Stage** | Projected, someone talking over it | 30 | 18 pt |
| **Desk** | Sent, read alone (slidedoc, pre-read) | 120 | 10 pt |
| **Loop** | Kiosk, booth, social; glanced at, nobody talking | 15 | 24 pt |

Desk decks may carry real prose and dense tables; they still may not bullet-stack or bury the claim.
"Present it, then send it" means Stage with the Desk text in the notes, or two decks.

Write one line each: **Audience** (who, what they already know), **Decision** (the one thing the deck
should make them do; if you cannot write it, ask), **Material** (real numbers, photos, screenshots,
logo, brand colours and fonts).

## Step 1. Spine and ledger

Read `references/storytelling.md`. Write the titles alone as claim sentences and run the spine, claim
and so-what tests. Then write `STORYBOARD.md` (template there): one row per slide with its claim,
evidence, form (from `references/layouts.md`) and the reason for that form, plus the deck's thread.

## Step 2. The system

Read `references/visual-direction.md` and `references/typography.md`.

- **Client brand** exists: map it into a preset JSON (same shape as `presets/*.json`).
- **A design reference** (screenshot, PDF page): see Reference-to-Deck mode below.
- **No brand:** deal one, never the same as last time.
- Either way, lock it into `DECK_DESIGN.md` next to the deck (tokens, fonts, grid, and the exact lint
  and render commands). Every later step reads from it; nothing is chosen per slide.
  ```bash
  python3 <skill>/scripts/deal_theme.py deal --mode stage --tone formal --history .noslop/history.json --out DECK_DESIGN.md
  python3 <skill>/scripts/deal_theme.py deal --mode desk --preset swiss-editorial --out DECK_DESIGN.md   # pinned
  python3 <skill>/scripts/deal_theme.py deal --mode stage --preset brand.json --out DECK_DESIGN.md       # client brand
  ```
- Write it into the deck's theme before adding slides, so charts and tables inherit it:
  ```bash
  python3 <skill>/scripts/deal_theme.py apply <preset.json> base.pptx themed.pptx
  ```

Then never improvise: the grid in `layouts.md` (0.6 / 0.4 in margins, 12 columns), the type scale for
the mode, ink / paper / one accent per slide.

## Step 3. Build

- **Code-generated** (`python-pptx`, `pptxgenjs`): start from the themed file, use the **Blank**
  layout, place your own shapes on the grid. Never fill the stock "Title and Content" placeholders;
  delete any placeholder you do not fill. Set slide size to 13.333 x 7.5 in first (python-pptx's
  default is 4:3; pptxgenjs: `LAYOUT_WIDE`).
- **HTML-designed, converted:** lay out at 960 x 540 px on the same grid; lint the converted file.
- **Client template:** use its masters and theme; the tells still apply to how you fill it.
- **Charts and tables** are native, per `references/charts.md`. A form PowerPoint cannot draw
  (dumbbell, slope) uses the matplotlib templates there, in the `DECK_DESIGN.md` colours.
- **Speaker notes** on every Stage slide: the detail, the method, the bridge to the next slide.
- **Source line** for every number, foot zone, smallest allowed size.
- **Lists** only for genuinely parallel items: 3-5 in Stage, up to 7 in Desk, never nested in Stage.
- **No auto-shrink.** If it only fits shrunk, cut or split.

## Step 4. Measure, then look

```bash
python3 <skill>/scripts/deck_lint.py deck.pptx --mode stage       # copy the line from DECK_DESIGN.md
python3 <skill>/scripts/render_slides.py deck.pptx --out-dir rendered_slides --dpi 150
```

The linter prints `FAIL` / `WARN` lines, the titles in order (read them: is the argument there?) and
`LINT: PASS | WARN n | FAIL n`. **Done means `LINT: PASS`.** Fix every FAIL and every WARN; a WARN
that truly cannot be fixed (a client constraint) stays only with its reason in the report, and the
report then quotes the WARN line, not PASS. Three rounds at most, then report what is open. `--brand-font` / `--brand-color` are only for a real brand that
happens to be Calibri or Office blue, never to silence a finding.

`render_slides.py` lists one PNG per slide. **Open every PNG** (an image read, not the file list) and
check each one next to its neighbours (`references/tells.md` names what to look for):
- **Squint:** one thing stands out per slide, and it is what the title claims.
- **Five seconds:** glance and look away; could you say the point?
- **Back row (Stage):** at 25% size, all text still reads.
- **Swap the logo:** a competitor's logo on the cover. If it still fits, the content is generic.

Fix what you see, then lint and render again. `render_slides.py --check` reports whether LibreOffice
and poppler are installed; if either is missing, the visual check was not done: say so.

## Step 5. Report

Deliver the .pptx, `STORYBOARD.md` and `DECK_DESIGN.md`, plus: the `LINT:` line and each WARN kept with its reason; the
visual check (renderer, or not done); mode, decision, thread, preset or brand, each with a one-line
reason; every placeholder left and what the client must supply.

## Reference-to-Deck mode (a design reference)

The user gives a screenshot or page and says "make it look like this". Take its system, not its
content or its logo. Open the image, then write one line per item, each a measured number:

1. **Margins:** left and top inset as a share of slide width and height; map to the nearest grid value
   in `layouts.md` (a 5% inset is the 0.6 in margin).
2. **Spacing ratio:** title-to-body gap against body line height (1.5x, 2x...); gap between blocks.
3. **Colour proportions (60-30-10):** estimate the share of ground, of text and secondary shapes, of
   accent. Sample hex values for each. Map to `paper` (60), `ink` and `muted` (30), `accent` (10).
4. **Type hierarchy:** serif, sans or mono for display and text; title size against body size as a
   ratio; weight contrast; case. Name the nearest face you can ship (`typography.md`), never guess the
   exact font as fact.
5. **Lines and corners:** rule weight (hairline, 1 pt, 2 pt), where rules sit, corner radius (0 or n pt),
   shadows (yes or no).

Write the result as a brand JSON in the preset shape (`fonts`, `colors`, `radius`, `why` = "from
reference: <file>"), then `deal_theme.py deal --preset brand.json --out DECK_DESIGN.md`. If the sampled
colours fail the contrast floor, `load()` refuses them: darken ink or the accent until it passes and
say so. Then Steps 3 to 5 as normal. In the report, put the reference and a rendered slide side by side.

## Rescue mode (an existing deck)

1. Lint it, render it, read every slide.
2. Rebuild the spine from its current titles; usually that is the real problem.
3. Numbered findings, most damaging first (argument, then layout, then polish), each with slide,
   problem (named from `tells.md`) and fix.
4. Fix what the user picks. Re-lint. Report the before and after `LINT:` lines. Keep the brand.

## Never

- Fabricated numbers, quotes, logos, testimonials, team members, or "illustrative" data shown as real.
- A stretched image, a pixelated logo, a screenshot with someone's real private data.
- The untouched Office theme; "Title and Content" bullets as the workhorse.
- Text under the mode's floor, contrast below AA, text over a busy photo without a band.
- Copying another company's deck design: take the principle, not the look.

## Files

| File | Read it when |
|---|---|
| `references/storytelling.md` | Step 1: spine tests, arcs by deck type, thread, ledger template |
| `references/layouts.md` | Step 1 Form column and Step 3: the grid in inches, 13 slide forms |
| `references/visual-direction.md` | Step 2: brand vs preset, colour, surfaces, images, icons, motion |
| `references/typography.md` | Step 2: pairings, scale by mode, setting rules |
| `references/charts.md` | Any chart, table or number; matplotlib templates for dumbbell and slope |
| `references/tells.md` | Before building, and for every review: the catalogue of tells |
| `presets/*.json` | Tested themes: fonts, ink/paper/accent/data, radius, why |
| `scripts/deal_theme.py` | `deal` a preset (`--out DECK_DESIGN.md` locks it), `apply` it to a deck's theme |
| `scripts/deck_lint.py` | Measure the deck |
| `scripts/render_slides.py` | Render to PNG for the visual check (LibreOffice + poppler; `--check`) |
