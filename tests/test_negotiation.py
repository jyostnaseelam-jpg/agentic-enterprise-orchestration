import unittest

from src.case_generator import Case
from src.negotiation import NegotiationProtocol
from src.replanning import ReplanningMechanism
from src.baseline_bpm import BaselineBPM


class TestNegotiation(unittest.TestCase):
    def test_no_conflict_passes_through(self):
        case = Case(case_id=1, has_conflict=False)
        outcome = NegotiationProtocol(seed=1).resolve(case)
        self.assertFalse(outcome.escalated)
        self.assertEqual(outcome.resolved_by, "no_conflict")

    def test_high_margin_resolves_automatically(self):
        case = Case(case_id=2, has_conflict=True, confidence_margin=0.9, policy_rule_exists=False)
        outcome = NegotiationProtocol(seed=1).resolve(case)
        self.assertFalse(outcome.escalated)
        self.assertEqual(outcome.resolved_by, "confidence_margin")

    def test_low_margin_no_rule_escalates(self):
        case = Case(case_id=3, has_conflict=True, confidence_margin=0.05, policy_rule_exists=False)
        outcome = NegotiationProtocol(seed=1).resolve(case)
        self.assertTrue(outcome.escalated)

    def test_low_margin_with_rule_resolves_via_rule(self):
        case = Case(case_id=4, has_conflict=True, confidence_margin=0.05, policy_rule_exists=True)
        outcome = NegotiationProtocol(seed=1).resolve(case)
        self.assertFalse(outcome.escalated)
        self.assertEqual(outcome.resolved_by, "policy_rule")


class TestReplanning(unittest.TestCase):
    def test_no_replanning_needed(self):
        case = Case(case_id=1, needs_replanning=False)
        outcome = ReplanningMechanism(seed=1).resolve(case)
        self.assertFalse(outcome.escalated)
        self.assertEqual(outcome.attempts_used, 0)

    def test_within_bound_resolves(self):
        case = Case(case_id=2, needs_replanning=True, replanning_events_needed=2)
        outcome = ReplanningMechanism(bound=3, seed=1).resolve(case)
        self.assertFalse(outcome.escalated)

    def test_exceeds_bound_escalates(self):
        case = Case(case_id=3, needs_replanning=True, replanning_events_needed=10)
        outcome = ReplanningMechanism(bound=3, seed=1).resolve(case)
        self.assertTrue(outcome.escalated)


class TestBaseline(unittest.TestCase):
    def test_clean_case_no_escalation(self):
        case = Case(case_id=1, has_conflict=False, needs_replanning=False)
        outcome = BaselineBPM().resolve(case)
        self.assertFalse(outcome.escalated)

    def test_conflict_escalates_immediately(self):
        case = Case(case_id=2, has_conflict=True, confidence_margin=0.9)
        outcome = BaselineBPM().resolve(case)
        self.assertTrue(outcome.escalated)

    def test_replanning_need_escalates_immediately(self):
        case = Case(case_id=3, needs_replanning=True, replanning_events_needed=1)
        outcome = BaselineBPM().resolve(case)
        self.assertTrue(outcome.escalated)


if __name__ == "__main__":
    unittest.main()
