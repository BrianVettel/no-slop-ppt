# Typography

## Families

- Two families at most; a third only for tabular figures (a mono or a face with tabular numerals).
- Choose for the subject, then check it exists where the deck opens: embed it (PowerPoint >
  Options > Save > Embed fonts), use faces installed on the client's machines, or Google Fonts if the
  deck goes to Google Slides. A missing font falls back to Calibri or Arial and the deck loses its voice.
- Avoid the engine defaults (Calibri, Calibri Light, Aptos, Arial, Times New Roman) unless they are the
  brand; if so, pass `--brand-font` to the linter and say so in the ledger.
- Pairings that work: a serif display over a quiet sans text (executive, editorial); one grotesk at
  two weights (Swiss, research); a characterful display used **only** on cover and dividers, with a
  plain text face everywhere else (keynote). The presets in `presets/` are tested pairings.

## Scale by mode

| | Stage | Desk | Loop |
|---|---|---|---|
| Display (cover, divider, big number) | 54-72 pt (numbers 120-200) | 36-44 pt | 60-96 pt |
| Title | 36-48 pt | 24-32 pt | 48-72 pt |
| Body | 24-32 pt | 13-16 pt | 32+ pt |
| Source / caption (the floor) | 18 pt | 10 pt | 24 pt |

At least a 1.5x step between title and body, plus weight or colour. Size alone is a flat hierarchy.

## Setting

- **Left-align** titles and body. Centre only short display text on a cover or divider.
- **Line length:** Stage body is short by nature; Desk prose 60-80 characters a line
  (about 7 columns at 14 pt).
- **Leading:** titles 1.0-1.1, body 1.2-1.35. python-pptx: `paragraph.line_spacing = 1.25`.
- **Space after** paragraphs instead of empty lines.
- **Weights:** two per family (regular, bold or semibold). Light weights vanish on projectors.
- **Caps:** no all-caps paragraphs. A short caps label gets +5 to +10% letter-spacing, used once per
  slide at most, and only if it is real navigation.
- **Figures:** tabular numerals in tables and anything that lines up; right-align numbers.
- **Widows:** a title that breaks to leave one word alone on the last line gets rewritten or
  re-broken with a manual line break.
- **No auto-shrink.** Turn off autofit (python-pptx: `text_frame.auto_size = MSO_AUTO_SIZE.NONE`) and
  cut words until the text fits at its size.
