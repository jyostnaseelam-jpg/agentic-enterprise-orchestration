# Agentic Enterprise Orchestration: Negotiation and Replanning Simulation

This repository contains the simulation code and evaluation results supporting
the paper *"Agentic Enterprise Integration: A Reference Architecture for
LLM-Orchestrated Task Decomposition, Multi-Agent Handoff, and Autonomous
Exception Remediation in Enterprise Workflow Platforms."*

## What this is

A synthetic, parameterized simulation of the **coordination decision logic**
described in the paper: the inter-agent negotiation protocol (Section IV-A)
and the dynamic replanning mechanism (Section IV-B), compared against a
traditional BPM/RPA baseline that escalates any conflict or unanticipated
state to a human immediately.

**This is not a live LLM deployment.** The simulation models the *decision
logic* of the protocols (when a conflict auto-resolves vs. escalates, when a
replanning attempt succeeds vs. needs another attempt) using randomized
synthetic cases, not actual LLM agent reasoning. This is a deliberate,
disclosed scope limitation: it lets us evaluate the protocol's structural
behavior (escalation rates, failure rates, how automation grows as policy
rules are added) under controlled, reproducible conditions before a full
LLM-based implementation is built.

## Repository structure

```
├── src/
│   ├── case_generator.py   # synthetic case generation
│   ├── negotiation.py      # negotiation protocol (Section IV-A)
│   ├── replanning.py       # replanning mechanism (Section IV-B)
│   ├── baseline_bpm.py     # traditional BPM/RPA comparison system
│   └── simulation.py       # runs both systems across N cases/seeds
├── experiments/
│   └── run_evaluation.py   # main entry point; produces results/ outputs
├── results/
│   ├── metrics_summary.csv
│   └── figures/
│       └── policy_rule_growth.png
├── tests/
│   └── test_negotiation.py # sanity checks on protocol logic
└── paper/
    └── agentic_enterprise_integration.tex
```

## Reproducing the paper's results

```bash
pip install -r requirements.txt
python -m experiments.run_evaluation
```

This runs two experiments:

1. **Headline comparison** (5,000 synthetic cases × 20 random seeds,
   averaged): agentic architecture vs. baseline BPM/RPA on escalation rate,
   failure rate, and average replanning attempts. Referenced in Section VII
   of the paper.
2. **Policy-rule growth experiment**: shows the negotiation protocol's
   automatic-resolution rate as policy-rule coverage increases from 0% to
   100%, supporting the "narrow by design, grows via rules" claim in
   Section IV-A. Produces `results/figures/policy_rule_growth.png`.

Results are written to `results/metrics_summary.csv`.

## Headline results (5,000 cases × 20 seeds)

| Metric | Agentic architecture | Baseline BPM/RPA |
|---|---|---|
| Escalation rate | 9.7% | 47.2% |
| Failure rate | 0.9% | 0.0%* |
| Avg. replanning attempts (cases needing it) | 1.80 | n/a |
| Negotiation auto-resolution rate | 77.0% | n/a |

\* The baseline's 0% failure rate is a modeling artifact: the baseline
escalates every ambiguous case to a human, who is assumed in this simulation
to always resolve correctly. This is not a claim that traditional BPM/RPA
systems are failure-free in practice, only that this simulation does not
model human error on the baseline path.

## Running tests

```bash
python -m unittest discover tests -v
```

## Limitations

- Synthetic data, not real enterprise case data.
- Models coordination-protocol decision logic, not LLM reasoning quality.
- Confidence margins, error rates, and probability parameters (see
  `src/negotiation.py`, `src/replanning.py`, `src/case_generator.py`) are
  illustrative modeling choices, stated explicitly in code so results are
  reproducible and their assumptions are transparent, not fitted to any
  real dataset.
- A full LLM-based implementation (see the paper's discussion of candidate
  orchestration frameworks such as AutoGen, LangGraph, and Semantic Kernel)
  is future work.

## License

MIT License (see `LICENSE`).
