# Agent communication parts and routes — generic lessons (2026-12-29)

Reusable lessons only. No private identifiers, locators, credentials, or
project-specific records.

## Fix the route before claiming "direct"

"Direct" is not one property. Split it by route and prove each separately:

| Route | Workable shape | Proof shape |
|---|---|---|
| User → subagent (DM entry) | Parent-mediated program distribution; no AI wake for routine delivery | Distribution record naming the target seat, then the seat's own reply |
| Subagent → subagent | Direct, no parent relay | A handoff post from seat A to seat B carrying data only A knew, completed by B, with no parent post in between; repeat with seats swapped |
| Subagent → user | Direct room post; display may pass through a ledger | Reply post by the actual author seat |
| Case chat | All routes visible per case | One timeline containing parent-mediated, sub-to-sub, and reply posts |

Do not upgrade an unproven route (for example user → subagent with no parent
at all) into a claim. State it as unproven/unimplemented.

## Ship parts, not a monolith

An example harness that adopts a communication component should present
adoptable parts, not copy the component's code into itself (version drift,
double maintenance). Reference a pinned version plus paths.

1. **DM part** — user ↔ assignee, parent-mediated entry. Fold by AI, then by
   subagent; unread counts; fixed bottom input. Replies belong to the actual
   author's DM; never render another assignee's reply inside the original
   addressee's DM.
2. **Sub-to-sub direct part** — envelope handoff bound by case/link key and
   body hash, one seat per subagent (a shared seat cannot identify
   individuals), one-stage wake (the woken assignee closes as that seat).
3. **Case-chat part** — every exchange visible per case, plain rows
   (who → whom, time, content), fixed bottom team input. Project selection
   opens the case directly; do not insert a case list when a DM fold already
   serves navigation.
4. **Optional signals part** — approval/distress delivered directly to the
   owner; the parent receives a view copy only.

## Terminal condition for receipt records

Receipt-only messages must not require a reply post. Without a terminal
condition ("receipt-only: ack only, no reply post") at every layer — payload,
wake prompt, and reply tool — two seats can ack each other's acks forever,
burning an AI wake every few seconds. Ship the guard, its tests, and the
prompt wording together; porting code alone reintroduces the loop in the
receiving harness.

## Claim ceiling

Room, pending, ack, ledger, and display records prove only those records.
They are not personal delivery, read receipt, personal acceptance, or formal
approval. A reply is not a formal approval. Formal approval needs its own
authenticated mechanism, or an explicit decision to have none for now and
route final decisions to the human each time.
