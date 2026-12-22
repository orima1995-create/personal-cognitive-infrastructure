"""Optional host-side verification, not a live ChatGPT adapter.
Plans, revisions, authorization, and receipts must come from trusted host
adapters; model-supplied claims cannot satisfy this contract.
"""
from dataclasses import dataclass
import re
from .evidence_gate import ROUTES

SHA = re.compile(r"[0-9a-f]{40}\Z")
def valid_sha(value):
    return isinstance(value, str) and SHA.fullmatch(value) is not None

@dataclass(frozen=True)
class Read:
    repo: str
    path: str
    revision: str
    turn: str
    ok: bool
    phase: str = "pre"

@dataclass(frozen=True)
class Write:
    repo: str
    path: str
    parent: str
    revision: str
    turn: str
    ok: bool

def verify(route, turn, plan, reads, *, outcome, resolved, delta=False,
           writes=(), targets=(), authorized=False, private_targets=(),
           public_content_checked=False, independent_required=False,
           independent_verified=False):
    """Exact ordered pre-reads at host-resolved revisions, then matching readback.
    plan: ordered (repo,path,commit) from host, including mandatory route prefix.
    targets: explicit (repo,path) write scope; private_targets from host ACL.
    This gate cannot authenticate adapters, verify semantic truth, or authorize writes.
    """
    flags = (resolved, delta, authorized, public_content_checked,
             independent_required, independent_verified)
    if any(type(flag) is not bool for flag in flags):
        return "BLOCK: invalid confirmation flag"
    if route not in ROUTES or not turn or not resolved:
        return "BLOCK: route/entity"
    if tuple((r,p) for r,p,_ in plan[:len(ROUTES[route])]) != ROUTES[route]:
        return "BLOCK: missing mandatory route prefix"
    if any(not valid_sha(s) for _,_,s in plan):
        return "BLOCK: current revision unresolved"
    if len({(r,p) for r,p,_ in plan}) != len(plan):
        return "BLOCK: redundant plan"
    if any(r.ok is not True or r.turn != turn or r.phase not in ("pre","post") or
           not valid_sha(r.revision) for r in reads):
        return "BLOCK: failed/stale/invalid read receipt"
    pre = tuple((r.repo,r.path,r.revision) for r in reads if r.phase=="pre")
    if pre != tuple(plan):
        return "BLOCK: wrong revision/order/scope"
    phases = [r.phase for r in reads]
    if "post" in phases and "pre" in phases[phases.index("post"):]:
        return "BLOCK: readback order"
    if independent_required and not independent_verified:
        return "BLOCK: independent review pending"
    post = tuple((r.repo,r.path,r.revision) for r in reads if r.phase=="post")
    if outcome in ("READ","NO_CHANGE"):
        if writes or post or (outcome=="NO_CHANGE" and delta):
            return "BLOCK: unresolved delta or unexpected mutation"
        return "PASS"
    if outcome != "WRITE_VERIFIED":
        return "BLOCK: unknown outcome"
    if not authorized or not delta or not targets:
        return "BLOCK: authorization/delta"
    if len(set(targets)) != len(targets) or not set(private_targets).issubset(targets):
        return "BLOCK: invalid write scope"
    if set(targets)-set(private_targets) and not public_content_checked:
        return "BLOCK: public content review required"
    if len(writes)!=len(targets) or tuple((w.repo,w.path) for w in writes)!=tuple(targets):
        return "BLOCK: write receipt scope"
    pre_by_path = {(r,p):s for r,p,s in pre}
    for w in writes:
        if w.ok is not True or w.turn!=turn or not valid_sha(w.revision) or w.parent==w.revision:
            return "BLOCK: invalid write receipt"
        if pre_by_path.get((w.repo,w.path)) != w.parent:
            return "BLOCK: parent mismatch"
    if len({w.repo for w in writes})>1:
        return "BLOCK: cross-repository write requires separate reconciliation"
    if len({w.revision for w in writes})!=1:
        return "BLOCK: non-atomic multi-file write"
    if post != tuple((w.repo,w.path,w.revision) for w in writes):
        return "BLOCK: readback missing or wrong"
    return "PASS"
