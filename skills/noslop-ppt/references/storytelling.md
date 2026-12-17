# Storytelling: the spine and the ledger

The argument is designed before the slides. A beautiful deck in topic order is still slop.

## The spine

Write only the slide titles, in order, as full sentences. Read them aloud top to bottom:

- **Spine test:** someone who reads only the titles gets the argument and the ask.
- **Claim test:** each title could be wrong. "Market overview" cannot be wrong, so it says nothing.
  "Mid-size clinics are the only segment still growing" can be wrong, so it says something.
- **So-what test:** ask "so what?" of every title once. If the answer is better, it becomes the title.
- **Bridge test:** each slide answers the question the one before it raised. If the reader would ask
  "why this now?", a slide is missing or out of order. A term is defined before a slide relies on it.
- **Length:** a Stage title over about 15 words is two claims. Split the slide.

The cover title is a claim, or at least a precise promise. The last slide is the ask: what to approve,
buy, try or decide, with an owner or a date. No shell slides (agenda of topics, "Introduction",
"Questions?", "Thank you"). A Desk deck over 15 slides may have a contents slide that lists claims.

## Arcs by deck type

Starting shapes, not templates. Use the real number of steps.

| Deck | Arc |
|---|---|
| **Pitch** | The problem, felt (one customer, one number) > why now > what we do, shown working > proof (traction, a real user) > why us > the ask. |
| **Report / review** | The headline finding > what drove it > what it means for the reader > what we will do > what we need. Findings first, method in the notes or appendix. |
| **Proposal** | Their goal in their words > the gap > our approach (one, recommended) > what it costs and returns > what happens next week. |
| **Training** | What you will be able to do > one concept per slide with a worked example > a check (a question to answer) > the one-page recap. |
| **Keynote** | One idea stated early > three to five moments that each make it more true > what the audience should do differently tomorrow. |
| **Research / defence** | What is known > the gap > the question > the method and why it fits > the results that answer the question > what they mean > limits and next work. Planned work is labelled as planned, never shown as done. |
| **Progress update** | Where we said we would be > where we are > what changed and why > what is at risk > what we need. Use time order only when time is the point. |

A reference or documentation deck needs no arc: group it by what the reader will look up, and keep
claim titles.

## The thread

The one device the deck is remembered by. It comes *from the content*, never from a style catalogue:
a timeline that fills in as the story moves; the customer's own words set large on each divider;
one number every chart is indexed against; a map that gains a city per section. One thread. If you
need two sentences to describe it, it is not one.

## The storyboard ledger

Write `STORYBOARD.md` next to the deck before building. Every slide is built from its row and checked
against it.

```markdown
# <Deck title>
Mode: Stage | Audience: <who> | Decision: <the one ask>
Material: <real assets available> | Missing: <what the client must supply>

## System
Preset: <name from deal_theme.py, or "client brand"> (reason: <one line>)
Type: <display> / <text> / <figures>  | Colour: ink, paper, accent, data ramp
Thread: <one sentence, and where it comes from in the content>

## Slides
| # | Claim (title) | Evidence | Form | Why this form | Notes carry |
|---|---|---|---|---|---|
| 1 | ... | ... | cover-claim | ... | ... |
| 2 | ... | one chart: churn by month | chart-led | the March drop is the point | method, source |
```

**Form** is one of the forms in `layouts.md`. Rhythm rules:
- The same form never runs more than **two slides in a row** (dividers excepted).
- A deck of 8+ slides uses at least **five** different forms.
- At least one slide in three is not text-led (chart, number, photo, diagram, table).
