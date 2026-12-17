# AGENTS.md

Routing for any coding agent (Claude Code, Codex, Cursor, Antigravity, ...) working in or with this repo.

## When a task involves a presentation

Any request to make, restyle, fix or review a deck, pitch, slides or `.pptx`: load
`skills/noslop-ppt/SKILL.md` and follow it in order (mode > spine and ledger > system > build >
measure and look > report). Do not skip the ledger or the lint because the request is small; a
one-slide fix still gets linted.

Not for web pages or documents: those are out of scope for this skill.

## Commands

```bash
pip install python-pptx                                                     # only dependency
python3 skills/noslop-ppt/scripts/deal_theme.py deal --mode stage --out DECK_DESIGN.md  # pick + lock a preset
python3 skills/noslop-ppt/scripts/deal_theme.py apply PRESET in.pptx out.pptx
python3 skills/noslop-ppt/scripts/deck_lint.py deck.pptx --mode stage       # exit 1 on FAIL
python3 skills/noslop-ppt/scripts/render_slides.py deck.pptx --out-dir rendered_slides --dpi 150  # LibreOffice + poppler
python3 skills/noslop-ppt/scripts/render_slides.py --check                # which renderer deps are missing
```

## Working on the skill itself

- Tests: `python3 tests/test_deck_lint.py && python3 tests/test_deal_theme.py` (each prints `ok`).
  Run both after any change to `scripts/` or `presets/`.
- A new lint check needs a case in `tests/test_deck_lint.py`: the sloppy deck must FAIL or WARN it,
  the clean deck must still pass with zero findings.
- A new preset is one JSON file in `presets/` with the same keys as the others. `deal_theme.load()`
  rejects it if ink/paper contrast is under 7:1, muted/paper under 4.5:1 or accent/paper under 3:1.
- Each fact lives in one reference file; link to it, do not repeat it. `tells.md` is the catalogue of
  problems; the other references hold the rules that fix them.
- Write rules in plain words, with numbers where a rule can be checked. No em dashes, no slop words:
  the skill's own text is held to `tells.md` > Copy.
