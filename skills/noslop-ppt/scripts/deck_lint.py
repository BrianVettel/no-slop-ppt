#!/usr/bin/env python3
"""Measure a .pptx for the tells in references/tells.md.

usage: deck_lint.py deck.pptx [--mode stage|desk|loop] [--brand-font NAME]... [--brand-color HEX]...
Last line: LINT: PASS | LINT: WARN n | LINT: FAIL n. Exit code 1 on any FAIL.
Needs python-pptx.
"""
import argparse
import math
import re
import sys
from collections import Counter

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER
from pptx.enum.dml import MSO_FILL
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

EMU = 914400
MODES = {  # words on a slide, smallest text pt, max list items
    "stage": (30, 18, 5),
    "desk": (120, 10, 7),
    "loop": (15, 24, 3),
}
ENGINE_FONTS = {"calibri", "calibri light", "aptos", "aptos display", "aptos narrow", "arial", "times new roman"}
OFFICE_COLORS = {"4472C4", "ED7D31", "A5A5A5", "FFC000", "5B9BD5", "70AD47",  # Office 2013-2022
                 "156082", "E97132", "196B24", "0F9ED5", "A02B93", "4EA72E",  # Office 2023+
                 "1F497D", "4F81BD", "C0504D", "9BBB59", "8064A2", "4BACC6", "F79646"}  # Office 2007
DEFAULT_TABLE_STYLE = "{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"  # Medium Style 2 - Accent 1
SHELL_ALWAYS = re.compile(r"^\s*(thank\s*you|thanks|questions\??|any questions\??|q\s*&\s*a)[\s.!?]*$", re.I)
SHELL_STAGE = re.compile(r"^\s*(agenda|overview|introduction|contents|table of contents)\s*$", re.I)
SLOP = re.compile(r"\b(unlock\w*|elevat\w*|seamless\w*|leverag\w*|empower\w*|cutting[- ]edge|next[- ]gen\w*|"
                  r"game[- ]chang\w*|revolutioni[sz]\w*|robust|synerg\w*|delv\w*|harness\w*|supercharg\w*|"
                  r"in today's|fast-paced|world-class|best-in-class|paradigm|holistic)\b", re.I)
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️]")
GRID_EDGES = [0.6 + n * 1.0278 for n in range(12)]  # layouts.md, 13.333 x 7.5 only
MARGIN_X, MARGIN_Y = 0.6, 0.4


def inches(v):
    return (v or 0) / EMU


def theme_fonts(prs):
    try:
        xml = prs.slide_master.part.part_related_by(RT.THEME).blob.decode("utf8", "ignore")
    except KeyError:
        return None, None
    major = re.search(r"<a:majorFont>\s*<a:latin typeface=\"([^\"]*)\"", xml)
    minor = re.search(r"<a:minorFont>\s*<a:latin typeface=\"([^\"]*)\"", xml)
    return (major.group(1) if major else None), (minor.group(1) if minor else None)


def luminance(hexrgb):
    def ch(c):
        c = int(c, 16) / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = hexrgb[0:2], hexrgb[2:4], hexrgb[4:6]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def solid_rgb(fill):
    try:
        if fill.type == MSO_FILL.SOLID and fill.fore_color.type is not None:
            return str(fill.fore_color.rgb)
    except (AttributeError, TypeError, ValueError):
        pass  # theme colour or no colour: not resolvable without the theme
    return None


def walk(shapes):
    for s in shapes:
        if s.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(s.shapes)
        else:
            yield s


def is_title(shape):
    return shape.is_placeholder and shape.placeholder_format.type in (
        PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE)


def slide_title(slide):
    texts = [s for s in walk(slide.shapes) if s.has_text_frame and s.text_frame.text.strip()]
    for s in texts:
        if is_title(s):
            return s.text_frame.text.strip()
    texts = [s for s in texts if s.top is not None]
    return min(texts, key=lambda s: s.top).text_frame.text.strip() if texts else ""


def fingerprint(slide):
    out = []
    for s in walk(slide.shapes):
        kind = ("pic" if s.shape_type == MSO_SHAPE_TYPE.PICTURE else
                "chart" if getattr(s, "has_chart", False) else
                "table" if getattr(s, "has_table", False) else
                "text" if s.has_text_frame and s.text_frame.text.strip() else "shape")
        b = lambda v: round(inches(v) * 2)  # half-inch buckets
        out.append((kind, b(s.left), b(s.top), b(s.width), b(s.height)))
    return tuple(sorted(out))


def lint(path, mode="stage", brand_fonts=(), brand_colors=()):
    max_words, min_pt, max_items = MODES[mode]
    brand_fonts = {f.lower() for f in brand_fonts}
    brand_colors = {c.upper().lstrip("#") for c in brand_colors}
    prs = Presentation(path)
    W, H = inches(prs.slide_width), inches(prs.slide_height)
    major, minor = theme_fonts(prs)
    out = []  # (level, check, slide_no or 0, message)

    def add(level, check, n, msg):
        out.append((level, check, n, msg))

    if abs(W / H - 16 / 9) > 0.02:
        add("FAIL", "aspect", 0, f"slide is {W:.2f} x {H:.2f} in, not 16:9; set 13.333 x 7.5 in")
    on_grid_size = abs(W - 13.333) < 0.02 and abs(H - 7.5) < 0.02

    fonts, titles, prints, left_edges = Counter(), [], [], Counter()
    no_notes = []
    for n, slide in enumerate(prs.slides, 1):
        xml = slide._element.xml
        title = slide_title(slide)
        titles.append(title)
        prints.append(fingerprint(slide))
        words = 0

        if not title:
            add("WARN", "no-title", n, "no title found; every slide states one claim")
        elif SHELL_ALWAYS.match(title):
            add("FAIL", "shell-slide", n, f'"{title}" says nothing; end on the ask')
        elif SHELL_STAGE.match(title):
            add("FAIL" if mode != "desk" else "WARN", "shell-slide", n, f'"{title}" is a topic list, not a claim')
        elif len(title.split()) < 4 and n > 1 and not re.search(r"\d", title):  # big-number slides are fine
            add("WARN", "label-title", n, f'"{title}" is a label; write the claim as a sentence')

        if not (slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip()):
            no_notes.append(n)

        bg = None
        try:
            if not slide.follow_master_background:
                bg = solid_rgb(slide.background.fill)
        except AttributeError:
            pass

        for s in walk(slide.shapes):
            sx = s._element.xml
            # empty placeholder
            if s.is_placeholder and s.has_text_frame and not s.text_frame.text.strip():
                add("FAIL", "empty-placeholder", n, f'"{s.name}" is empty; delete it')
            # geometry: inside margins or bleeding, never between
            if s.left is not None and s.width and on_grid_size:
                l, t = inches(s.left), inches(s.top)
                r, b = l + inches(s.width), t + inches(s.height)
                tol = 0.05
                hug = ((0.01 < l < MARGIN_X - tol) or (W - MARGIN_X + tol < r < W - 0.01) or
                       (0.01 < t < MARGIN_Y - tol) or (H - MARGIN_Y + tol < b < H - 0.01))
                if hug:
                    add("FAIL", "edge-hug", n, f'"{s.name}" sits between the margin and the edge; move inside or bleed')
                if s.has_text_frame and s.text_frame.text.strip() and l > 0.01:
                    left_edges[round(l, 1)] += 1
                    if min(abs(l - e) for e in GRID_EDGES) > 0.06:
                        add("WARN", "off-grid", n, f'"{s.name}" left edge {l:.2f} in is not on a column edge')
            # pictures: stretched?
            if s.shape_type == MSO_SHAPE_TYPE.PICTURE and s.height:
                try:
                    pw, ph = s.image.size
                    vis_w = pw * (1 - s.crop_left - s.crop_right)
                    vis_h = ph * (1 - s.crop_top - s.crop_bottom)
                    if vis_h > 0 and abs((vis_w / vis_h) / (s.width / s.height) - 1) > 0.02:
                        add("FAIL", "stretched-image", n, f'"{s.name}" aspect ratio is distorted; crop, do not stretch')
                except Exception:
                    pass  # linked or unreadable image
            # theme-styled autoshape (blue fill + outline from the Office theme)
            if s.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE and "<p:style>" in sx and "<a:ln" not in sx:
                add("WARN", "theme-styled-shape", n, f'"{s.name}" uses the theme style; set fill and line explicitly')
            # charts
            if getattr(s, "has_chart", False):
                ch = s.chart
                cxml = ch._chartSpace.xml
                if re.search(r"<c:\w+3DChart", cxml):
                    add("FAIL", "3d-chart", n, "3D chart; use 2D")
                ctype = "PIE" if "<c:pieChart" in cxml or "<c:doughnutChart" in cxml else ""
                try:
                    series = list(ch.plots[0].series)
                except (IndexError, NotImplementedError, ValueError):  # 3D and exotic plots
                    series = []
                if ch.has_legend and len(series) == 1:
                    add("WARN", "one-series-legend", n, "legend on a single-series chart; label directly")
                if "PIE" in ctype and series and len(list(series[0].values)) > 5:
                    add("WARN", "pie-salad", n, "pie with more than 5 slices; use a sorted bar chart")
                try:
                    if ch.value_axis.has_major_gridlines:
                        add("WARN", "gridlines", n, "major gridlines on; remove or lighten")
                except (ValueError, AttributeError):
                    pass  # pie has no value axis
                if series and all("<a:solidFill" not in ser._element.xml for ser in series):
                    add("WARN", "default-chart-colors", n, "series use theme colours; accent the one that matters")
            # tables
            if getattr(s, "has_table", False) and DEFAULT_TABLE_STYLE in sx:
                add("FAIL", "default-table", n, "default blue banded table style; use plain rules")
            # text
            if not s.has_text_frame:
                continue
            tf = s.text_frame
            text = tf.text
            words += len(text.split())
            if "fontScale" in sx:
                add("FAIL", "auto-shrink", n, f'"{s.name}" text is auto-shrunk; cut or split')
            paras = [p for p in tf.paragraphs if p.text.strip()]
            if len(paras) >= 4 and sum(len(p.text.split()) for p in paras) / len(paras) <= 14:
                lvl = "FAIL" if len(paras) > max_items else ("WARN" if mode != "desk" else None)
                if lvl:
                    add(lvl, "bullet-stack", n, f'"{s.name}" is a {len(paras)}-line list; one claim, one piece of evidence')
            if mode == "stage" and any(p.level > 0 for p in paras):
                add("FAIL", "nested-bullets", n, "nested bullets in a Stage deck")
            if EMOJI.search(text):
                add("FAIL", "emoji", n, f'emoji in "{s.name}"')
            for m in set(w.lower() for w in SLOP.findall(text)):
                add("WARN", "slop-word", n, f'"{m}"; say what it actually does')
            if "—" in text:
                add("WARN", "em-dash", n, "em dash; use a full stop, comma or colon")
            fill_bg = solid_rgb(s.fill) if hasattr(s, "fill") else None
            ground = fill_bg or bg
            sizes = []
            for p in tf.paragraphs:
                for r in p.runs:
                    if not r.text.strip():
                        continue
                    name = r.font.name or (major if is_title(s) else minor)
                    if name:
                        fonts[name] += 1
                    if r.font.size:
                        sizes.append(r.font.size.pt)
                        if r.font.size.pt < min_pt:
                            add("FAIL", "small-text", n, f'{r.font.size.pt:g} pt in "{s.name}"; {mode} floor is {min_pt} pt')
                    rgb = None
                    try:
                        if r.font.color and r.font.color.type is not None:
                            rgb = str(r.font.color.rgb)
                    except AttributeError:
                        pass
                    if rgb and ground:
                        need = 3.0 if (r.font.size and r.font.size.pt >= 24) else 4.5
                        c = contrast(rgb, ground)
                        if c < need:
                            add("FAIL", "contrast", n, f'#{rgb} on #{ground} is {c:.1f}:1 in "{s.name}", needs {need}:1')
            # rough overflow estimate
            # ponytail: average glyph width 0.5em, no real text shaping; render the deck for the truth
            if sizes and tf.word_wrap is not False and s.width and s.height and "spAutoFit" not in sx:
                pt = max(set(sizes), key=sizes.count)
                cpl = max(1, inches(s.width) * 72 / (pt * 0.5))
                lines = sum(max(1, math.ceil(len(p.text) / cpl)) for p in tf.paragraphs)
                if lines * pt * 1.2 / 72 > inches(s.height) * 1.15 + 0.1:
                    add("WARN", "overflow", n, f'"{s.name}" text likely overflows its box')

        # colours on the slide
        for hexv in set(re.findall(r'<a:srgbClr val="([0-9A-Fa-f]{6})"', xml)):
            hv = hexv.upper()
            if hv in OFFICE_COLORS and hv not in brand_colors:
                add("FAIL", "office-color", n, f"#{hv} is an Office theme default")
            if hv == "000000":
                add("WARN", "pure-black", n, "#000000; use a dark tinted neutral")
        if "<a:gradFill" in xml:
            add("WARN", "gradient", n, "gradient fill; write the reason in the ledger or go flat")
        if "<a:outerShdw" in xml or "<a:sp3d" in xml or "<a:scene3d" in xml:
            add("WARN", "shadow-3d", n, "shadow, bevel or 3D effect; flat unless there is a reason")
        if words > max_words:
            add("FAIL", "word-count", n, f"{words} words; {mode} ceiling is {max_words}")

    # deck-level
    for f, _ in fonts.items():
        if f.lower() in ENGINE_FONTS and f.lower() not in brand_fonts:
            add("FAIL", "engine-font", 0, f'"{f}" is the engine default; choose faces for the subject')
    if len(fonts) > 3:
        add("FAIL", "font-salad", 0, f"{len(fonts)} font families: {', '.join(fonts)}")
    for i in range(2, len(prints)):
        if prints[i] == prints[i - 1] == prints[i - 2]:
            add("FAIL", "one-mould", i + 1, f"slides {i - 1}-{i + 1} have the same layout")
    if len(prints) >= 6 and len(set(prints)) / len(prints) < 0.5:
        add("WARN", "one-mould", 0, f"{len(set(prints))} distinct layouts in {len(prints)} slides")
    if len(left_edges) > 8:
        add("WARN", "drifting-edges", 0, f"text starts at {len(left_edges)} different x positions; snap to the grid")
    if mode == "stage" and no_notes:
        add("WARN", "no-notes", 0, f"no speaker notes on slides {', '.join(map(str, no_notes))}")
    return out, titles


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--mode", choices=MODES, default="stage")
    ap.add_argument("--brand-font", action="append", default=[], help="a real brand font that is also an engine default")
    ap.add_argument("--brand-color", action="append", default=[], help="a real brand colour that is also an Office default")
    a = ap.parse_args(argv)
    findings, titles = lint(a.deck, a.mode, a.brand_font, a.brand_color)
    for level, check, n, msg in sorted(findings, key=lambda f: (f[0] != "FAIL", f[2])):
        print(f"{level:4}  {check:20} {'slide ' + str(n) if n else 'deck':9} {msg}")
    print("\nTitles (read them in order: is the argument there?)")
    for n, t in enumerate(titles, 1):
        print(f"  {n:2}. {t.replace(chr(10), ' ')}")
    fails = sum(f[0] == "FAIL" for f in findings)
    warns = len(findings) - fails
    print(f"\nLINT: FAIL {fails}" if fails else f"\nLINT: WARN {warns}" if warns else "\nLINT: PASS")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
