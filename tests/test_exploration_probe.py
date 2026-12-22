import unittest
from dataclasses import replace
from pci.exploration_probe import Probe, assess_probe

P = Probe(("archive", "patents"), tuple(str(i) for i in range(8)),
          tuple(str(i) for i in range(6)),
          unresolved_questions=0, unverified_entities=0, blocked_material_sources=0,
          independent_routes_verified=True, preprobe_snapshot_verified=True)

class TestExplorationProbe(unittest.TestCase):
    def test_bounded_candidate(self):
        self.assertEqual(assess_probe(P), ())
    def test_unconfirmed_material_counts_hold(self):
        unknown = Probe(P.searched_routes, P.hits, P.previously_known,
                        independent_routes_verified=True, preprobe_snapshot_verified=True)
        self.assertIn("unconfirmed_material_counts", assess_probe(unknown))
        for field in ("unresolved_questions", "unverified_entities", "blocked_material_sources"):
            with self.subTest(field=field):
                self.assertIn("unconfirmed_material_counts",
                              assess_probe(replace(P, **{field: None})))

    def test_unresolved(self):
        self.assertIn("unsatisfied_questions", assess_probe(replace(P, unresolved_questions=1)))
    def test_entities(self):
        self.assertIn("unverified_entities", assess_probe(replace(P, unverified_entities=1)))
    def test_blocked(self):
        self.assertIn("blocked_material_sources", assess_probe(replace(P, blocked_material_sources=1)))
    def test_sparse(self):
        self.assertIn("insufficient_sample", assess_probe(replace(P, hits=P.hits[:6])))
    def test_single_route(self):
        self.assertIn("independent_routes_unverified", assess_probe(replace(P, searched_routes=("archive",))))
    def test_labels_not_independence(self):
        self.assertIn("independent_routes_unverified", assess_probe(replace(P, independent_routes_verified=False)))
    def test_snapshot(self):
        self.assertIn("preprobe_snapshot_unverified", assess_probe(replace(P, preprobe_snapshot_verified=False)))
    def test_low_overlap(self):
        self.assertIn("known_rate_below_threshold", assess_probe(replace(P, previously_known=P.previously_known[:5])))
    def test_duplicate(self):
        self.assertEqual(assess_probe(replace(P, hits=P.hits + ("0",))), ("invalid_or_duplicate_input",))
    def test_bad_subset(self):
        self.assertEqual(assess_probe(replace(P, previously_known=("unknown",))), ("known_not_subset",))
    def test_negative_count(self):
        self.assertEqual(assess_probe(replace(P, unresolved_questions=-1)), ("invalid_count",))
