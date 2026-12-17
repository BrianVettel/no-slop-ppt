# Charts, tables, numbers

The evidence slides. Colours come from the deck's theme (`deal_theme.py apply`), so a native
chart starts in the deck palette; you still choose which series gets the accent.

## Charts
- **Native charts** in the deck's palette. Context series in a light neutral; the series or bar the
  claim is about in the accent. One accent per chart.
- **Title = the finding.** "Churn doubled after the March price change", not "Churn by month".
- **Label directly:** value labels on the bars that matter, series names at the line ends. Legend
  only when 3+ series cannot be labelled at the ends.
- **Axes:** no major gridlines, or very light ones. Start bar axes at zero. Thin axis lines or none.
  Round tick labels; units in the axis title or the title, not on every tick.
- **Choose by the question:** change over time, a line; comparing items, a sorted horizontal bar;
  part of a whole with 2-4 parts, a single stacked bar or a pie; distribution, a histogram or dots.
  No 3D, no doughnuts as decoration, no radar charts for a general audience.
- **Sort** bars by value unless the categories have their own order (months, stages).
- In python-pptx, after `add_chart`: set `chart.has_legend = False` (one series), set
  `value_axis.has_major_gridlines = False`, set each series' `format.fill` (bar) or `format.line`
  (line) explicitly, and set data labels on the points you want readable.

## Tables
- No vertical rules, no banding, no fill on the header. A thin rule under the header and between
  groups if needed. Remove the default style (python-pptx: replace the table's `tableStyleId` with
  `{2D5ABB26-0587-4C30-8999-92F81FD0307C}` "No Style, No Grid", then draw your own rules as cell
  borders).
- Numbers right-aligned, same decimals, tabular figures. Text left-aligned.
- Highlight the row or cell the title is about (accent text or a faint accent tint), nothing else.
- Stage: 5 rows by 4 columns at most. More belongs in the appendix or a Desk deck.

## Numbers
- Round to what the audience needs: "38%" not "38.27%"; "$4.2M" not "$4,213,887".
- Every number has a comparison (last year, the target, the competitor) and a source line.
- A missing number is a visible placeholder: `[churn Q3: to confirm]`. Never a plausible guess.

## Image charts (matplotlib)

Native first: an image chart cannot be restyled or re-read by the client. Use matplotlib only for a
form PowerPoint does not draw (dumbbell, slope) or for an HTML-designed deck. The rules above still
hold. Export at 300 DPI on a transparent ground, sized to the grid span it fills (a 6-column chart is
5.97 in wide), and place it with `add_picture(path, left, top, width=Inches(5.97))` so it is never
stretched. Drawn at the placed width, 1 pt in the image is 1 pt on the slide: `font.size` is the mode's
floor or more. matplotlib needs the deck's font file to draw in it
(`matplotlib.font_manager.fontManager.addfont(path)`); the face is then baked into the PNG.
Colours come from the deck's preset, never matplotlib's defaults. `pip install matplotlib`.

```python
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

P = json.load(open("<skill>/presets/swiss-editorial.json"))  # the preset in DECK_DESIGN.md
C = {k: "#" + v for k, v in P["colors"].items() if k != "data"}
plt.rcParams.update({
    "font.family": P["fonts"]["text"], "font.size": 18, "text.color": C["ink"],  # the mode's floor: 18 Stage, 24 Loop
    "axes.edgecolor": C["muted"], "axes.labelcolor": C["ink"], "xtick.color": C["ink"], "ytick.color": C["ink"],
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False, "legend.frameon": False,
})

def save(fig, path):
    fig.savefig(path, dpi=300, transparent=True, bbox_inches="tight")
    plt.close(fig)

def bar(labels, values, focus, path, w=5.97, h=3.5, fmt="{:.0f}"):
    """Sorted horizontal bars; the bar named `focus` in the accent, the rest muted, values on the bars."""
    pairs = sorted(zip(values, labels))
    fig, ax = plt.subplots(figsize=(w, h))
    bars = ax.barh([l for _, l in pairs], [v for v, _ in pairs],
                   color=[C["accent"] if l == focus else C["muted"] for _, l in pairs])
    ax.bar_label(bars, labels=[fmt.format(v) for v, _ in pairs], padding=4)
    ax.spines["bottom"].set_visible(False)
    ax.set_xticks([])  # direct labels replace the axis
    ax.set_xlim(0, max(values) * 1.15)  # bars start at zero
    save(fig, path)

def line(x, series, focus, path, w=8.02, h=3.8):
    """series = {name: [values]}; names at the line ends, no legend; `focus` in the accent."""
    fig, ax = plt.subplots(figsize=(w, h))
    for name, ys in series.items():
        hot = name == focus
        ax.plot(x, ys, color=C["accent"] if hot else C["muted"], lw=3 if hot else 1.5)
        ax.annotate(name, (x[-1], ys[-1]), xytext=(6, 0), textcoords="offset points", va="center",
                    color=C["accent"] if hot else C["muted"], fontweight="bold" if hot else "normal")
    save(fig, path)

def dumbbell(labels, before, after, path, w=5.97, h=3.5, tags=("2024", "2025")):
    """Before/after per item: muted dot, line, accent dot. Sorted by the change; tags name the dots on the top row."""
    rows = sorted(zip(labels, before, after), key=lambda r: r[2] - r[1])
    fig, ax = plt.subplots(figsize=(w, h))
    for i, (l, b, a) in enumerate(rows):
        ax.plot([b, a], [i, i], color=C["muted"], lw=2, zorder=1)
        ax.scatter([b], [i], color=C["muted"], s=60, zorder=2)
        ax.scatter([a], [i], color=C["accent"], s=60, zorder=2)
        out = 8 if a >= b else -8  # label on the far side of the accent dot, never on the line
        ax.annotate(f"{a:g}", (a, i), xytext=(out, 0), textcoords="offset points", va="center",
                    ha="left" if out > 0 else "right")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5, integer=True))  # round ticks
    top, (_, b, a) = len(rows) - 1, rows[-1]
    for x, tag, col in ((b, tags[0], C["muted"]), (a, tags[1], C["accent"])):
        ax.annotate(tag, (x, top), xytext=(0, 14), textcoords="offset points", ha="center", color=col)
    ax.set_ylim(-0.5, top + 0.8)  # room for the tags
    save(fig, path)

def slope(labels, start, end, focus, path, w=4.94, h=4.2, tags=("2024", "2025")):
    """Two columns, one line per item, labels and values at both ends; `focus` in the accent."""
    fig, ax = plt.subplots(figsize=(w, h))
    for l, s, e in zip(labels, start, end):
        col = C["accent"] if l == focus else C["muted"]
        ax.plot([0, 1], [s, e], color=col, lw=3 if l == focus else 1.5, marker="o")
        ax.annotate(f"{l} {s:g}", (0, s), xytext=(-8, 0), textcoords="offset points", ha="right", va="center", color=col)
        ax.annotate(f"{e:g}", (1, e), xytext=(8, 0), textcoords="offset points", va="center", color=col)
    ax.set_xticks([0, 1], tags)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    save(fig, path)
```

The chart's title is the slide title (the finding), so the image carries none. The source line goes in
the slide's foot zone, not in the image.
