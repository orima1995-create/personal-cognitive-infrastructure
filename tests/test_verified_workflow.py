import unittest
from dataclasses import replace
from pci.verified_workflow import Read, Write, verify
from pci.evidence_gate import ROUTES

A,B,C = "a"*40,"b"*40,"c"*40
R,P = ROUTES["camp.gear"][0]
PLAN = [(R,P,A)]
PRE = Read(R,P,A,"t",True)
POST = Read(R,P,B,"t",True,"post")
W = Write(R,P,A,B,"t",True)

class TestVerifiedWorkflow(unittest.TestCase):
    def run_gate(self, **kwargs):
        args=dict(route="camp.gear",turn="t",plan=PLAN,reads=[PRE],
                  outcome="READ",resolved=True)
        args.update(kwargs)
        return verify(**args)
    def write(self, **kwargs):
        args=dict(reads=[PRE,POST], outcome="WRITE_VERIFIED",delta=True,
                  writes=[W],targets=[(R,P)],authorized=True,
                  public_content_checked=True)
        args.update(kwargs)
        return self.run_gate(**args)
    def block(self,result):
        self.assertTrue(result.startswith("BLOCK:"),result)
    def test_read(self): self.assertEqual(self.run_gate(),"PASS")
    def test_stale_sha(self): self.block(self.run_gate(reads=[replace(PRE,revision=C)]))
    def test_failed_read(self): self.block(self.run_gate(reads=[replace(PRE,ok=False)]))
    def test_other_turn(self): self.block(self.run_gate(reads=[replace(PRE,turn="old")]))
    def test_unrelated_read(self): self.block(self.run_gate(reads=[PRE,replace(PRE,path="other")]))
    def test_missing_owner(self): self.block(self.run_gate(plan=[],reads=[]))
    def test_unresolved_entity(self): self.block(self.run_gate(resolved=False))
    def test_duplicate_reads(self): self.block(self.run_gate(reads=[PRE,PRE]))
    def test_no_change_delta(self): self.block(self.run_gate(outcome="NO_CHANGE",delta=True))
    def test_no_change(self): self.assertEqual(self.run_gate(outcome="NO_CHANGE"),"PASS")
    def test_write(self): self.assertEqual(self.write(),"PASS")
    def test_no_readback(self): self.block(self.write(reads=[PRE]))
    def test_wrong_readback(self): self.block(self.write(reads=[PRE,replace(POST,revision=C)]))
    def test_wrong_parent(self): self.block(self.write(writes=[replace(W,parent=C)]))
    def test_no_auth(self): self.block(self.write(authorized=False))
    def test_privacy(self): self.block(self.write(public_content_checked=False))
    def test_private_scope(self): self.assertEqual(self.write(public_content_checked=False,private_targets=[(R,P)]),"PASS")
    def test_unexpected_write(self): self.block(self.run_gate(writes=[W]))
    def test_independence(self): self.block(self.run_gate(independent_required=True))
    def test_review_verified(self): self.assertEqual(self.run_gate(independent_required=True,independent_verified=True),"PASS")
    def test_readback_order(self): self.block(self.write(reads=[POST,PRE]))
    def test_fake_commit(self): self.block(self.write(writes=[replace(W,revision="bad")]))
    def test_outside_scope(self): self.block(self.write(writes=[replace(W,path="other")]))
    def test_non_boolean_confirmation_flags_block(self):
        for flag in ("resolved", "delta", "authorized", "public_content_checked",
                     "independent_required", "independent_verified"):
            with self.subTest(flag=flag):
                flags = {"independent_required": True, "independent_verified": True}
                flags[flag] = "false"
                self.block(self.write(**flags))

    def test_non_boolean_receipts_block(self):
        for value in ("false", 1):
            with self.subTest(value=value, receipt="read"):
                self.block(self.run_gate(reads=[replace(PRE, ok=value)]))
            with self.subTest(value=value, receipt="write"):
                self.block(self.write(writes=[replace(W, ok=value)]))

    def test_va_mandatory_order(self):
        plan=[(r,p,A) for r,p in ROUTES["va"]]
        reads=[Read(r,p,s,"t",True) for r,p,s in plan]
        self.assertEqual(self.run_gate(route="va",plan=plan,reads=reads),"PASS")
        self.block(self.run_gate(route="va",plan=plan,reads=reads[::-1]))
