"""Host-side reference gate. Receipts must come from trusted connector adapters,
not model text. No network, persistence, authorization service or chat integration."""
from dataclasses import dataclass
import re

PCI = "orima1995-create/personal-cognitive-infrastructure"
VA = "vintagealarm/vintagealarm.github.io"
WATCH = "orima1995-create/watchdiary-ios"
SHA = re.compile(r"[0-9a-f]{40}\Z")
ROUTES = {
    "camp.gear": ((PCI, "camp/GEAR.md"),),
    "camp.spots": ((PCI, "camp/SPOTS.md"),),
    "camp.trips": ((PCI, "camp/TRIPS.md"),),
    "watch": ((WATCH, "issues/21"), (WATCH, "issues/60")),
    "va": ((VA, "PROJECT.md"), (VA, "AGENTS.md"), (VA, "PROJECT_STATE.md")),
    "team": ((PCI, "ai-memory/START.md"), (PCI, "ai-memory/PROTOCOL.md")),
}

@dataclass(frozen=True)
class Read:
    repo: str
    path: str
    revision: str
    turn: str
    success: bool
    relevant: bool

@dataclass(frozen=True)
class Write:
    repo: str
    path: str
    commit: str
    turn: str
    success: bool

def decide(route, turn, reads, *, outcome="READ", writes=(), target=None,
           authorized=False, resolved=False, delta=False, private=False,
           extra_required=()):
    """Return PASS or BLOCK; host supplies trusted metadata and semantic checks.
    Does not authenticate receipts or infer correct route/entity from language."""
    if route not in ROUTES or not turn or not resolved:
        return "BLOCK: unresolved route/entity"
    required = ROUTES[route] + tuple(extra_required)
    valid = [r for r in reads if r.success and r.relevant and r.turn == turn
             and SHA.fullmatch(r.revision)]
    pos = 0
    for r in valid:
        if pos < len(required) and (r.repo, r.path) == required[pos]:
            pos += 1
    if pos != len(required):
        return "BLOCK: required ordered fresh reads missing"
    if outcome not in {"READ", "NO_CHANGE", "WRITE_VERIFIED"}:
        return "BLOCK: unknown outcome"
    if outcome == "NO_CHANGE" and delta:
        return "BLOCK: delta unresolved"
    if outcome != "WRITE_VERIFIED":
        return "BLOCK: unexpected write" if writes else "PASS"
    if not authorized or not delta or target is None or private:
        return "BLOCK: write not authorized or private-data review needed"
    # Private watch writes are intentionally outside this public reference gate.
    if route not in {"camp.gear", "camp.spots", "camp.trips"} or target not in ROUTES[route]:
        return "BLOCK: write outside supported owner"
    if len(writes) != 1:
        return "BLOCK: expected exactly one write receipt"
    w = writes[0]
    if (w.repo, w.path) != target or w.turn != turn or not w.success or not SHA.fullmatch(w.commit):
        return "BLOCK: missing matching commit receipt"
    return "PASS"
