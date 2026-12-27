# Shared AI memory V2 — entry point
Status: merged reference protocol; independent live acceptance pending. Public repository: protocol only; never store private records, raw conversations, tokens, or personal identifiers here.
For a known domain, directly fetch its canonical owner on task entry; use this index only when routing is unclear. Choose only the required domain(s). Resolve the current ref, read only relevant ranges, and cite repository/path@commit. Existing domain boot contracts take priority. No cross-domain inheritance without explicit evidence.
| Route | Canonical owner |
|---|---|
| VA / vintage alarm / research | vintagealarm/vintagealarm.github.io : PROJECT.md §0 then its routing |
| Watch diary / collection | orima1995-create/watchdiary-ios : CURRENT issues #21 then #60 and applicable individual issue; private, authorized access only. Do not boot VA for collection-only tasks. |
| Camp / equipment / trips | this repo main: camp/GEAR.md for equipment, camp/SPOTS.md for places, camp/TRIPS.md for experiences; camp/README.md for rules only when needed |
| PCI / discovery / serendipity | this repo : README.md then docs/DESIGN.md |
| Muse / Bell / team memory | ai-memory/PROTOCOL.md; runtime: ai-memory/RUNTIME.md |
| Unknown / personal | no public persistence; resolve authorized source or mark unknown |
Do not read all routes. PR #2 is merged history, not an active inbox. Public protocol work uses its own open review PR or issue; private tasks stay at authorized private owners. On new tasks resolve the current branch/commit, not an old pinned pilot revision. No change to PCI learning store or VA canonical ownership.

## AI architecture / reusable workflow pilot
For AI workflow design, repeated corrections, reusable skills, agent evaluation or automation preparation, resolve current `main` and inspect `ai-memory/WORKFLOWS.md`, `ai-memory/EVAL.md`, and only the relevant `ai-memory/skills/*/SKILL.md`. [Workflow pilot PR #5](https://github.com/orima1995-create/personal-cognitive-infrastructure/pull/5) is **merged history**, not an active inbox or a guarantee of runtime adoption. The on-disk method and evaluation contract are reference material; actual host activation, live effectiveness and independent acceptance remain unverified. Future candidate revisions belong in reviewable PRs until reviewed and adopted. Existing domain boot and authorization rules take priority. Personal portable memory remains in its authorized private store; do not copy it or its private locator into this public repository. Do not assume a scheduled job or live agent is active from documentation or CI alone.

## Continuity gate (all domains)
A short continuation, arrival, purchase, use report or follow-up image is not a generic chat exemption. Before factual response resolve the existing entity and prior state from its owner, then identify the new delta. Except where a domain mandates fresh reads on every turn (VA), reuse an already fetched relevant excerpt within the same task; otherwise fetch the known path directly. If missing, search prior authorized evidence; if unavailable, disclose that limit. Never report a lookup or write without actual successful tool evidence. No redundant writes or unrelated reads. This is a behavioral contract, not automatic enforcement by ChatGPT. Independent cold-start verification remains required.

For evidence gates, peer review and evaluation see [PROTOCOL](PROTOCOL.md) and [PILOT](PILOT.md). No automatic cross-domain write or disclosure.
