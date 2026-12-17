# PPT tells

A tell is a choice nobody made: what the engine or the model does by default. One tell alone is
rarely fatal. Three together and the audience stops reading and starts judging. Each entry gives
the name (use it in reviews), why it gives the deck away, and the fix. `[lint]` marks the ones
`deck_lint.py` catches. The rest are for your eyes on the rendered slides.

## Argument

| Tell | Why it reads as generated | Fix |
|---|---|---|
| **Label titles** `[lint: warns on titles under 4 words]` | "Overview", "Key Benefits", "Our Solution": topics, not points. The model fills a section outline. | A claim sentence (SKILL.md step 1). |
| **Topic order** | Slides follow a table of contents (Problem, Solution, Market, Team) instead of an argument. | Order by what the audience must believe first to accept the ask. |
| **Shell slides** `[lint]` | Agenda, Introduction, Thank you, Questions?, Q&A. They take up time and say nothing. | Cut them. The last slide is the ask. |
| **Echo body** | The bullets restate the title in smaller words. | The body is *evidence*: a number, a chart, a quote, a photo. |
| **Balanced-everything** | Every option gets equal space and three pros and cons. The model avoids taking a position. | Recommend one. Show why the others lose, briefly. |
| **Rule of three** | Three pillars, three steps, three benefits, every time. | Use the real count. Two is fine. Five is fine. |
| **Invented precision** | "Boosts efficiency by 47%" with no source. | Real number with a source line, or an honest placeholder. |
| **Projection as fact** | A forecast, target or hypothesis written in the same tense as a measured result. | Label it on the slide: "projected", "target", "hypothesis", with the basis in the source line. |
| **Dropped caveat** | Cutting text for the slide removed the qualifier that made the claim true (sample size, date, region). | Keep the caveat in the title or source line; cut something else. |
| **Manufactured urgency** | "Critical", "urgent", "now or never" with nothing on the slide to show it. | Show the cost of waiting as a number or a date, or drop the urgency. |

## Structure and layout

| Tell | Why it reads as generated | Fix |
|---|---|---|
| **Bullet stack** `[lint]` | Title + 4-7 bullets, the stock "Title and Content" layout, on most slides. | One claim, one piece of evidence. Lists only when items are truly parallel (SKILL.md step 4). |
| **One mould** `[lint: repeated layout]` | Every slide has the same geometry. Nothing signals a change of section or weight. | Rotate forms (layouts.md); the ledger's rhythm rules. |
| **Card row** | Three or four identical rounded cards, each icon + heading + two lines. | A table, a comparison, or the strongest item alone with the rest in notes. |
| **Icon-in-circle row** | Coloured circles with white glyphs above each column. Pure decoration. | Remove the icons. Make the words or a real picture carry it. |
| **Numbered-circle process** | 1-2-3-4 in circles joined by arrows, always horizontal, always equal. | A flow built for this process: show the step that matters bigger, or the loop if it loops. |
| **Edge hugging** `[lint]` | Boxes 0.1-0.3 in from the slide edge, neither inside a margin nor bleeding. | Inside the 0.6 / 0.4 in margins, or bleed past the edge. |
| **Drifting edges** `[lint: off-grid / many left edges]` | Text boxes start at slightly different x positions from slide to slide; the deck jitters when you click through. | Snap every left edge to a column edge. |
| **Centred everything** | Centred titles and centred body text on content slides. | Left-align content. Centre only short cover or divider text. |
| **Left accent stripe** | A thin coloured bar down the left of a card or title. | Delete it. Use space and type weight for grouping. |
| **Key-takeaways box** | A tinted box at the bottom repeating the slide. | If it is the point, it is the title. |
| **Empty placeholder** `[lint]` | "Click to add text" left in the file. Visible in edit mode, often to the client. | Delete unused placeholders. |
| **Filled to the edges** | Every area holds something; no part of the slide rests. | Leave at least a third of a Stage slide empty. Empty space is the frame for the claim. |

## Type

| Tell | Why it reads as generated | Fix |
|---|---|---|
| **Engine font** `[lint]` | Calibri, Calibri Light, Aptos, Arial: the theme default nobody changed. | Faces chosen for the subject, embedded or installed (SKILL.md step 3). |
| **Font salad** `[lint]` | Three or more families on one deck. | Two at most, a third only for figures. |
| **Small text** `[lint]` | Body under the mode's floor, usually from auto-shrink. | Cut words until it fits at the floor size. |
| **Auto-shrink** `[lint]` | `normAutofit` with a font scale: PowerPoint is hiding too much text. | Cut or split. |
| **Flat hierarchy** | Title and body differ by 4 pt and nothing else. | At least 1.5x size step plus weight or colour. |
| **Caps-spaced eyebrows** | A tiny letter-spaced capital label above every title ("KEY INSIGHT"). | Delete unless it is real navigation (a section name in a long Desk deck). |

## Colour and surface

| Tell | Why it reads as generated | Fix |
|---|---|---|
| **Office palette** `[lint]` | `#4472C4` blue, `#ED7D31` orange and friends, or the 2023 `#156082` set. | The deck palette, also set as the master's theme colours. |
| **Theme-styled shapes** `[lint]` | python-pptx autoshapes keep the theme's style: accent-blue fill and darker outline. | Set fill and line explicitly on every shape (line off unless the line is the point). |
| **Default table** `[lint]` | "Medium Style 2 - Accent 1": blue header, banded rows. | Plain table: hairline rules, no bands, the key row highlighted (charts.md > Tables). |
| **Blue-to-purple gradient** `[lint: gradient fill]` | The AI cover. Also teal-to-blue, pink-to-orange. | Flat paper, a real photo, or the brand colour solid. |
| **Drop shadows and bevels** `[lint]` | Shapes float for no reason. | Flat. A shadow needs a reason in the ledger. |
| **Accent everywhere** | Every heading, icon, line and number in the accent. | One accented thing per slide. |
| **Pure black** `[lint]` | `#000000` text on white is harsher than any designed deck. | A very dark tinted neutral. |
| **Low contrast** `[lint: where colours are explicit]` | Grey on grey, white on a light photo. | AA: 4.5:1, or 3:1 at 24 pt and up. |

## Images and decoration

| Tell | Why it reads as generated | Fix |
|---|---|---|
| **Stretched image** `[lint]` | Aspect ratio changed to fit a box. Logos especially. | Crop to fill, never scale one axis. |
| **Stock metaphor** | Handshake, lightbulb, chess piece, rocket, mountain summit, people around a laptop. | The real product, place, people or data. No picture beats a metaphor picture. |
| **AI illustration** | Smooth 3D blobs, purple isometric people, glossy abstract waves. | Same as above. |
| **Emoji** `[lint]` | Emoji as bullets or icons. | Delete. |
| **Decorative icons** | An icon next to every heading, meaning nothing. | Icons only where faster than the word. |
| **Fake UI** | A grey wireframe "dashboard" standing in for the product. | A real screenshot, or a placeholder that says what goes there. |

## Data

| Tell | Why it reads as generated | Fix |
|---|---|---|
| **3D chart** `[lint]` | Distorts values; nobody who works with data uses it. | 2D. |
| **Legend for one series** `[lint]` | Legend restates the title. | Remove legend; label directly. |
| **Default chart colours** `[lint]` | Every series in a different theme colour. | Grey for context, accent for the series the claim is about. |
| **Heavy gridlines** `[lint]` | Major gridlines in grey compete with the data. | Remove, or label the values directly. |
| **Pie salad** `[lint]` | A pie with 6+ slices. | A sorted bar chart. |
| **Chart without a point** | Title says "Revenue by quarter"; the reader has to find the finding. | Title states what the chart shows; highlight that part. |

## Copy

| Tell | Why it reads as generated | Fix |
|---|---|---|
| **Slop vocabulary** `[lint]` | unlock, elevate, seamless, leverage, empower, cutting-edge, next-gen, game-changer, revolutionize, robust, synergy, delve, harness, "in today's fast-paced world". | Plain verbs, concrete nouns, the actual mechanism. |
| **Em-dash habit** `[lint: warns]` | Em dashes in every second line are a model fingerprint. | Full stops, commas, colons. |
| **Colon titles** | "Innovation: The Key to Growth". Two-part titles that say nothing twice. | One claim sentence. |
| **Adjective inflation** | "Powerful, intuitive, comprehensive solution". | Remove the adjectives; show the proof instead. |

## Engine fingerprints

Telltales of the generator itself, worth checking by name:

- **python-pptx:** the default template is **4:3** (10 x 7.5 in); set `prs.slide_width = Inches(13.333)`
  first. Autoshapes inherit theme blue fill and outline. Tables get the blue banded style.
  Theme fonts are Calibri. Layout 1 is "Title and Content".
- **pptxgenjs:** default layout is `LAYOUT_16x9` at 10 x 5.625 in. Fine, but the grid in layouts.md is
  in 13.333 in units: use `LAYOUT_WIDE` or scale every coordinate by 0.75. Default font Arial 18.
- **html2pptx-style converters:** boxes land a few pixels off-grid after conversion; text boxes get
  fixed heights that clip on fonts the machine does not have. Lint the output, not the HTML.
- **Any LLM-made deck:** every slide has the same number of elements. Real decks vary: a slide with
  one number, a slide with a dense table.
