"""
Inter-agent negotiation protocol, implementing the decision logic described
in Section IV-A and shown in Fig. 2 of the paper.

Flow: conflict check -> confidence-margin comparison -> resolve automatically
if the margin clears a policy-defined threshold -> otherwise resolve via a
policy rule if one exists for that conflict category -> otherwise escalate
to a human reviewer.
"""

import random
from dataclasses import dataclass

CONFIDENCE_THRESHOLD = 0.35  # margin required for automatic resolution
# Small chance that an automatically-resolved conflict was actually resolved
# incorrectly, even though its margin cleared the threshold. Models the
# fact that a confidence score is an estimate, not a guarantee. Escalated
# (human-reviewed) cases are assumed correct, consistent with the
# architecture treating human sign-off as the ground-truth path.
AUTO_RESOLUTION_ERROR_RATE = 0.03
POLICY_RULE_ERROR_RATE = 0.05


@dataclass
class NegotiationOutcome:
    escalated: bool
    resolved_by: str  # "no_conflict" | "confidence_margin" | "policy_rule" | "human"
    correct: bool


class NegotiationProtocol:
    def __init__(self, confidence_threshold: float = CONFIDENCE_THRESHOLD, seed: int = None):
        self.confidence_threshold = confidence_threshold
        self.rng = random.Random(seed)

    def resolve(self, case) -> NegotiationOutcome:
        if not case.has_conflict:
            return NegotiationOutcome(escalated=False, resolved_by="no_conflict", correct=True)

        if case.confidence_margin >= self.confidence_threshold:
            correct = self.rng.random() >= AUTO_RESOLUTION_ERROR_RATE
            return NegotiationOutcome(escalated=False, resolved_by="confidence_margin", correct=correct)

        if case.policy_rule_exists:
            correct = self.rng.random() >= POLICY_RULE_ERROR_RATE
            return NegotiationOutcome(escalated=False, resolved_by="policy_rule", correct=correct)

        return NegotiationOutcome(escalated=True, resolved_by="human", correct=True)
