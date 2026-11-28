# V2 runtime — staged implementation
Status: local reference implementation, not a connected service. No personal data, credentials, task contents or runtime state may be published in this repo. The Python ledger stores only opaque IDs, revision SHAs, enumerated outcomes and timestamps; even those may identify activity, so runtime state belongs in an authorized private location outside Git worktrees. It is not an authorization service; actor arguments are not authenticated. No private shared storage or Muse execution environment is assumed.

## Execute
Use Python 3.11+ from repository root, with PYTHONPATH=src (Windows PowerShell: $env:PYTHONPATH="src"). Select a private local path outside all Git worktrees.
- python -m pci.ai_memory --store /private/path/ledger.json init
- python -m pci.ai_memory --store /private/path/ledger.json show
- python -m pci.ai_memory --store /private/path/ledger.json --expect REV task T1 va gpt SOURCE_SHA
- python -m pci.ai_memory --store /private/path/ledger.json --expect REV transition T1 gpt IN_PROGRESS SOURCE_SHA A1
- python -m pci.ai_memory --store /private/path/ledger.json --expect REV receive M1 T1 muse ASK 1 SOURCE_SHA PAYLOAD_SHA256
- python -m pci.ai_memory --store /private/path/ledger.json --expect REV processed M1 gpt EVIDENCE_SHA
- python -m pci.ai_memory --store /private/path/ledger.json --expect REV delivery M2 T1 FAILED
- python -m pci.ai_memory --store /private/path/ledger.json audit
Replace REV after every mutation with returned revision; SOURCE_SHA must be full source commit. For maintenance, run actual review first, then record it using maintenance weekly gpt SOURCE_SHA (or monthly). The CLI records evidence of a reported review, not proof of its completion. Never run two owners for a cycle. A lock left by a crashed process requires owner verification before manual removal.

## Scope and gates
The ledger enforces local optimistic revision, exclusive writer lock, atomic replacement/readback, legal task transitions, terminal delivery status, receipt deduplication and round limit. It does not write domain facts, send Relay, control AI replies, verify content of reviews, perform GitHub writes, synchronize machines, or authorize access. Compute PAYLOAD_SHA256 over exact received UTF-8 payload, never store the raw payload here. NEW is pending; RECONCILE requires inspection of durable effects and must not trigger blind replay. Only after verifying the effect, record processed with its evidence revision. Completed replay returns DUPLICATE. A newly seen alias is stored once. ACK/CLOSE return NO_REPLY. No external delivery exactly-once guarantee. Record actual delivery status from Relay, not assumed status. No automatic retry on failed delivery. For public-only protocol changes, the existing PR can be the fallback location; for real private tasks an authorized shared store is a deployment prerequisite. No raw task payloads in a public issue.
Use a single AI by default; use two independent reviews for significant VA publication, disputed claims or explicitly requested joint work. Freeze both against the same source SHA before revealing results. Reviewers cannot change original text without approval. If a second agent cannot respond, mark independent review pending, not pass.
Update-time validation replaces daily AI sweep. Weekly and monthly due checks are local and read-only; production scheduling and evidence retention require deployment validation. Keep HOT/WARM/COLD as retrieval priorities, never duplicate canonical values. Measure full task cost (source retrieval, prompts, outputs, calls/retries, human interventions and accuracy); no token claim without actual measurements.
