"""
Dynamic replanning mechanism, implementing the logic described in
Section IV-B: an agent that hits an unanticipated state reports it back to
the planner, which revises the downstream plan. Replanning is bounded: a
case may trigger at most REPLANNING_BOUND revisions before it is routed to
Verification and Escalation regardless of outcome.
"""

import random
from dataclasses import dataclass

REPLANNING_BOUND = 3
# Small per-attempt chance that a replanning attempt fails to produce a
# workable revision (e.g., the new plan itself turns out to be unworkable),
# requiring another attempt or, if the bound is exhausted, escalation.
REPLAN_ATTEMPT_FAILURE_RATE = 0.05


@dataclass
class ReplanningOutcome:
    escalated: bool
    attempts_used: int
    correct: bool


class ReplanningMechanism:
    def __init__(self, bound: int = REPLANNING_BOUND, seed: int = None):
        self.bound = bound
        self.rng = random.Random(seed)

    def resolve(self, case) -> ReplanningOutcome:
        if not case.needs_replanning:
            return ReplanningOutcome(escalated=False, attempts_used=0, correct=True)

        attempts_used = 0
        events_remaining = case.replanning_events_needed

        while events_remaining > 0:
            if attempts_used >= self.bound:
                return ReplanningOutcome(escalated=True, attempts_used=attempts_used, correct=True)
            attempts_used += 1
            events_remaining -= 1
            if self.rng.random() < REPLAN_ATTEMPT_FAILURE_RATE:
                # This attempt did not resolve the mismatch; another attempt
                # is needed against the bound.
                events_remaining += 1
                if attempts_used >= self.bound:
                    return ReplanningOutcome(escalated=True, attempts_used=attempts_used, correct=True)

        return ReplanningOutcome(escalated=False, attempts_used=attempts_used, correct=True)
