# DECK_DESIGN

Locked for this deck. Change it here first, never on a single slide.

Preset: **swiss-editorial** | Mode: **stage**
Why: Grotesk on warm paper with one red: reads like a printed report, lets data carry the slide.

## Colour tokens
| Token | Hex | Use |
|---|---|---|
| ink | #1C1B19 | all text, rules |
| paper | #F4F1EA | background |
| accent | #C4301A | the one thing per slide the title claims; one use per slide |
| muted | #706C66 | context series, captions, source line |
| data | #C4301A, #706C66, #C9C3B8, #5E5A54 | chart series, accent first |

Contrast: ink/paper 15.3:1, accent/paper 4.9:1.

## Type
Display **Archivo**, text **Archivo**, figures **IBM Plex Mono**.
Stage: title 36-48 pt, body 24-32 pt, nothing under **18 pt**. At most 30 words and 5 list items a slide.

## Grid (`references/layouts.md`)
13.333 x 7.5 in. Margins 0.6 left/right, 0.4 top/bottom. 12 columns 0.828 wide, 0.2 gutters.
Title y 0.4-1.6 (9 columns), body y 1.9-6.6, foot y 6.75-7.1. Corner radius 0 pt.

## Commands
```bash
python3 <skill>/scripts/deal_theme.py apply <skill>/presets/swiss-editorial.json base.pptx themed.pptx
python3 <skill>/scripts/deck_lint.py deck.pptx --mode stage
python3 <skill>/scripts/render_slides.py deck.pptx --out-dir rendered_slides --dpi 150
```
