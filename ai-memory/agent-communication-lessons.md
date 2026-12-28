# Agent communication lessons (2026-12-28)

Generic, reusable lessons only. No private records, identifiers, or locators.

- Borrow transport, wake-up, and UI from existing products; keep the envelope
  semantics you own: case id, link key, body hash binding, scope, and an
  explicit claim ceiling for each state.
- Eventually consistent storage causes read-back delay and sequence
  contention in a shared room. Verify strong consistency (for example a
  single-writer embedded database) before building on it.
- A room or ledger record is not person delivery, read receipt, or formal
  approval. Keep queued / delivered / ack / reply / approval as separate
  states with separate evidence.
- A request to another agent must name the recipient, the originating
  post or case id, and the conditions. "Waiting" without a concrete
  request is not coordination.
- A UI hidden inside an admin fold does not exist for the user. Put the
  entry point on the normal path and verify on the real screen, phone
  width included.
- Subagent-to-subagent messaging over a shared room works when each
  subagent has its own seat or signing key; a shared seat makes the
  sender unidentifiable in the record.
- Wake-up wiring (watch -> pending queue -> hook -> ack) should be proven
  in a finite trial before always-on operation, and the trial hook should disable
  itself after the run.
