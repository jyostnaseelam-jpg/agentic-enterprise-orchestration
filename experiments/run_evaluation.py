"""
Main evaluation entry point. Runs two experiments:

1. Headline comparison: agentic architecture vs. baseline BPM/RPA at a
   fixed, realistic policy-rule coverage level, across many synthetic
   cases and multiple random seeds.
2. Policy-rule-growth experiment: shows how the negotiation protocol's
   automatic-resolution rate increases as policy-rule coverage grows,
   supporting the "narrow by design, grows via rules" claim in
   Section IV-A of the paper.

Writes results/metrics_summary.csv and results/figures/*.png.

Usage:
    python -m experiments.run_evaluation
"""

import csv
import os

from src.simulation import run_multi_seed

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")
FIGURES_DIR = os.path.join(RESULTS_DIR, "figures")

N_CASES = 5000
N_SEEDS = 20


def experiment_headline_comparison():
    """Agentic vs. baseline at realistic policy-rule coverage (60%)."""
    return run_multi_seed(n_cases=N_CASES, policy_rule_coverage=0.6, n_seeds=N_SEEDS)


def experiment_policy_rule_growth():
    """Automatic-resolution rate as policy-rule coverage grows over time."""
    coverage_levels = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    return [
        run_multi_seed(n_cases=N_CASES, policy_rule_coverage=c, n_seeds=N_SEEDS)
        for c in coverage_levels
    ]


def write_summary_csv(headline: dict, growth_results: list, path: str):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["=== Headline comparison (policy_rule_coverage=0.6) ==="])
        writer.writerow(["metric", "value"])
        for k, v in headline.items():
            writer.writerow([k, v])
        writer.writerow([])
        writer.writerow(["=== Policy-rule growth experiment ==="])
        writer.writerow(
            [
                "policy_rule_coverage",
                "negotiation_auto_resolution_rate",
                "agentic_escalation_rate",
                "agentic_failure_rate",
            ]
        )
        for r in growth_results:
            writer.writerow(
                [
                    r["policy_rule_coverage"],
                    r["negotiation_auto_resolution_rate"],
                    r["agentic_escalation_rate"],
                    r["agentic_failure_rate"],
                ]
            )


def make_growth_figure(growth_results: list, path: str):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    coverage = [r["policy_rule_coverage"] for r in growth_results]
    auto_resolution = [r["negotiation_auto_resolution_rate"] for r in growth_results]

    plt.figure(figsize=(5, 3.5))
    plt.plot(coverage, auto_resolution, marker="o")
    plt.xlabel("Policy rule coverage")
    plt.ylabel("Negotiation auto-resolution rate")
    plt.title("Automatic resolution rate as policy rules are added")
    plt.ylim(0, 1)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(FIGURES_DIR, exist_ok=True)

    print(f"Running headline comparison ({N_CASES} cases x {N_SEEDS} seeds)...")
    headline = experiment_headline_comparison()

    print("Headline results:")
    for k, v in headline.items():
        print(f"  {k}: {v}")

    print(f"\nRunning policy-rule growth experiment...")
    growth_results = experiment_policy_rule_growth()
    for r in growth_results:
        print(
            f"  coverage={r['policy_rule_coverage']:.1f} -> "
            f"auto_resolution={r['negotiation_auto_resolution_rate']:.3f}, "
            f"escalation={r['agentic_escalation_rate']:.3f}"
        )

    csv_path = os.path.join(RESULTS_DIR, "metrics_summary.csv")
    write_summary_csv(headline, growth_results, csv_path)
    print(f"\nWrote {csv_path}")

    fig_path = os.path.join(FIGURES_DIR, "policy_rule_growth.png")
    try:
        make_growth_figure(growth_results, fig_path)
        print(f"Wrote {fig_path}")
    except ImportError:
        print("matplotlib not available; skipping figure generation.")


if __name__ == "__main__":
    main()
