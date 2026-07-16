"""
Traditional BPM/RPA baseline. Models the behavior described in Section II:
a fixed, hand-authored control flow that has no mechanism for resolving
inter-agent conflict (there is only one execution path, so a genuine
disagreement or a state outside the plan is escalated to a human case
worker immediately, with no negotiation or replanning attempted).
"""

from dataclasses import dataclass


@dataclass
class BaselineOutcome:
    escalated: bool
    correct: bool  # escalated cases are resolved correctly by a human


class BaselineBPM:
    """
    Any case with a conflict (has_conflict=True) or an unanticipated state
    (needs_replanning=True) is escalated immediately, since a traditional
    BPM/RPA flow has no built-in mechanism to resolve either condition on
    its own. Cases with neither condition proceed automatically, same as
    in the agentic architecture.
    """

    def resolve(self, case) -> BaselineOutcome:
        if case.has_conflict or case.needs_replanning:
            return BaselineOutcome(escalated=True, correct=True)
        return BaselineOutcome(escalated=False, correct=True)
