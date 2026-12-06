import unittest
from pci.evidence_gate import Read, Write, decide, ROUTES, PCI, VA, WATCH

REV = "a" * 40
TURN = "turn-1"
def reads(route, turn=TURN):
    return [Read(repo, path, REV, turn, True, True) for repo, path in ROUTES[route]]

class EvidenceGateTests(unittest.TestCase):
    def test_known_gear(self):
        self.assertEqual(decide("camp.gear", TURN, reads("camp.gear"), resolved=True), "PASS")
    def test_missing_read(self):
        self.assertTrue(decide("camp.gear", TURN, [], resolved=True).startswith("BLOCK"))
    def test_wrong_domain(self):
        self.assertTrue(decide("camp.gear", TURN, reads("va"), resolved=True).startswith("BLOCK"))
    def test_stale_va(self):
        self.assertTrue(decide("va", TURN, reads("va", "previous"), resolved=True).startswith("BLOCK"))
    def test_va_order(self):
        self.assertTrue(decide("va", TURN, list(reversed(reads("va"))), resolved=True).startswith("BLOCK"))
        self.assertEqual(decide("va", TURN, reads("va"), resolved=True), "PASS")
    def test_watch_independent(self):
        self.assertEqual(decide("watch", TURN, reads("watch"), resolved=True), "PASS")
    def test_failed_and_irrelevant(self):
        for ok, relevant in [(False, True), (True, False)]:
            r = Read(PCI, "camp/GEAR.md", REV, TURN, ok, relevant)
            self.assertTrue(decide("camp.gear", TURN, [r], resolved=True).startswith("BLOCK"))
    def test_unknown_entity(self):
        self.assertTrue(decide("camp.gear", TURN, reads("camp.gear")).startswith("BLOCK"))
    def test_write(self):
        target = (PCI, "camp/GEAR.md")
        w = Write(*target, REV, TURN, True)
        args = dict(resolved=True, delta=True, authorized=True, target=target, outcome="WRITE_VERIFIED")
        self.assertEqual(decide("camp.gear", TURN, reads("camp.gear"), writes=[w], **args), "PASS")
        self.assertTrue(decide("camp.gear", TURN, reads("camp.gear"), **args).startswith("BLOCK"))
        self.assertTrue(decide("camp.gear", TURN, reads("camp.gear"), writes=[w], private=True, **args).startswith("BLOCK"))
        self.assertTrue(decide("camp.gear", TURN, reads("camp.gear"), writes=[w,w], **args).startswith("BLOCK"))
    def test_no_delta(self):
        self.assertEqual(decide("camp.gear", TURN, reads("camp.gear"), outcome="NO_CHANGE", resolved=True), "PASS")
        self.assertTrue(decide("camp.gear", TURN, reads("camp.gear"), outcome="NO_CHANGE", resolved=True, delta=True).startswith("BLOCK"))
    def test_extra_domain_source(self):
        self.assertTrue(decide("va", TURN, reads("va"), resolved=True, extra_required=((VA,"SITE_RULES.md"),)).startswith("BLOCK"))
    def test_no_cross_owner_write(self):
        target = (VA,"PROJECT.md")
        w = Write(*target,REV,TURN,True)
        self.assertTrue(decide("camp.gear", TURN, reads("camp.gear"), resolved=True, delta=True, authorized=True, target=target, writes=[w], outcome="WRITE_VERIFIED").startswith("BLOCK"))

if __name__ == "__main__":
    unittest.main()
