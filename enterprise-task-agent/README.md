# Enterprise Task Agent — independent AI coursework modules

Artificial Intelligence, IIT Bhubaneswar, Group 2. This repository implements
Search, CSP, Bayesian Uncertainty, Planning, and MDP/Q-learning for fictional
employee onboarding. **The five modules are independent.** They read static
fixtures; none imports another AI module or consumes another module's results.
There is no integrated agent, frontend, network service, or GenAI component.

## Setup

Use Python 3.11 or later, from this directory:

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q
```

Run each demonstration and evaluation separately:

```sh
python demos/demo_search.py
python demos/demo_csp.py
python demos/demo_uncertainty.py
python demos/demo_planning.py
python demos/demo_rl.py --episodes 2500 --seed 17
python experiments/evaluate_search.py
python experiments/evaluate_csp.py
python experiments/evaluate_uncertainty.py
python experiments/evaluate_planning.py
python experiments/evaluate_rl.py
```

Scripts resolve data relative to their source files. They also work from another
working directory after editable installation. For fresh checkouts, the RL demo
trains its own small table. See individual CLI `--help` and [experiment notes](docs/experiments.md).

## Repository

```text
data/                    fabricated employees, documents, tasks, policies, approvals, scenarios
src/enterprise_agent/    search/ csp/ uncertainty/ planning/ rl/ and file-only IO helper
demos/                   five separate entry points
experiments/             five separate reproducible evaluations
tests/                   correctness, numeric examples, safety and failure cases
results/                 measured JSON/CSV reports, Q-table and training PNG
docs/                    models, data dictionary, metrics, limitations, ownership
tools/                   deterministic fixture generation
```

All time values are integer working slots from zero, with exclusive finish times.
All records and people are fabricated. Reliability, transition and reward values
are design assumptions. See [data description](data/README.md) and
[architecture](docs/architecture.md). Permissions and external approval fixtures
are hard constraints, never inferred from confidence or granted by an algorithm.

## Modules and progress

| Module | Implemented algorithms | Example input → output | Measured artifacts |
|---|---|---|---|
| Search | queue BFS, stack DFS, keyword, manual TF-IDF cosine | EMP-014, HR_MANAGER; equipment approval → accessible people/documents | search_metrics.json |
| CSP | plain backtracking; MRV + forward checking; independent verifier | normal / approval_pending → SAT / BLOCKED_BY_EXTERNAL_APPROVAL | csp_metrics.json, csp_metrics.csv, csp_assignments.json |
| Uncertainty | log-space categorical Bayes, origin grouping, freshness | conflicting or missing records → posterior and ACCEPT_EVIDENCE / VERIFY_WITH_AUTHORISED_PERSON | uncertainty_metrics.json |
| Planning | uniform-cost forward STRIPS, replay, safe parallel layers, replanning | normal / failed primary IT route → valid plan / fallback | planning_metrics.json |
| RL | finite observable MDP, tabular Q-learning, deterministic rules | local simulated workflow → reward/completion comparison | rl_metrics.json, rl_q_table.json, rl_training.png |

All five implementations, tests, demos, and evaluations are complete; exact current
measurements are in the generated reports and [experiment documentation](docs/experiments.md).
No relative performance claim is made without those measured results. Full tests
and the ten required commands are recorded in `results/validation.json`.

The captured evaluation has zero search leaks and zero RL policy violations.
TF-IDF Recall@3 is 1.00 on ten labelled queries; Bayesian accepted-case accuracy
is .96 on 75 accepted cases out of 240. At 2500 episodes per seed, Q-learning
completes 53.4% of held-out workflows versus 62.0% for rules. These are small
synthetic measurements, with dispersion and caveats in the module documents.

Sample excerpts from the default demo outputs (full traces are saved in validation logs):

```text
Search: EMP-014 -> HR_MANAGER via BFS: EMP-014, EMP-007, EMP-002
Search: payroll salary bank as IT_ADMIN: []
CSP: normal -> SAT; approval_pending -> BLOCKED_BY_EXTERNAL_APPROVAL
Uncertainty: two independent fresh official records -> ACCEPT_EVIDENCE
Uncertainty: no records -> VERIFY_WITH_AUTHORISED_PERSON
Planning: normal -> SOLVED, 6 actions, cost 6; primary failure -> authorised fallback
RL: normal -> completed=1, return=102; restricted raw attempt -> blocked, no account created
```

## Limitations and academic scope

Small synthetic fixtures demonstrate algorithms, not deployment readiness or
real enterprise calibration. Search is lexical; CSP is exponential; Planning uses
a small propositional model, not a calendar scheduler; tabular RL uses an observable
simulation, not a complete partially observable workplace. Successful reasoning
does not authorise access. Final semester integration and GenAI remain future work.
Students must review and be able to explain this code before submission.

See [contribution mapping](docs/contributions.md), [contribution guide](CONTRIBUTING.md),
and each module's write-up for pseudomathematical assumptions, complexity and references.
Algorithms are implemented locally without solver/planner/RL frameworks. Supporting
libraries are NumPy (numeric summaries), Matplotlib (plots), and pytest (tests).

References: Russell & Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed.
(search, CSP, planning, Bayes); Sutton & Barto, *Reinforcement Learning: An Introduction*,
2nd ed. (tabular Q-learning); Salton & McGill, *Introduction to Modern Information
Retrieval* (TF-IDF). No external code or dataset was copied; all fixtures are generated here.
