# Visual direction

## Where the look comes from, in order

1. **The client's brand.** Their colours, fonts and logo win. Map them onto ink / paper / accent /
   data ramp, write a preset JSON for them (same shape as `presets/*.json`), and `apply` it.
   A rescue changes how the brand is used, not what it is.
2. **A dealt preset** when there is no brand: `deal_theme.py deal --mode <mode> --tone <tone>
   --history .noslop/history.json`. It never repeats the preset used last, so decks stop converging
   on one look. Take what it deals unless it clashes with the real material (photos, logo); then deal
   again and say why in the ledger.
3. **Never** a look invented from mood words alone ("modern, sleek, professional"). That is how
   every AI deck ends up blue.

Then write the theme into the file so native charts, tables and placeholders inherit it:

```bash
python3 <skill>/scripts/deal_theme.py apply <preset.json> base.pptx themed.pptx
```

## Colour

- **Ink, paper, one accent, a data ramp** from the accent (tints, plus one contrasting hue for "the
  bad one" if needed). Ink is a dark tinted neutral, not `#000000`; paper is a tinted off-white or
  a deliberate dark.
- **Accent budget:** one accented thing per slide, the thing the claim is about.
- **Contrast:** WCAG AA. 4.5:1 for text, 3:1 for text 24 pt and up. Presets are checked on load
  (ink/paper 7:1, accent/paper 3:1).
- **Never the Office theme colours** (`#4472C4`, `#ED7D31`, ... and the 2023 `#156082` set) unless
  they are literally the brand (`--brand-color` in the linter).
- **Dark decks** for dark rooms and keynotes (Stage, Loop), not for "it looks tech". Desk decks are
  read on screens and printed: light paper.

## Surfaces

- Flat fills. Shadows, bevels, glows, 3D and gradient fills each need a ledger reason; the default is none.
- One corner radius for the deck (the preset's `radius`, in points) or none.
- Set fill **and** line on every shape you add; python-pptx shapes otherwise keep the theme's outline.
- Lines are hairlines (0.75-1 pt) in muted or ink. Boxes only when grouping cannot be done with space.

## Images

- Real photographs, product shots and screenshots of the real thing beat any illustration.
- Crop to fill a grid area or bleed; never stretch (`deck_lint` checks).
- No stock metaphors (handshake, lightbulb, rocket, chess, summit, people around a laptop), no clip art,
  no 3D-blob people, no AI-generated "abstract tech" art.
- Text on a photo only over a calm area or on a solid band; check contrast on the render.
- No picture is better than a picture that means nothing. Missing photos are a visible placeholder
  frame labelled with what goes there.

## Icons

One consistent set at one stroke and size, only where the icon reads faster than the word. Never
as decoration, never in coloured circles in a row of three, never emoji.

## Motion

None, or a fade or cut between slides. Builds only to reveal points in the order they are spoken.
No fly-ins, bounces, zooms, or morph used as decoration.
