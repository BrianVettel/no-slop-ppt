"""Run: python3 tests/test_deck_lint.py  (needs python-pptx)"""
import sys
import tempfile
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/noslop-ppt/scripts"))
from deck_lint import lint  # noqa: E402

INK, PAPER, ACCENT, MUTED = RGBColor(0x1C, 0x1F, 0x24), RGBColor(0xF6, 0xF3, 0xEE), RGBColor(0xB4, 0x4A, 0x1E), RGBColor(0xB9, 0xB4, 0xAC)


def sloppy(path):
    prs = Presentation()  # 4:3, Calibri, Office theme
    s = prs.slides.add_slide(prs.slide_layouts[1])  # Title and Content
    s.shapes.title.text = "Overview"
    body = s.placeholders[1].text_frame
    body.text = "🚀 Unlock seamless synergy"
    for t in ["Point two here", "Point three here", "Point four here", "Point five here", "Point six here"]:
        body.add_paragraph().text = t
    s = prs.slides.add_slide(prs.slide_layouts[1])
    s.shapes.title.text = "Market"  # body placeholder left empty
    data = CategoryChartData()
    data.categories = ["A", "B"]
    data.add_series("S", (1, 2))
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1), Inches(2), Inches(4), Inches(3), data).chart
    bar = ch._chartSpace.xpath(".//c:barChart")[0]
    bar.tag = bar.tag.replace("barChart", "bar3DChart")  # python-pptx cannot write 3D charts
    s.shapes.add_table(2, 2, Inches(5), Inches(2), Inches(4), Inches(2))
    s = prs.slides.add_slide(prs.slide_layouts[0])
    s.shapes.title.text = "Thank You"
    prs.save(path)


def text(slide, s, x, y, w, h, size, font="Fraunces", color=INK):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.text_frame.word_wrap = True
    r = tb.text_frame.paragraphs[0].add_run()
    r.text, r.font.size, r.font.name = s, Pt(size), font
    r.font.color.rgb = color
    return tb


def clean(path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]

    def slide(notes):
        s = prs.slides.add_slide(blank)
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = PAPER
        s.notes_slide.notes_text_frame.text = notes
        return s

    s = slide("Open with the March number.")
    text(s, "Mid-size clinics are the only segment still growing", 0.6, 2.6, 9.05, 2.0, 48)
    text(s, "Board review, 12 January", 0.6, 4.8, 6.99, 0.5, 24, "IBM Plex Sans")

    s = slide("Source: billing export, Jan-Dec.")
    text(s, "Churn doubled after the March price change", 0.6, 0.4, 9.05, 1.2, 40)
    data = CategoryChartData()
    data.categories = ["Jan", "Feb", "Mar", "Apr"]
    data.add_series("Churn %", (2.1, 2.0, 4.3, 4.1))
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.9),
                            Inches(8.02), Inches(4.7), data).chart
    ch.has_legend = False
    ch.value_axis.has_major_gridlines = False
    ser = ch.plots[0].series[0]
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = MUTED
    text(s, "Source: billing export 2026", 0.6, 6.75, 8.02, 0.35, 18, "IBM Plex Sans")

    s = slide("Pause here.")
    text(s, "4.3%", 0.6, 1.6, 8.02, 3.0, 160, color=ACCENT)
    text(s, "monthly churn in March, up from 2.1% in February", 0.6, 4.8, 8.02, 0.6, 24, "IBM Plex Sans")

    s = slide("The ask.")
    text(s, "Approve the clinic-tier pilot by 30 January", 0.6, 2.0, 9.05, 2.0, 44)
    prs.save(path)


def checks(findings, level):
    return {c for lv, c, _, _ in findings if lv == level}


if __name__ == "__main__":
    d = Path(tempfile.mkdtemp())
    sloppy(d / "sloppy.pptx")
    clean(d / "clean.pptx")

    f, _ = lint(d / "sloppy.pptx")
    fails = checks(f, "FAIL")
    for expected in ["aspect", "bullet-stack", "emoji", "empty-placeholder", "3d-chart",
                     "default-table", "shell-slide", "engine-font"]:
        assert expected in fails, f"sloppy deck should FAIL {expected}; got {sorted(fails)}"
    assert "slop-word" in checks(f, "WARN")

    f, titles = lint(d / "clean.pptx")
    assert not f, f"clean deck should pass, got {f}"
    assert titles[0].startswith("Mid-size clinics")
    print("ok")
