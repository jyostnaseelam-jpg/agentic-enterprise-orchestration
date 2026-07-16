"""
Synthetic business case generator.

Generates randomized cases with attributes controlling whether they trigger
an inter-agent conflict, whether they require replanning, and how severe
each of these is. This lets us evaluate the negotiation and replanning
mechanisms (Sections IV-A and IV-B of the paper) against a traditional
BPM/RPA baseline under controlled, reproducible conditions.
"""

import random
from dataclasses import dataclass, field


@dataclass
class Case:
    case_id: int

    # Conflict-related attributes
    has_conflict: bool = False
    # Confidence margin between the two agents' positions, in [0, 1].
    # Larger margin = easier to resolve automatically (one position is
    # clearly better supported than the other).
    confidence_margin: float = 0.0
    # Whether a policy rule exists for this conflict's category.
    policy_rule_exists: bool = False

    # Replanning-related attributes
    needs_replanning: bool = False
    # Number of unanticipated states the case will encounter before it
    # either resolves or exhausts the replanning bound.
    replanning_events_needed: int = 0

    # Ground truth: whether the "correct" resolution (as defined by the
    # simulation's oracle) was reached without human involvement.
    # Filled in by the systems under test, not by the generator.
    resolved_correctly: bool = field(default=None, repr=False)


class CaseGenerator:
    def __init__(
        self,
        conflict_probability: float = 0.30,
        replanning_probability: float = 0.25,
        policy_rule_coverage: float = 0.6,
        max_replanning_events: int = 4,
        seed: int = None,
    ):
        """
        conflict_probability: fraction of cases where two agents disagree.
        replanning_probability: fraction of cases hitting an unanticipated state.
        policy_rule_coverage: fraction of conflict categories that already
            have a policy rule defined (this grows across batches to model
            rules being added over time, per Section IV-A).
        max_replanning_events: ceiling on how many unanticipated states a
            single synthetic case can encounter.
        """
        self.conflict_probability = conflict_probability
        self.replanning_probability = replanning_probability
        self.policy_rule_coverage = policy_rule_coverage
        self.max_replanning_events = max_replanning_events
        self.rng = random.Random(seed)

    def generate(self, n: int) -> list:
        cases = []
        for i in range(n):
            has_conflict = self.rng.random() < self.conflict_probability
            confidence_margin = 0.0
            policy_rule_exists = False
            if has_conflict:
                # Confidence margin drawn from a distribution skewed toward
                # small margins (genuine disagreements are often close calls;
                # a smaller fraction are clear-cut).
                confidence_margin = self.rng.betavariate(1.5, 3.0)
                policy_rule_exists = self.rng.random() < self.policy_rule_coverage

            needs_replanning = self.rng.random() < self.replanning_probability
            replanning_events_needed = 0
            if needs_replanning:
                # Most cases needing replanning need only one or two revisions;
                # a long tail needs more.
                replanning_events_needed = 1 + self.rng.choices(
                    population=range(self.max_replanning_events),
                    weights=[0.5, 0.25, 0.15, 0.1][: self.max_replanning_events],
                    k=1,
                )[0]

            cases.append(
                Case(
                    case_id=i,
                    has_conflict=has_conflict,
                    confidence_margin=confidence_margin,
                    policy_rule_exists=policy_rule_exists,
                    needs_replanning=needs_replanning,
                    replanning_events_needed=replanning_events_needed,
                )
            )
        return cases
