"""Run: python3 tests/test_deal_theme.py  (needs python-pptx)"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/noslop-ppt/scripts"))
from deal_theme import PRESETS, apply, deal, design_md, load, pick, presets  # noqa: E402
from deck_lint import ENGINE_FONTS, MODES, OFFICE_COLORS, theme_fonts  # noqa: E402

SCRIPTS = PRESETS.parent / "scripts"
HEX = re.compile(r"^[0-9A-F]{6}$")
SCHEMA = {"name": str, "fits": list, "tone": list, "why": str, "fonts": dict, "colors": dict, "radius": int}


def check_schema(path):
    p = json.loads(path.read_text())
    assert set(p) == set(SCHEMA), f"{path.name}: keys {sorted(p)}"
    for k, t in SCHEMA.items():
        assert isinstance(p[k], t), f"{path.name}: {k} is not {t.__name__}"
    assert p["name"] == path.stem, f"{path.name}: name must match the file name"
    assert p["fits"] and set(p["fits"]) <= set(MODES), f"{path.name}: fits {p['fits']}"
    assert set(p["fonts"]) == {"display", "text", "figures"}, f"{path.name}: fonts keys"
    assert not {f.lower() for f in p["fonts"].values()} & ENGINE_FONTS, f"{path.name}: engine-default font"
    c = p["colors"]
    assert set(c) == {"ink", "paper", "accent", "muted", "data"}, f"{path.name}: colors keys"
    hexes = [c["ink"], c["paper"], c["accent"], c["muted"], *c["data"]]
    assert all(HEX.match(h) for h in hexes), f"{path.name}: colours must be 6-digit upper-case hex"
    assert not set(hexes) & OFFICE_COLORS, f"{path.name}: Office default colour"
    assert c["data"][0] == c["accent"], f"{path.name}: data ramp starts with the accent"


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)

if __name__ == "__main__":
    d = Path(tempfile.mkdtemp())
    assert len(presets()) == 3  # load() asserts each preset's contrast
    for f in sorted(PRESETS.glob("*.json")):
        check_schema(f)
    weak = json.loads((PRESETS / "swiss-editorial.json").read_text())
    weak["colors"]["muted"] = "8C8780"  # 3.2:1 on its paper: fine for a line, too faint for a caption
    (d / "weak.json").write_text(json.dumps(weak))
    try:
        load(d / "weak.json")
        raise SystemExit("load() accepted a muted colour under 4.5:1")
    except AssertionError:
        pass

    hist = d / "history.json"
    picks = [deal("stage", history=hist)["name"] for _ in range(20)]
    assert all(a != b for a, b in zip(picks, picks[1:])), f"same preset twice in a row: {picks}"
    assert deal("loop")["name"] == "dark-keynote"  # the only loop preset
    assert "formal" in deal("desk", tone="formal")["tone"]

    src, dst = d / "in.pptx", d / "out.pptx"
    Presentation().save(src)
    apply(PRESETS / "executive-clean.json", src, dst)
    assert theme_fonts(Presentation(dst)) == ("Source Serif 4", "Source Sans 3")
    xml = Presentation(dst).slide_master.part.part_related_by(
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme").blob.decode()
    assert '<a:accent1><a:srgbClr val="1F6F5C"/></a:accent1>' in xml and "4472C4" not in xml

    # --preset pins; DECK_DESIGN.md carries tokens, the mode's floor and the exact commands
    assert pick("dark-keynote", "loop")["name"] == "dark-keynote"
    md = design_md(pick("swiss-editorial", "desk"), "desk")
    assert "#C4301A" in md and "Archivo" in md and "10 pt" in md
    assert "deck_lint.py deck.pptx --mode desk\n" in md  # no brand flags for a preset
    brand = {**pick("executive-clean", "stage"), "fonts": {"display": "Calibri", "text": "Calibri", "figures": "Calibri"}}
    brand["colors"] = {**brand["colors"], "accent": "4472C4"}
    md = design_md(brand, "stage", "brand.json")
    assert '--brand-font "Calibri" --brand-color 4472C4' in md and "apply brand.json" in md

    out = d / "DECK_DESIGN.md"
    r = run(SCRIPTS / "deal_theme.py", "deal", "--mode", "stage", "--preset", "auto", "--out", out)
    assert r.returncode == 0 and out.read_text().startswith("# DECK_DESIGN"), r.stderr
    assert json.loads(r.stdout)["name"] in out.read_text()
    assert run(SCRIPTS / "deal_theme.py", "deal", "--preset", "nope").returncode != 0

    # render_slides: --help works, --check reports both tools and exits 1 iff one is missing
    r = run(SCRIPTS / "render_slides.py", "--help")
    assert r.returncode == 0 and "--out-dir" in r.stdout and "--dpi" in r.stdout
    r = run(SCRIPTS / "render_slides.py", "--check")
    assert "soffice:" in r.stdout and "pdftoppm:" in r.stdout
    assert r.returncode == (1 if "MISSING" in r.stdout else 0)
    print("ok")
