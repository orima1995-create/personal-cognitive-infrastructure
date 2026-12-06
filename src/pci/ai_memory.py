"""Local-only task/receipt ledger. No network, no Git writes, no personal facts."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}\Z")
REV = re.compile(r"[0-9a-f]{40}\Z")
DOMAINS = {"va", "watch", "camp", "pci", "muse", "team"}
ACTORS = {"gpt", "muse"}
STATES = {"OPEN", "IN_PROGRESS", "BLOCKED", "DONE"}
KINDS = {"ASK", "REVIEW", "RESULT", "BLOCK", "ACK", "CLOSE"}
DELIVERIES = {"QUEUED", "DELIVERED", "FAILED", "UNKNOWN"}
CADENCE = {"weekly": 7, "monthly": 30}


class LedgerError(ValueError):
    pass


def now():
    return datetime.now(JST).isoformat(timespec="seconds")


def check_id(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise LedgerError("invalid identifier; no free text allowed")
    return value


def check_rev(value):
    if not isinstance(value, str) or not REV.fullmatch(value):
        raise LedgerError("full 40-character commit SHA required")
    return value


def require(value, allowed):
    if value not in allowed:
        raise LedgerError("invalid enumerated value")
    return value


def initial():
    return {"schema": 1, "version": 0, "created": now(), "tasks": {},
            "receipts": {}, "deliveries": {}, "maintenance": {}}


def fingerprint(state):
    return hashlib.sha256(json.dumps(state, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def outside_git(path):
    path = Path(path).expanduser().resolve()
    if any((p / ".git").exists() for p in [path.parent, *path.parent.parents]):
        raise LedgerError("runtime state must be outside any Git worktree")
    return path


def load(path):
    path = outside_git(path)
    if not path.exists():
        raise LedgerError("ledger missing; initialize first")
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("schema") != 1 or set(state) != set(initial()):
        raise LedgerError("unsupported ledger schema")
    return state


def atomic_write(path, state):
    fd, temp = tempfile.mkstemp(prefix=".ledger-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(state, out, indent=2, sort_keys=True)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def transact(path, expected, operation, *, init=False):
    path = outside_git(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock = path.with_name(path.name + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise LedgerError("locked; do not remove lock until owner/process checked") from exc
    try:
        os.close(fd)
        if init:
            if path.exists():
                raise LedgerError("already initialized")
            state = initial()
        else:
            state = load(path)
            if expected != fingerprint(state):
                raise LedgerError("stale revision; reread and reconcile")
        before = fingerprint(state)
        result = operation(state)
        if init or fingerprint(state) != before:
            state["version"] += 1
            atomic_write(path, state)
            if load(path) != state:
                raise LedgerError("readback mismatch")
        return {"revision": fingerprint(state), "result": result}
    finally:
        lock.unlink()


def task(state, key, domain, owner, rev):
    check_id(key); require(domain, DOMAINS); require(owner, ACTORS); check_rev(rev)
    if key in state["tasks"]:
        raise LedgerError("task exists")
    state["tasks"][key] = {"domain": domain, "owner": owner, "source_rev": rev,
                           "state": "OPEN", "events": [{"action": "CREATE", "at": now()}]}
    return "OPEN"


def transition(state, key, actor, target, rev, action_id):
    check_id(key); check_id(action_id); check_rev(rev); require(target, STATES)
    t = state["tasks"].get(key)
    if not t or t["owner"] != actor:
        raise LedgerError("task missing or wrong writer")
    if any(e.get("id") == action_id for e in t["events"]):
        raise LedgerError("action already recorded; inspect existing receipt")
    allowed = {"OPEN": {"IN_PROGRESS", "BLOCKED"}, "IN_PROGRESS": {"BLOCKED", "DONE"},
               "BLOCKED": {"IN_PROGRESS"}, "DONE": set()}
    if target not in allowed[t["state"]]:
        raise LedgerError("invalid transition")
    t["state"] = target
    t["source_rev"] = rev
    t["events"].append({"id": action_id, "actor": actor, "action": target, "at": now(), "source_rev": rev})
    return target


def receive(state, message_id, key, sender, kind, round_no, rev, digest):
    check_id(message_id); check_id(key); require(sender, ACTORS); require(kind, KINDS); check_rev(rev)
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise LedgerError("SHA256 of exact received payload required")
    if not isinstance(round_no, int) or isinstance(round_no, bool) or not 1 <= round_no <= 3:
        raise LedgerError("round limit exceeded")
    if key not in state["tasks"]:
        raise LedgerError("unknown task; resolve authorized source first")
    slot = f"{key}:{sender}:{round_no}:{kind}"
    value = {"slot": slot, "rev": rev, "digest": digest}
    old = state["receipts"].get(message_id)
    if old is not None:
        if any(old[k] != v for k, v in value.items()):
            raise LedgerError("message ID conflict")
        return "RECONCILE" if old["state"] == "PENDING" else "DUPLICATE"
    for mid, previous in list(state["receipts"].items()):
        if previous["slot"] == slot:
            if any(previous[k] != v for k, v in value.items()):
                raise LedgerError("logical message conflict; resolve explicitly")
            state["receipts"][message_id] = {**previous, "alias_of": mid}
            return "RECONCILE" if previous["state"] == "PENDING" else "DUPLICATE"
    terminal = kind in {"ACK", "CLOSE"}
    state["receipts"][message_id] = {**value, "state": "DONE" if terminal else "PENDING", "at": now()}
    return "NO_REPLY" if terminal else "NEW"


def processed(state, message_id, actor, evidence_rev):
    check_id(message_id); require(actor, ACTORS); check_rev(evidence_rev)
    receipt = state["receipts"].get(message_id)
    if not receipt:
        raise LedgerError("receipt missing")
    task_id = receipt["slot"].split(":")[0]
    if state["tasks"][task_id]["owner"] != actor:
        raise LedgerError("wrong task writer")
    if receipt["state"] == "DONE":
        return "NO_CHANGE"
    for item in state["receipts"].values():
        if item["slot"] == receipt["slot"]:
            item.update(state="DONE", processed_at=now(), evidence_rev=evidence_rev)
    return "DONE"


def delivery(state, message_id, key, status):
    check_id(message_id); check_id(key); require(status, DELIVERIES)
    if key not in state["tasks"]:
        raise LedgerError("unknown task")
    old = state["deliveries"].get(message_id)
    if old and old["task"] != key:
        raise LedgerError("delivery task conflict")
    if old and old["status"] == status:
        return status
    if old and old["status"] in {"DELIVERED", "FAILED"}:
        raise LedgerError("terminal receipt; use a new message ID for retry")
    state["deliveries"][message_id] = {"task": key, "status": status, "at": now()}
    return status


def maintenance(state, cycle, actor, rev):
    require(cycle, CADENCE); require(actor, ACTORS); check_rev(rev)
    if actor != "gpt":
        raise LedgerError("pilot maintenance owner is gpt")
    state["maintenance"][cycle] = {"actor": actor, "reviewed_rev": rev, "at": now()}
    return cycle


def audit(state):
    t = datetime.now(JST)
    return {"revision": fingerprint(state),
            "active": [k for k, v in state["tasks"].items() if v["state"] != "DONE"],
            "pending_receipts": [k for k, v in state["receipts"].items() if v["state"] == "PENDING" and "alias_of" not in v],
            "failed_or_unknown_delivery": [k for k, v in state["deliveries"].items()
                                            if v["status"] in {"FAILED", "UNKNOWN", "QUEUED"}],
            "due": [k for k, days in CADENCE.items()
                    if k not in state["maintenance"] or
                    t - datetime.fromisoformat(state["maintenance"][k]["at"]) >= timedelta(days=days)]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", required=True, type=Path)
    parser.add_argument("--expect", help="revision returned by show/audit")
    cmds = parser.add_subparsers(dest="cmd", required=True)
    for name in ("init", "show", "audit"):
        cmds.add_parser(name)
    for name, fields in {
        "task": ["key", "domain", "owner", "rev"],
        "transition": ["key", "actor", "target", "rev", "action_id"],
        "receive": ["message_id", "key", "sender", "kind", "round_no", "rev", "digest"],
        "processed": ["message_id", "actor", "evidence_rev"],
        "delivery": ["message_id", "key", "status"],
        "maintenance": ["cycle", "actor", "rev"],
    }.items():
        cmd = cmds.add_parser(name)
        for field in fields:
            cmd.add_argument(field, type=int if field == "round_no" else str)
    args = parser.parse_args(argv)
    try:
        if args.cmd == "init":
            out = transact(args.store, None, lambda s: "INITIALIZED", init=True)
        elif args.cmd in {"show", "audit"}:
            state = load(args.store)
            out = audit(state) if args.cmd == "audit" else {"revision": fingerprint(state), "state": state}
        else:
            if not args.expect:
                raise LedgerError("--expect required for mutation")
            fn = globals()[args.cmd]
            fields = {k: v for k, v in vars(args).items() if k not in {"store", "expect", "cmd"}}
            out = transact(args.store, args.expect, lambda s: fn(s, **fields))
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    except (LedgerError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
