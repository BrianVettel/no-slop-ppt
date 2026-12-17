# noslop-ppt

An agent skill for making PowerPoint decks that do not look AI-generated. PPT only.

It plans the argument before the design (claim titles, a storyboard ledger with a reason for every
choice), builds on one 16:9 grid and one visual system, then **measures the real .pptx** with a
linter and renders it for a visual check.

```
AGENTS.md                         routing for any coding agent + how to work on the skill
skills/noslop-ppt/
  SKILL.md                        the workflow: mode > spine + ledger > system > build > measure + look > report
  presets/*.json                  3 tested themes (swiss-editorial, dark-keynote, executive-clean)
  references/storytelling.md      spine tests, arcs by deck type, the thread, the ledger template
  references/layouts.md           the grid in inches, 13 slide forms with coordinates
  references/visual-direction.md  brand vs preset, colour, surfaces, images, icons, motion
  references/typography.md        pairings, scale by mode, setting rules
  references/charts.md            charts, tables, numbers
  references/tells.md             catalogue of PPT tells (incl. python-pptx / pptxgenjs fingerprints)
  scripts/deal_theme.py           deal a preset (never the last one) and write it into the deck theme
  scripts/deck_lint.py            measure the real .pptx
  scripts/render_slides.py        render to PNG via LibreOffice for the visual check
tests/test_deck_lint.py           a sloppy deck must FAIL, a clean deck must PASS
tests/test_deal_theme.py          presets pass contrast, deal never repeats, apply rewrites the theme
```

## Install

Copy `skills/noslop-ppt` into your agent's skills folder, e.g. `~/.claude/skills/noslop-ppt`
(Claude Code) or `.claude/skills/noslop-ppt` in a project. Then `pip install python-pptx`.

## Use the linter alone

```bash
python3 skills/noslop-ppt/scripts/deck_lint.py deck.pptx --mode stage   # or desk / loop
python3 tests/test_deck_lint.py                                          # self-check: prints ok
```

## What is different from the projects that inspired it

Ideas were learned from, not copied:
[taste-skill](https://github.com/Leonxlnx/taste-skill) (a finish gate that checks the real output),
[anti-slop](https://github.com/miqdadbadjuber/anti-slop) (the purpose test: a technique is fine if its
reason is written down) and
[anti-slop-design-skills](https://github.com/jhuse25/anti-slop-design-skills) (assertion-evidence for decks).

This skill adds, for decks specifically:
- **Consumption modes** (Stage / Desk / Loop) with their own word ceilings and type floors, instead of
  treating every reading deck as a failure.
- **A linter for the .pptx itself**: engine-default fonts and Office colours, empty placeholders,
  edge-hugging and off-grid shapes, repeated layouts, bullet stacks, auto-shrunk and tiny text,
  stretched images, 3D charts, default tables, contrast where colours are explicit, shell slides.
- **A numeric grid and slide forms** with coordinates, so "on the grid" is checkable.
- **A storyboard ledger** where every slide's form has a written reason, plus rhythm rules.
- **Rescue mode** for auditing and fixing an existing deck.
