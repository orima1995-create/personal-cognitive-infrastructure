# Reuse working integration before replacing transport
Generic engineering guidance only. No private records, identifiers, or locators.
- If one supported harness has a proven individual-message path in the real UI, reuse its existing interface, state mapping, and presentation before introducing a new transport.
- Separate the working UI component from adapter authorization and actual recipient reachability. A successful external conversation does not establish that the management UI can deliver a request.
- Evaluate delivery notification and end-to-end response separately; a fast event does not establish fast task completion. A single roundtrip cannot justify a performance claim.
- Verify a fresh case using the authorized working path, intended recipient, originating request, reply, and real on-screen display. Preserve the original interface's identity, integrity, and approval boundaries.
- A collaboration channel is a useful auxiliary route, not a prerequisite for an otherwise independent implementation.
