"""
Simulation harness. Runs a batch of synthetic cases through both the
agentic architecture (negotiation + replanning) and the traditional
BPM/RPA baseline, and computes comparison metrics.
"""

from dataclasses import dataclass, asdict

from src.case_generator import CaseGenerator
from src.negotiation import NegotiationProtocol
from src.replanning import ReplanningMechanism
from src.baseline_bpm import BaselineBPM


@dataclass
class BatchResult:
    n_cases: int
    policy_rule_coverage: float

    # Agentic architecture
    agentic_escalation_rate: float
    agentic_failure_rate: float
    agentic_avg_replanning_attempts: float
    negotiation_auto_resolution_rate: float  # of conflicted cases only

    # Baseline
    baseline_escalation_rate: float
    baseline_failure_rate: float

    def as_dict(self):
        return asdict(self)


def run_batch(
    n_cases: int,
    policy_rule_coverage: float,
    conflict_probability: float = 0.30,
    replanning_probability: float = 0.25,
    seed: int = 0,
) -> BatchResult:
    generator = CaseGenerator(
        conflict_probability=conflict_probability,
        replanning_probability=replanning_probability,
        policy_rule_coverage=policy_rule_coverage,
        seed=seed,
    )
    cases = generator.generate(n_cases)

    negotiation = NegotiationProtocol(seed=seed + 1)
    replanning = ReplanningMechanism(seed=seed + 2)
    baseline = BaselineBPM()

    agentic_escalations = 0
    agentic_failures = 0
    total_replanning_attempts = 0
    n_replanning_cases = 0

    conflict_cases = 0
    conflict_auto_resolved = 0

    baseline_escalations = 0
    baseline_failures = 0

    for case in cases:
        # --- Agentic architecture ---
        escalated_this_case = False

        if case.has_conflict:
            conflict_cases += 1
            neg_outcome = negotiation.resolve(case)
            if neg_outcome.escalated:
                escalated_this_case = True
            else:
                conflict_auto_resolved += 1
                if not neg_outcome.correct:
                    agentic_failures += 1

        if case.needs_replanning:
            n_replanning_cases += 1
            replan_outcome = replanning.resolve(case)
            total_replanning_attempts += replan_outcome.attempts_used
            if replan_outcome.escalated:
                escalated_this_case = True

        if escalated_this_case:
            agentic_escalations += 1

        # --- Baseline BPM/RPA ---
        baseline_outcome = baseline.resolve(case)
        if baseline_outcome.escalated:
            baseline_escalations += 1

    return BatchResult(
        n_cases=n_cases,
        policy_rule_coverage=policy_rule_coverage,
        agentic_escalation_rate=agentic_escalations / n_cases,
        agentic_failure_rate=agentic_failures / n_cases,
        agentic_avg_replanning_attempts=(
            total_replanning_attempts / n_replanning_cases if n_replanning_cases else 0.0
        ),
        negotiation_auto_resolution_rate=(
            conflict_auto_resolved / conflict_cases if conflict_cases else 0.0
        ),
        baseline_escalation_rate=baseline_escalations / n_cases,
        baseline_failure_rate=baseline_failures / n_cases,
    )


def run_multi_seed(
    n_cases: int,
    policy_rule_coverage: float,
    n_seeds: int = 20,
    conflict_probability: float = 0.30,
    replanning_probability: float = 0.25,
) -> dict:
    """Run the same configuration across multiple seeds and average results."""
    results = [
        run_batch(
            n_cases=n_cases,
            policy_rule_coverage=policy_rule_coverage,
            conflict_probability=conflict_probability,
            replanning_probability=replanning_probability,
            seed=seed * 100,
        )
        for seed in range(n_seeds)
    ]

    keys = [
        "agentic_escalation_rate",
        "agentic_failure_rate",
        "agentic_avg_replanning_attempts",
        "negotiation_auto_resolution_rate",
        "baseline_escalation_rate",
        "baseline_failure_rate",
    ]
    averaged = {k: sum(getattr(r, k) for r in results) / len(results) for k in keys}
    averaged["n_cases"] = n_cases
    averaged["policy_rule_coverage"] = policy_rule_coverage
    averaged["n_seeds"] = n_seeds
    return averaged
