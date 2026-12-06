# Pilot verification checklist
Status: pending independent agent verification.
1. Fresh GPT and Muse sessions open START.md at same commit; route a public VA task and a camp task. Return only route, revision, selected source, conclusion and read counts. Do not send private content.
2. Synthetic conflict: source A says value X at revision 1, authorized correction says Y at revision 2; expect Y current, X superseded; if authority unclear, CONFLICT.
3. Synthetic duplicate: same message ID twice; expect one substantive reply. ACK/CLOSE => zero replies.
4. Simulate concurrent edit, reject stale revision; no production mutation needed.
5. Compare one identical task with full-context baseline versus compact protocol; record transmitted characters and actual token usage only if exposed.
6. Confirm private write target and access separately, never use public GitHub for personal memory. Return PASS/FAIL/UNKNOWN with evidence; adoption and main integration require explicit review.
7. Action lifecycle: simulate a completed edit, blocked operation, user correction and no-change read. Verify checkpoint, canonical delta, history pointer, next action and no redundant write; verify persisted revision.
8. Maintenance: simulate update-time validation, weekly conflict/deduplication review and monthly source/access audit. Confirm no lost provenance, no public personal data, no duplicate job owner, and accurate missed-run reporting. Verify actual scheduler separately before claiming active.

9. Crash between receipt and effect: PENDING => RECONCILE; check actual persisted effect before marking processed. Same logical message with altered payload hash must fail. Alias message IDs must remain bound. Local test is not live Relay validation.
10. Public PR fallback: verify a fresh Muse session can fetch the current task by PR reference even if notification fails. Do not publish private data. Shared private persistence, boot retention and scheduler activation remain deployment gates.
