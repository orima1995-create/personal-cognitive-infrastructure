"""Optional arithmetic guard for a bounded exploration probe.

Inputs must be supplied by a trusted adapter: distinct actually searched routes,
deduplicated probe hit identities and a frozen pre-probe known subset.
This helper cannot authenticate searches, origins, independence or semantic truth.
It never proves completeness or nonexistence.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Probe:
    searched_routes: tuple[str, ...]
    hits: tuple[str, ...]
    previously_known: tuple[str, ...]
    unresolved_questions: int | None = None
    unverified_entities: int | None = None
    blocked_material_sources: int | None = None
    independent_routes_verified: bool = False
    preprobe_snapshot_verified: bool = False

def assess_probe(probe: Probe) -> tuple[str, ...]:
    """Empty reasons = bounded stop candidate only; otherwise HOLD."""
    reasons = []
    for values in (probe.searched_routes, probe.hits, probe.previously_known):
        if not isinstance(values, tuple) or any(
            not isinstance(v, str) or not v.strip() or v != v.strip() for v in values
        ) or len(set(values)) != len(values):
            return ("invalid_or_duplicate_input",)
    counts = (probe.unresolved_questions, probe.unverified_entities,
              probe.blocked_material_sources)
    if any(n is None for n in counts):
        return ("unconfirmed_material_counts",)
    if any(type(n) is not int or n < 0 for n in counts):
        return ("invalid_count",)
    if not set(probe.previously_known).issubset(probe.hits):
        return ("known_not_subset",)
    if len(probe.searched_routes) < 2 or probe.independent_routes_verified is not True:
        reasons.append("independent_routes_unverified")
    if probe.preprobe_snapshot_verified is not True:
        reasons.append("preprobe_snapshot_unverified")
    if len(probe.hits) < 8:
        reasons.append("insufficient_sample")
    elif 4 * len(probe.previously_known) < 3 * len(probe.hits):
        reasons.append("known_rate_below_threshold")
    if probe.unresolved_questions:
        reasons.append("unsatisfied_questions")
    if probe.unverified_entities:
        reasons.append("unverified_entities")
    if probe.blocked_material_sources:
        reasons.append("blocked_material_sources")
    return tuple(reasons)
