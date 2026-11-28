import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timedelta

from pci import ai_memory as m

REV = "a" * 40
REV2 = "b" * 40
DIGEST = "c" * 64
DIGEST2 = "d" * 64

class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "ledger.json"
        self.rev = m.transact(self.path, None, lambda s: None, init=True)["revision"]
        self.run_op(lambda s: m.task(s, "T1", "va", "gpt", REV))

    def run_op(self, op):
        result = m.transact(self.path, self.rev, op)
        self.rev = result["revision"]
        return result["result"]

    def test_stale_write_rejected(self):
        with self.assertRaises(m.LedgerError):
            m.transact(self.path, "stale", lambda s: s.clear())
        self.assertIn("T1", m.load(self.path)["tasks"])

    def test_lifecycle_and_wrong_writer(self):
        with self.assertRaises(m.LedgerError):
            self.run_op(lambda s: m.transition(s, "T1", "muse", "IN_PROGRESS", REV, "A1"))
        self.run_op(lambda s: m.transition(s, "T1", "gpt", "IN_PROGRESS", REV, "A1"))
        self.run_op(lambda s: m.transition(s, "T1", "gpt", "BLOCKED", REV, "A2"))
        self.run_op(lambda s: m.transition(s, "T1", "gpt", "IN_PROGRESS", REV2, "A3"))
        self.run_op(lambda s: m.transition(s, "T1", "gpt", "DONE", REV2, "A4"))
        self.assertEqual(m.audit(m.load(self.path))["active"], [])
        self.assertEqual(len(m.load(self.path)["tasks"]["T1"]["events"]), 5)

    def test_duplicate_and_no_write(self):
        self.assertEqual(self.run_op(lambda s: m.receive(s, "M1", "T1", "muse", "ASK", 1, REV, DIGEST)), "NEW")
        old = self.rev
        for mid in ("M1",):
            self.assertEqual(self.run_op(lambda s: m.receive(s, mid, "T1", "muse", "ASK", 1, REV, DIGEST)), "RECONCILE")
        self.assertEqual(old, self.rev)
        self.assertEqual(self.run_op(lambda s: m.receive(s, "M2", "T1", "muse", "ASK", 1, REV, DIGEST)), "RECONCILE")
        self.assertEqual(m.audit(m.load(self.path))["pending_receipts"], ["M1"])
        self.assertEqual(self.run_op(lambda s: m.processed(s, "M2", "gpt", REV2)), "DONE")
        old = self.rev
        for mid in ("M1", "M2"):
            self.assertEqual(self.run_op(lambda s: m.receive(s, mid, "T1", "muse", "ASK", 1, REV, DIGEST)), "DUPLICATE")
        self.assertEqual(old, self.rev)
        self.assertEqual(m.audit(m.load(self.path))["pending_receipts"], [])

    def test_conflict_and_round_limit(self):
        self.run_op(lambda s: m.receive(s, "M1", "T1", "muse", "ASK", 1, REV, DIGEST))
        for args in [("M1","T1","muse","RESULT",1,REV,DIGEST), ("M2","T1","muse","ASK",1,REV2,DIGEST), ("M3","T1","muse","ASK",4,REV,DIGEST), ("M4","T1","muse","ASK",1,REV,DIGEST2)]:
            with self.assertRaises(m.LedgerError):
                self.run_op(lambda s: m.receive(s, *args))

    def test_ack_close(self):
        for kind in ("ACK", "CLOSE"):
            self.assertEqual(self.run_op(lambda s: m.receive(s, kind, "T1", "muse", kind, 1, REV, DIGEST)), "NO_REPLY")

    def test_failed_delivery_preserves_task(self):
        self.run_op(lambda s: m.delivery(s, "M1", "T1", "QUEUED"))
        self.run_op(lambda s: m.delivery(s, "M1", "T1", "FAILED"))
        a = m.audit(m.load(self.path))
        self.assertEqual(a["active"], ["T1"])
        self.assertEqual(a["failed_or_unknown_delivery"], ["M1"])

    def test_maintenance_due(self):
        self.assertEqual(set(m.audit(m.load(self.path))["due"]), {"weekly", "monthly"})
        self.run_op(lambda s: m.maintenance(s, "weekly", "gpt", REV))
        self.assertEqual(m.audit(m.load(self.path))["due"], ["monthly"])
        with patch.object(m, "now", return_value=(datetime.now(m.JST)-timedelta(days=8)).isoformat()):
            self.run_op(lambda s: m.maintenance(s, "weekly", "gpt", REV))
        self.assertIn("weekly", m.audit(m.load(self.path))["due"])

    def test_repo_and_free_text_rejected(self):
        (Path(self.tmp.name) / ".git").mkdir()
        with self.assertRaises(m.LedgerError):
            m.load(self.path)
        with self.assertRaises(m.LedgerError):
            m.check_id("free text")

    def test_lock(self):
        lock = self.path.with_name(self.path.name + ".lock")
        lock.touch()
        with self.assertRaises(m.LedgerError):
            self.run_op(lambda s: None)
        self.assertTrue(lock.exists())

if __name__ == "__main__":
    unittest.main()
