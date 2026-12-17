#!/usr/bin/env python3
"""Deal a preset (never the one used last) and write it into a deck's theme.

  deal_theme.py deal  --mode stage [--tone formal] [--history .noslop/history.json]
                      [--preset auto|NAME|PATH.json] [--out DECK_DESIGN.md]
  deal_theme.py apply PRESET.json in.pptx out.pptx

`deal --out` locks the pick into DECK_DESIGN.md: tokens, fonts, grid, and the exact lint and render
commands for this deck. `--preset NAME` pins a preset from presets/; a PATH is a client-brand JSON.

`apply` sets the master theme's colours (dk1/lt1/accent1-6) and fonts (major/minor), so native
charts, tables and placeholders inherit the deck's palette instead of Office's.
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

sys.path.insert(0, str(Path(__file__).parent))
from deck_lint import ENGINE_FONTS, MODES, OFFICE_COLORS, contrast  # noqa: E402

PRESETS = Path(__file__).resolve().parent.parent / "presets"


def load(path):
    p = json.loads(Path(path).read_text())
    c = p["colors"]
    # a preset that fails AA is a bug in the preset, not a judgement call
    assert contrast(c["ink"], c["paper"]) >= 7, f"{p['name']}: ink/paper below 7:1"
    assert contrast(c["accent"], c["paper"]) >= 3, f"{p['name']}: accent/paper below 3:1"
    # muted carries captions, source lines and chart labels: text, so AA 4.5:1
    assert contrast(c["muted"], c["paper"]) >= 4.5, f"{p['name']}: muted/paper below 4.5:1"
    return p


def presets():
    return [load(f) for f in sorted(PRESETS.glob("*.json"))]


def deal(mode, tone=None, history=None):
    pool = [p for p in presets() if mode in p["fits"]]
    if tone:
        pool = [p for p in pool if tone in p["tone"]] or pool  # unknown tone: any preset for the mode
    used = json.loads(Path(history).read_text()) if history and Path(history).exists() else []
    fresh = [p for p in pool if not used or p["name"] != used[-1]] or pool
    pick = random.choice(fresh)
    if history:
        Path(history).parent.mkdir(parents=True, exist_ok=True)
        Path(history).write_text(json.dumps(used + [pick["name"]]))
    return pick


def pick(name, mode, tone=None, history=None):
    if name in (None, "auto"):
        return deal(mode, tone, history)
    path = Path(name) if name.endswith(".json") else PRESETS / f"{name}.json"
    if not path.exists():
        sys.exit(f"preset not found: {name} (have: {', '.join(p['name'] for p in presets())})")
    return load(path)


SCALE = {"stage": "title 36-48 pt, body 24-32 pt", "desk": "title 24-32 pt, body 13-16 pt",
         "loop": "title 48-72 pt, body 32+ pt"}  # typography.md > Scale by mode


def design_md(p, mode, src=None):
    c, f = p["colors"], p["fonts"]
    words, floor, items = MODES[mode]
    flags = [f'--brand-font "{v}"' for v in dict.fromkeys(f.values()) if v.lower() in ENGINE_FONTS]
    flags += [f"--brand-color {v}" for v in dict.fromkeys([c["ink"], c["paper"], c["accent"], *c["data"]])
              if v.upper() in OFFICE_COLORS]
    lint = " ".join(["python3 <skill>/scripts/deck_lint.py deck.pptx --mode", mode, *flags])
    return f"""# DECK_DESIGN

Locked for this deck. Change it here first, never on a single slide.

Preset: **{p['name']}** | Mode: **{mode}**
Why: {p['why']}

## Colour tokens
| Token | Hex | Use |
|---|---|---|
| ink | #{c['ink']} | all text, rules |
| paper | #{c['paper']} | background |
| accent | #{c['accent']} | the one thing per slide the title claims; one use per slide |
| muted | #{c['muted']} | context series, captions, source line |
| data | {', '.join('#' + d for d in c['data'])} | chart series, accent first |

Contrast: ink/paper {contrast(c['ink'], c['paper']):.1f}:1, accent/paper {contrast(c['accent'], c['paper']):.1f}:1.

## Type
Display **{f['display']}**, text **{f['text']}**, figures **{f['figures']}**.
{mode.title()}: {SCALE[mode]}, nothing under **{floor} pt**. At most {words} words and {items} list items a slide.

## Grid (`references/layouts.md`)
13.333 x 7.5 in. Margins 0.6 left/right, 0.4 top/bottom. 12 columns 0.828 wide, 0.2 gutters.
Title y 0.4-1.6 (9 columns), body y 1.9-6.6, foot y 6.75-7.1. Corner radius {p['radius']} pt.

## Commands
```bash
python3 <skill>/scripts/deal_theme.py apply {src or f"<skill>/presets/{p['name']}.json"} base.pptx themed.pptx
{lint}
python3 <skill>/scripts/render_slides.py deck.pptx --out-dir rendered_slides --dpi 150
```
"""


def apply(preset, src, dst):
    p = load(preset) if not isinstance(preset, dict) else preset
    c, f = p["colors"], p["fonts"]
    prs = Presentation(src)
    part = prs.slide_master.part.part_related_by(RT.THEME)
    xml = part.blob.decode("utf8")
    accents = ([c["accent"]] + [d for d in c["data"] if d != c["accent"]] + [c["muted"]] * 6)[:6]
    slots = {"dk1": c["ink"], "lt1": c["paper"], "dk2": c["ink"], "lt2": c["paper"],
             **{f"accent{i + 1}": v for i, v in enumerate(accents)}}
    for slot, hexv in slots.items():
        xml = re.sub(rf"<a:{slot}>.*?</a:{slot}>", f'<a:{slot}><a:srgbClr val="{hexv}"/></a:{slot}>', xml, flags=re.S)
    xml = re.sub(r'(<a:majorFont>\s*<a:latin typeface=")[^"]*', rf'\g<1>{f["display"]}', xml)
    xml = re.sub(r'(<a:minorFont>\s*<a:latin typeface=")[^"]*', rf'\g<1>{f["text"]}', xml)
    part._blob = xml.encode("utf8")  # ponytail: theme is a plain blob part in python-pptx 1.x
    prs.save(dst)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("deal")
    d.add_argument("--mode", choices=["stage", "desk", "loop"], default="stage")
    d.add_argument("--tone")
    d.add_argument("--history")
    d.add_argument("--preset", default="auto", help="auto, a preset name, or a brand .json path")
    d.add_argument("--out", help="write the locked design to this file (DECK_DESIGN.md)")
    a = sub.add_parser("apply")
    a.add_argument("preset")
    a.add_argument("src")
    a.add_argument("dst")
    args = ap.parse_args(argv)
    if args.cmd == "deal":
        p = pick(args.preset, args.mode, args.tone, args.history)
        if args.out:
            Path(args.out).write_text(design_md(p, args.mode, args.preset if args.preset.endswith(".json") else None))
            print(f"design locked: {args.out}", file=sys.stderr)
        print(json.dumps(p, indent=2))
        print(f"\npreset: {PRESETS / (p['name'] + '.json')}", file=sys.stderr)
    else:
        apply(args.preset, args.src, args.dst)
        print(f"theme written: {args.dst}")


if __name__ == "__main__":
    main()
