#!/usr/bin/env python3
"""Build the sample deck from STORYBOARD.md and DECK_DESIGN.md.

  build_deck.py [--font-dir DIR]   # DIR holds Archivo.ttf so the chart PNG is drawn in the deck face

Every number is a TEST FIXTURE and is labelled so on its slide.
"""
import argparse
import json
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from lxml import etree

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent / "skills/noslop-ppt"
PRESET = json.loads((SKILL / "presets/swiss-editorial.json").read_text())
C = PRESET["colors"]
FIG = PRESET["fonts"]["figures"]
NO_STYLE = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # charts.md > Tables
FIXTURE = "Test fixture, not measured: [replace with eval run]"


def rgb(h):
    return RGBColor.from_string(h)


def text(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP):
    """paras: list of (text, pt, colour, bold, font_or_None, line_spacing)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap, tf.auto_size, tf.vertical_anchor = True, MSO_AUTO_SIZE.NONE, anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0  # left edge sits on the column
    for i, (t, pt, col, bold, font, ls) in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = ls
        p.space_after = Pt(pt * 0.4)
        r = p.add_run()
        r.text = t
        r.font.size, r.font.bold, r.font.color.rgb = Pt(pt), bold, rgb(col)
        if font:
            r.font.name = font
    return tb


def title(slide, t, pt=40):
    return text(slide, 0.6, 0.4, 9.05, 1.2, [(t, pt, C["ink"], True, None, 1.05)])


def source(slide, t=FIXTURE):
    text(slide, 0.6, 6.75, 8.02, 0.35, [(t, 18, C["muted"], False, None, 1.0)], anchor=MSO_ANCHOR.BOTTOM)


def rule(slide, x, y, w, col=None):
    s = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Pt(1))  # 1 = rectangle
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(col or C["ink"])
    s.line.fill.background()
    return s


def new_slide(prs, notes):
    s = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(C["paper"])
    s.notes_slide.notes_text_frame.text = notes
    return s


def chart_templates(font_dir):
    """Exec the matplotlib block from references/charts.md with this deck's preset."""
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import font_manager
    for f in Path(font_dir).glob("*.ttf") if font_dir else []:
        font_manager.fontManager.addfont(str(f))
    code = re.search(r"```python\n(.*?)```", (SKILL / "references/charts.md").read_text(), re.S).group(1)
    ns = {}
    exec(code.replace("<skill>", str(SKILL)), ns)
    return ns


def build(out, font_dir=None):
    prs = Presentation(str(HERE / "themed.pptx"))
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    # 1 cover-claim
    s = new_slide(prs, "We compared classic RAG with a hybrid agentic design on the internal Q&A set. "
                       "The short version: the planning loop earns its cost on multi-hop questions and nowhere else. "
                       "All numbers in this deck are test fixtures until the real eval run lands.")
    text(s, 0.6, 2.6, 9.05, 3.0, [("Agentic retrieval pays off only on multi-hop questions", 60, C["ink"], True, None, 1.0)],
         anchor=MSO_ANCHOR.BOTTOM)
    text(s, 0.6, 5.8, 9.05, 0.5, [("ML platform architecture review, [date to confirm]", 24, C["muted"], False, None, 1.1)])

    # 2 compare
    s = new_slide(prs, "The router is a small classifier on the query. Simple lookups take the classic single pass. "
                       "Queries that need several documents joined go into the plan, retrieve, check loop. "
                       "Bridge: so where does that loop actually help?")
    title(s, "Hybrid agentic RAG adds a planning loop for hard queries")
    for x, head, rows, hot in ((0.6, "Classic RAG", ["Simple: one pass", "Multi-hop: one pass"], False),
                               (6.77, "Hybrid agentic", ["Simple: one pass", "Multi-hop: plan, retrieve, check"], True)):
        text(s, x, 2.0, 5.97, 0.6, [(head, 28, C["ink"], True, None, 1.0)])
        rule(s, x, 2.75, 5.97)
        for i, r in enumerate(rows):
            col = C["accent"] if hot and i == 1 else C["ink"]
            text(s, x, 3.1 + i * 1.3, 5.97, 0.9, [(r, 28, col, hot and i == 1, None, 1.1)])

    # 3 chart-led: dumbbell from charts.md
    s = new_slide(prs, "Accuracy by query type on the eval set, classic RAG against hybrid agentic. "
                       "Single-fact questions barely move; multi-hop questions move the most. "
                       "These values are test fixtures. Replace them with the real eval run before this deck is shown.")
    title(s, "The accuracy gain is largest on multi-hop questions")
    ns = chart_templates(font_dir)
    png = HERE / "dumbbell.png"
    ns["dumbbell"](["Single fact", "Comparison", "Aggregation", "Multi-hop"], [82, 64, 58, 41], [83, 71, 66, 63],
                   str(png), w=8.02, h=4.4, tags=("Classic", "Hybrid"))
    pic = s.shapes.add_picture(str(png), Inches(0.6), Inches(1.9), width=Inches(8.02))
    if pic.height > Inches(4.7):  # keep the aspect, fit the body zone
        ratio = Inches(4.7) / pic.height
        pic.height, pic.width = Inches(4.7), Emu(int(pic.width * ratio))
    text(s, 8.82, 2.2, 3.91, 2.0, [("Multi-hop: +22 points, the largest gap", 24, C["ink"], True, None, 1.15)])
    source(s, "Accuracy %. Fixture, not measured: [replace with eval run]")

    # 4 table
    s = new_slide(prs, "Always-agentic runs the loop on every query; hybrid only on the queries the router sends there. "
                       "Cost counts model and retrieval calls per 1,000 queries. Fixture values.")
    title(s, "Hybrid gets near-agentic accuracy at a third of the cost")
    data = [("Design", "Multi-hop accuracy", "p50 latency", "Cost / 1k queries"),
            ("Classic RAG", "41%", "1.1 s", "$0.40"),
            ("Always agentic", "65%", "4.8 s", "$2.10"),
            ("Hybrid agentic", "63%", "1.6 s", "$0.75")]
    widths = [3.91, 2.88, 2.66, 2.68]  # sums to 12.13, the 12-column span
    gf = s.shapes.add_table(len(data), 4, Inches(0.6), Inches(2.0), Inches(12.13), Inches(3.4))
    tbl = gf.table
    tbl.first_row, tbl.horz_banding = True, False
    gf._element.graphic.graphicData.tbl.tblPr.find(qn("a:tableStyleId")).text = NO_STYLE
    for i, w in enumerate(widths):
        tbl.columns[i].width = Inches(w)
    for r, row in enumerate(data):
        tbl.rows[r].height = Inches(0.85)
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.margin_left = Inches(0) if c == 0 else Inches(0.1)
            cell.margin_right = Inches(0.1) if c == 0 else Inches(0)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tcPr = cell._tc.get_or_add_tcPr()
            if r in (0, len(data) - 1):  # hairline under the header and under the last row
                ln = etree.SubElement(tcPr, qn("a:lnB"), w=str(Pt(1)))
                fill = etree.SubElement(ln, qn("a:solidFill"))
                etree.SubElement(fill, qn("a:srgbClr"), val=C["ink"])
                tcPr.insert(0, ln)
            cell.fill.background()
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
            run = p.add_run()
            run.text = val
            hot = r == len(data) - 1
            run.font.size = Pt(20 if r == 0 else 24)
            run.font.bold = r == 0 or hot
            run.font.color.rgb = rgb(C["muted"] if r == 0 else C["accent"] if hot else C["ink"])
            if r and c:
                run.font.name = FIG  # tabular figures
    source(s, FIXTURE)

    # 5 ask
    s = new_slide(prs, "Exit criteria for the pilot: multi-hop accuracy within 3 points of always-agentic, "
                       "p50 latency under 2 s, cost under $1 per 1,000 queries. Risk: router misroutes; we log every route.")
    text(s, 0.6, 1.6, 9.05, 2.6, [("Approve a two-week hybrid pilot on multi-hop queries", 54, C["ink"], True, None, 1.0)],
         anchor=MSO_ANCHOR.BOTTOM)
    rule(s, 0.6, 4.5, 9.05)
    text(s, 0.6, 4.8, 9.05, 1.6, [("[Owner] builds the query router by [date]", 24, C["ink"], False, None, 1.2),
                                   ("[Owner] reruns this eval on real traffic by [date]", 24, C["ink"], False, None, 1.2)])
    prs.save(out)
    print(f"built: {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--font-dir")
    build(HERE / "deck.pptx", ap.parse_args().font_dir)
