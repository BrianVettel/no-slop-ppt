#!/usr/bin/env python3
"""Render a .pptx to PNGs for the visual check.

  render_slides.py deck.pptx [--out-dir rendered_slides] [--dpi 150]
  render_slides.py --check          # report soffice / pdftoppm, exit 1 if either is missing

Needs LibreOffice (soffice) for the PDF and poppler (pdftoppm) for the PNGs. Writes
<out-dir>/slide-N.png; open every one before reporting.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

INSTALL = {"soffice": "brew install --cask libreoffice  |  apt install libreoffice-impress",
           "pdftoppm": "brew install poppler  |  apt install poppler-utils"}


def tools():
    return {"soffice": shutil.which("soffice") or shutil.which("libreoffice"), "pdftoppm": shutil.which("pdftoppm")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck", nargs="?")
    ap.add_argument("outdir", nargs="?", help="same as --out-dir")
    ap.add_argument("--out-dir", dest="out_dir")
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--check", action="store_true", help="only report the renderer dependencies")
    a = ap.parse_args(argv)
    found = tools()
    missing = [t for t, path in found.items() if not path]
    if a.check:
        for t, path in found.items():
            print(f"{t}: {path or 'MISSING (' + INSTALL[t] + ')'}")
        sys.exit(1 if missing else 0)
    if not a.deck:
        ap.error("deck is required (or pass --check)")
    if missing:
        sys.exit("render: missing " + ", ".join(f"{t} ({INSTALL[t]})" for t in missing)
                 + ". Visual check NOT done; say so in the report.")
    out = Path(a.out_dir or a.outdir or "rendered_slides")
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([found["soffice"], "--headless", "--convert-to", "pdf", "--outdir", str(out), a.deck],
                   check=True, timeout=300)
    pdf = out / (Path(a.deck).stem + ".pdf")
    subprocess.run([found["pdftoppm"], "-png", "-r", str(a.dpi), str(pdf), str(out / "slide")], check=True, timeout=300)
    pngs = sorted(out.glob("slide-*.png"))
    print("\n".join(str(p) for p in pngs))
    print(f"render: {len(pngs)} slides in {out}/. Open each PNG before reporting.")


if __name__ == "__main__":
    main()
