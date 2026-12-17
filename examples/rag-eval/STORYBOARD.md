# Agentic retrieval pays off only on multi-hop questions
Mode: Stage | Audience: ML platform leads choosing the retrieval design for an internal Q&A assistant; they know classic RAG | Decision: approve a two-week pilot of hybrid agentic RAG on multi-hop queries only
Material: none real. Every number is a TEST FIXTURE, labelled on the slide | Missing: real eval results (accuracy by query type, p50 latency, cost per 1k queries), pilot owner, dates

## System
Preset: swiss-editorial (reason: an evaluation reads like a printed report; one red marks the hybrid result)
Type: Archivo / Archivo / IBM Plex Mono  | Colour: ink 1C1B19, paper F4F1EA, accent C4301A, data ramp
Thread: the hybrid design is the only thing in red on every slide, so the eye follows one option through the deck

## Slides
| # | Claim (title) | Evidence | Form | Why this form | Notes carry |
|---|---|---|---|---|---|
| 1 | Agentic retrieval pays off only on multi-hop questions | sub-line: review, audience, date placeholder | cover-claim | states the finding before any method | why we ran the eval |
| 2 | Hybrid agentic RAG routes each query: one pass, or a planning loop | two columns, same rows: classic vs hybrid | compare | exactly two designs; the reader must see the extra loop | how the router decides |
| 3 | The gain is largest on multi-hop questions | dumbbell: classic to hybrid accuracy, 4 query types | chart-led | the change per type is the point; a dumbbell shows gap and direction | eval set, fixture caveat |
| 4 | The hybrid design adds cost only on the queries it reroutes | table: 3 designs x accuracy, latency, cost | table | three designs over three attributes, looked up | how cost is counted |
| 5 | Approve a two-week hybrid pilot on multi-hop queries | 2 next steps with owner and date placeholders | ask | ends on the decision, not "Questions?" | risks, exit criteria |
