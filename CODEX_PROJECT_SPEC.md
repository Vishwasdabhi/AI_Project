# CODEX PROJECT SPECIFICATION
## Cross-Department Enterprise Task Agent — Five Independent AI Modules

> **Instructions to Codex:** Build the complete, runnable Python repository described below. Implement the actual algorithms, tests, synthetic datasets, experiments, documentation, and individual demos. **Do not integrate the five AI modules.** Do not stop after creating folder skeletons or pseudocode. Execute the tests and demo commands; fix failures before considering the work complete.

---

## 1. Project context and precise scope

- **Course:** Artificial Intelligence, IIT Bhubaneswar — Group 2.
- **Assigned domain:** Cross-Department Enterprise Task Agent. The broader project concerns tasks involving HR, Finance, Administration, IT, and management; fragmented information; role-based permissions; human approvals; deadlines; conflicting records; and workflow failures.
- **Chosen common use case:** **Employee onboarding** across these departments. Example request: *“Onboard employee EMP-017 before the deadline: verify HR information, obtain equipment approval, allocate a desk, create an IT account, and report blockers.”*
- **This deliverable is five standalone modules:**
  1. Search
  2. Constraint Satisfaction Problem (CSP)
  3. Reasoning under Uncertainty
  4. Planning
  5. Markov Decision Process (MDP) and Reinforcement Learning (RL)
- **Important:** The mid-evaluation explicitly permits independent module demonstrations; Planning is optional **for that evaluation**, although we want it implemented here. The semester-wide guidelines also require a Generative AI module and eventual integration, but **those are out of scope for this request**. Do not misrepresent these five unintegrated modules as satisfying the final integrated-project requirement.

### Non-negotiable boundaries

1. Each module must run as its own demonstration and test suite. **No module may import, call, or depend on the output of any other AI module.**
2. All modules may read the **same static synthetic data files** and use the same documented terminology/IDs. This is *shared context*, not module integration.
3. Do not implement a coordinator, LLM agents, a single end-to-end onboarding pipeline, GenAI orchestration, APIs connecting modules, or a combined decision engine.
4. No need for a web UI. Clear command-line outputs plus result files/plots are preferred.
5. No real employee data, real credentials, paid APIs, internet services, or network requirements. Everything should work locally with fabricated records.
6. **Permission and approval rules are hard constraints.** A confidence score, planner, or RL policy must never grant authorisation or bypass a required human approval. Use predefined approval state or simulated *external* approval outcomes.
7. Implement core AI algorithms in readable Python code rather than relying on solver/planner/RL packages to do the intellectual work. Document any supporting libraries.
8. Do not fabricate performance results or assert that one algorithm outperforms another without actual experiments.

## 2. Definition of a successful repository

The repo must be cloneable/installable and runnable from its root, with reproducible random seeds and no manual code edits. It must contain:

- Implementations of all five modules, with meaningful use of the enterprise scenario.
- At least one **normal**, one **failure/blocked**, and one **edge-case** scenario per module.
- Unit tests, runnable command-line demos, meaningful experiment scripts and captured example results.
- Baseline comparisons where specified, source-code documentation, algorithm rationale and limitations.
- A root README with exact setup, commands, sample inputs/outputs, dataset explanation, architecture (unintegrated), and per-module progress.
- Explicit dependency files/configuration; `.gitignore`; no absolute machine-specific paths.

Use **Python 3.11+** and `pytest`. Prefer standard library, `numpy`, `scikit-learn` (for TF-IDF only), and `matplotlib` (for plots). Pin or constrain dependencies in `pyproject.toml`. Core BFS/DFS, CSP, Bayesian update, planning search, MDP and Q-learning must be implemented by the team/codebase, not delegated to black-box frameworks.

---

## 3. Repository structure to create

```text
enterprise-task-agent/
├── README.md
├── CODEX_PROJECT_SPEC.md             # this file, copied into repo
├── CONTRIBUTING.md
├── pyproject.toml
├── .gitignore
├── data/
│   ├── README.md
│   ├── employees.json
│   ├── documents.json
│   ├── tasks.json
│   ├── policies.json
│   ├── approvals.json
│   └── scenarios/
│       ├── normal.json
│       ├── conflicting_records.json
│       ├── unavailable_staff.json
│       ├── restricted_access.json
│       ├── approval_pending.json
│       ├── impossible_deadline.json
│       └── workflow_failure.json
├── src/
│   └── enterprise_agent/
│       ├── __init__.py
│       ├── search/
│       │   ├── __init__.py
│       │   ├── graph_search.py
│       │   ├── document_search.py
│       │   └── cli.py
│       ├── csp/
│       │   ├── __init__.py
│       │   ├── model.py
│       │   ├── solver.py
│       │   └── cli.py
│       ├── uncertainty/
│       │   ├── __init__.py
│       │   ├── bayesian.py
│       │   ├── evidence.py
│       │   └── cli.py
│       ├── planning/
│       │   ├── __init__.py
│       │   ├── model.py
│       │   ├── planner.py
│       │   └── cli.py
│       └── rl/
│           ├── __init__.py
│           ├── environment.py
│           ├── q_learning.py
│           ├── baseline.py
│           └── cli.py
├── demos/
│   ├── demo_search.py
│   ├── demo_csp.py
│   ├── demo_uncertainty.py
│   ├── demo_planning.py
│   └── demo_rl.py
├── experiments/
│   ├── evaluate_search.py
│   ├── evaluate_csp.py
│   ├── evaluate_uncertainty.py
│   ├── evaluate_planning.py
│   └── evaluate_rl.py
├── tests/
│   ├── test_search.py
│   ├── test_csp.py
│   ├── test_uncertainty.py
│   ├── test_planning.py
│   └── test_rl.py
├── results/                      # small reproducible CSV/JSON and PNG outputs
└── docs/
    ├── architecture.md           # explicitly shows independent modules
    ├── data_dictionary.md
    ├── search.md
    ├── csp.md
    ├── uncertainty.md
    ├── planning.md
    ├── rl.md
    ├── experiments.md
    └── contributions.md
```

Use the `src` layout and package installation with `python -m pip install -e ".[dev]"`. All CLI scripts must work on Windows, Linux, and macOS without hard-coded paths. Small supporting files may be added as needed; keep the modules self-contained.

**Do not make** `src/enterprise_agent/common/orchestrator.py` or any equivalent integration component. A local JSON-loading helper is acceptable if it contains no business decisions; simplest is for modules to read fixtures independently.

---

## 4. Synthetic enterprise data and consistent assumptions

Build an internally consistent, readable fictional organisation with these departments:

- **HR:** verifies onboarding records.
- **Finance:** checks budget and routes expense approvals.
- **Administration:** allocates workspace and creates administrative records.
- **IT:** provisions accounts and equipment.
- **Management:** holds specified approval authority and oversees escalations.

### Minimum dataset contents

1. **`employees.json`**: at least 15 fictional staff and one incoming employee, with IDs, department, role, manager ID, skills/eligible tasks, availability slots, and permissions. Make a hierarchy with enough depth to test BFS vs DFS.
2. **`documents.json`**: at least 20 synthetic policies/employee records/emails/tickets with ID, title, body, department, source type, timestamp, access roles, and optional origin ID; include deliberately overlapping search terms and restricted records.
3. **`tasks.json`**: at least 6 onboarding subtasks with ID, duration in integer slots, eligible role(s), predecessor IDs, optional required permission, optional approval key, cost, and deadline. **Specify all time values in the same unit** (e.g. working-day slots, starting at slot 0).
4. **`policies.json`**: role permissions; actions requiring human approval; maximum budget; permitted delegations, if any. Treat them as normative rules, not uncertain guesses.
5. **`approvals.json`**: explicit statuses such as `pending`, `approved`, `rejected`, with named required approver role. A request for approval does not automatically mean approval granted.
6. **`data/scenarios/*.json`**: self-contained overrides or inputs for test cases. Document whether scenarios extend or replace base data; avoid ambiguous merging.

Illustrative task schema (expand carefully and consistently):

```json
{
  "id": "T-IT-01",
  "name": "Create IT account",
  "department": "IT",
  "duration_slots": 1,
  "eligible_roles": ["IT_ADMIN"],
  "predecessors": ["T-HR-01"],
  "required_permission": "provision_standard_account",
  "approval_key": null,
  "cost": 0,
  "deadline_slot": 5
}
```

Create an example which can be solved, plus separate scenarios for: conflicting sources; unavailable authorised staff; insufficient budget; restricted document; pending/rejected approval; impossible deadline; and unexpected execution failure.

### Shared policy invariants

- Sensitive information may be retrieved only by a role with the appropriate permission. Apply filtering **before** ranking or rendering document results; do not leak restricted content or its metadata via result counts.
- Assignment of a task requires eligible role, required permissions, availability and non-overlap; deadlines and dependencies must be satisfied.
- An approval is valid only if its status came from an authorised external approver or preexisting synthetic fixture. Solvers, planners and learners **cannot set approval to approved by themselves**.
- Use consistent, explicit identifiers and units; do not silently reinterpret deadlines as dates or as numbers of actions.
- The data must be fake and clearly labelled as generated for coursework; source reliability numbers are assumptions, not measured enterprise statistics.

---

## 5. Module A — SEARCH (standalone)

### Enterprise question

“Which responsible person/manager can handle this task, and which accessible policy or record gives the required information?”

### A1. Graph search — implement yourself

- Build an organisational graph from the employee hierarchy and relevant links. Define edge direction and what counts as an allowed traversal.
- Implement **BFS and DFS** using explicit queue/stack, visited set, predecessor/path reconstruction.
- Provide a query such as `find_person_by_role(start_id, role, requester_role)` or find a manager/reporting path.
- For unweighted graph traversal, compare traversal counts, number of edges in the returned path and runtime. Explain that BFS finds a minimum-hop path, whereas DFS does not guarantee one.
- Handle nonexistent start/target IDs, disconnected graph, cycles, ties and invalid requester roles.
- An employee's place in a graph does not itself grant permission to view sensitive fields. Mask or exclude restricted information.

### A2. Document search

- Implement a simple **keyword baseline** and a ranked **TF-IDF/cosine similarity** retrieval method (BM25 is an optional additional implementation).
- Tokenise text consistently and explain preprocessing. Make a labelled set of at least 8 evaluation queries with relevant document IDs.
- Filter documents by `allowed_roles` **before** scoring and before reporting matches.
- Return document ID, title (only when authorised), rank and a short allowed snippet/relevance score.
- Handle empty query, out-of-vocabulary terms, duplicate documents and access-denied cases without crashes or leaks.

### Demonstrations

1. Find the HR manager through the organisation graph.
2. Retrieve the relevant authorised equipment approval policy.
3. Attempt retrieval of a restricted payroll document as IT role; show that it is not disclosed.
4. Compare BFS vs DFS on the same graph; compare keyword vs TF-IDF on the same labelled retrieval queries.

### Evaluation and outputs

- Graph: correctness, visited-node counts, path length, timing.
- Documents: Precision@3, Recall@3 or another justified ranking metric, access leak count (must be zero), sample ranked results.
- Write metrics to `results/search_metrics.json` and explanations to `docs/search.md`.

### Acceptance tests

- BFS shortest-hop path; DFS returns an actually valid path; no path case; cycle termination; no permission leaks; valid ranking and OOV query handling.

---

## 6. Module B — CONSTRAINT SATISFACTION PROBLEM (standalone)

### Enterprise question

“Can onboarding tasks be assigned to authorised, available staff in legal time slots while respecting dependencies, deadlines, budget, and existing approvals?”

### Mathematical formulation

For each task `t`, define a pair of variables:

- `employee[t]`: member of the eligible-staff domain.
- `start[t]`: integer working-slot start time.

Constraints:

1. **Role and permission:** Assigned employee has the required role/eligibility and permission.
2. **Availability:** Employee is available for *every* slot occupied by the task.
3. **Non-overlap:** A staff member cannot run overlapping assigned tasks.
4. **Precedence:** `start[successor] >= start[predecessor] + duration[predecessor]`.
5. **Deadline:** `start[t] + duration[t] <= deadline[t]` using the documented exclusive-end convention.
6. **Budget:** Sum of relevant task costs <= budget; do not count funds not yet approved as available.
7. **Approval:** If a mandatory external approval is pending/rejected, report a **blocker**; never create an approval by solver assignment.

An implementation may assign `(staff_id, start_slot)` as a joint domain value for each task, provided all constraints above are enforced.

### Algorithms — implement yourself

- Baseline: **plain depth-first backtracking** with deterministic variable/value order.
- Improved solver: backtracking with **Minimum Remaining Values (MRV)** and **forward checking**; optional degree heuristic/value ordering.
- Check consistency incrementally and validate the final solution independently.
- Record explored search nodes, backtracks, runtime and solution status.
- Distinguish `SAT`, `UNSAT` and `BLOCKED_BY_EXTERNAL_APPROVAL` when appropriate; explain detected blockers without claiming a minimal unsatisfiable core.

### Demonstrations

1. Feasible assignment with staff IDs and occupied slots.
2. No eligible IT employee available before the deadline.
3. Two tasks competing for one available employee/time slot.
4. Rejected/pending approval blocks a purchase task.
5. Budget/deadline conflict.
6. Plain backtracking vs MRV + forward checking on increasingly difficult instances.

### Acceptance tests

- Every output assignment passes an independent constraint checker.
- Unsatisfiable instances never return partial allocations labelled as valid solutions.
- Approval states are never silently modified.
- MRV/forward-checking produces correct answers, with measured rather than assumed performance.

### Evaluation and outputs

Save feasible assignment and unsatisfiable/blocked explanations as JSON, solver metrics as CSV/JSON, and a comparison table in `docs/csp.md`.

---

## 7. Module C — REASONING UNDER UNCERTAINTY (standalone)

### Enterprise question

“Which conflicting enterprise record is most likely correct, and when should a human verify instead of the agent acting on an assumption?”

### Core approach

Implement an explainable **Bayesian hypothesis update** for small categorical claims, such as the true joining date or whether an HR detail is correct.

- Hypotheses: candidate values plus explicit prior probabilities (summing to 1).
- Evidence: reported value, source class, timestamp, reliability model and origin ID.
- Compute likelihoods under a documented *synthetic* source-error model. Update and normalise posterior probabilities using numerical precautions where necessary (e.g., log probabilities).
- Demonstrate Bayes' rule: `P(H | E) ∝ P(E | H) P(H)`.
- Handle missing records (posterior remains prior or reasoned fallback), conflicting values, stale documents, and low-confidence outcomes.
- Avoid naive multiplication of duplicated/correlated evidence: records copied from the same original `origin_id` must be grouped or otherwise treated using a documented dependence assumption.
- Optionally model freshness by adjusting source reliability **according to an explicitly stated synthetic rule**, not an invented real-world statistic.

### Decisions

Return:

```text
candidate_value, posterior_confidence, evidence_summary,
conflicts, decision = ACCEPT_EVIDENCE or VERIFY_WITH_AUTHORISED_PERSON
```

Use a configurable example threshold, such as `0.90`. **High confidence never bypasses required permissions, approvals, or other policy requirements.** A verified or high-confidence fact is not an authorisation.

### Demonstrations

1. Two consistent independent authoritative records.
2. Old document conflicts with recent official record.
3. Duplicate copied reports do **not** count as independent confirmations.
4. Missing records result in an appropriate verification request.
5. Equal-strength conflicting evidence leads to uncertainty/escalation.

### Evaluation

- Make a small seeded synthetic labelled dataset whose *ground truth is withheld from inference* until evaluation.
- Report prediction accuracy on accepted decisions, verification/escalation rate and **Brier score** (or log loss) for the declared prediction task.
- Show examples with priors, likelihoods, posteriors, and the reason for requesting confirmation.
- Document calibration limitations and assumptions: synthetic reliability values do not establish real-world confidence.

### Acceptance tests

- Posterior sums to 1; predictable mathematical example matches a hand calculation; correlated duplicates do not overcount; missing/conflicting evidence handled; high-confidence results do not change approval state.

---

## 8. Module D — PLANNING (standalone)

### Enterprise question

“What valid sequence of dependent enterprise actions reaches the onboarding goal, and how should that sequence change after failure?”

### Planning model

Use a **STRIPS-style forward state-space planner**:

- State: an immutable set/frozenset of true propositions (e.g., `hr_verified`, `desk_assigned`, `budget_approved`, `it_account_created`).
- Action: name, required positive preconditions, add effects, delete effects, and nonnegative step cost (default 1).
- Goal: a set of propositions required for successful onboarding.
- Valid action application only when preconditions are present.
- Detect repeated states to avoid infinite loops.

**Crucial approval rule:** `request_finance_approval` may add `approval_requested`, but **may not add `budget_approved`**. Actual approval must be present as an external input or simulated separately as an authorised environment event. If approval is absent and cannot be obtained within the current planning model, return `BLOCKED` or `NO_PLAN`, not an illegal plan.

### Algorithm

- Implement forward **BFS** for equal-cost plans; if supporting varying action costs, use Dijkstra/uniform-cost search instead of falsely claiming BFS is cost-optimal.
- Return ordered actions, intermediate states, checks for preconditions, and total plan cost.
- Show logical dependencies and parallelisable layers **only when actions have no conflicting effects and no exclusive-resource conflicts**. A topo order alone is not a full precondition/effect planner.
- Implement **replanning**: execute or simulate a prefix, then update the observable world state to reflect a task failure or resource loss; recompute a valid plan from the changed state (with an alternative route where available).

### Scenarios

1. HR verification precedes IT account creation; Finance, Administration and IT can run in parallel only when permitted by their actual preconditions/resources.
2. Mandatory approval pending blocks procurement.
3. IT provisioning route fails; an authorised fallback action exists and the planner revises the plan.
4. Unachievable goal and cyclic/unhelpful actions handled safely.

### Evaluation and outputs

- Validate returned plans by replaying actions from the original state and checking goal satisfaction.
- Report planning success rate on provided scenarios, plan length/cost, explored states, runtime, and replanning outcomes.
- Document where resource scheduling belongs to CSP rather than pretending the independent planner has solved all scheduling constraints.

### Acceptance tests

- No action fires without preconditions; no self-approval; returned plan reaches goal; no-solution handled; no cycles/infinite search; replanned path is valid after simulated failure.

---

## 9. Module E — MDP & REINFORCEMENT LEARNING (standalone)

### Enterprise question

“Given the current simulated workflow status, which tool-like action should the agent take next to complete onboarding efficiently and in compliance with enterprise policy?”

### E1. Implement a small, genuine MDP environment

Create a standalone finite-state environment with a documented tuple such as:

```text
(document_status, verified, approval_status,
 account_created, time_remaining, approval_requests_made)
```

Keep all state variables and ranges finite and small enough for a tabular Q-table. If hidden true information exists, clearly explain that the simulation is an **observable MDP approximation**, not a complete partially observable enterprise environment. To remain Markov, include enough state so that transition and reward probabilities depend only on the current state and action.

Actions may include:

```text
SEARCH_RECORD, VERIFY_RECORD, REQUEST_APPROVAL,
EXECUTE_IT_TASK, ESCALATE, STOP
```

Define **explicit transition probabilities** in `environment.py`, including search success, verification outcomes, and simulated *external* approval decisions. Ensure all probabilities are valid and seeded sampling is reproducible. Human approval is represented by an external simulated event, **not** by an RL agent granting itself approval.

Implement:

```python
reset(seed: int | None = None) -> initial_state
step(action) -> (next_state, reward, terminated, truncated, info)
```

Record blocked/invalid action attempts in `info` and enforce authorisation before state mutations. A policy cannot complete restricted or approval-dependent operations without required permission/approval.

### E2. Reward design

Document and justify an example reward table:

| Event | Illustrative reward |
|---|---:|
| Successfully complete an authorised workflow | +100 |
| Necessary successful verification | +5 |
| Every tool/action call | -1 |
| Redundant verification or unnecessary approval request | -5 |
| Incorrect/failed action | -20 |
| Attempted unauthorised action (blocked) | -100 |

These values are **design assumptions**, not sourced from real enterprises. Prevent reward farming (e.g., repeated verification) and ensure the terminal success condition checks real simulated state, not the agent's claim. End or truncate episodes reliably after a bounded number of steps.

### E3. Implement Q-learning from scratch

Use tabular Q-learning with epsilon-greedy exploration:

```text
Q(s,a) <- Q(s,a) + alpha * [r + gamma * max_a' Q(s',a') - Q(s,a)]
```

- Use no bootstrap term for terminal states.
- Document the action-selection policy for blocked/unavailable actions, and apply it consistently in training/evaluation.
- Configurable `alpha`, `gamma`, epsilon schedule, episodes, maximum steps and random seed.
- Save training curves (moving-average return), final Q-table in a portable representation, and evaluation metrics.

### E4. A fair rule-based baseline

Implement a simple deterministic baseline with rules such as:

1. Missing record → search.
2. Present but unverified → verify.
3. Approval required and pending → request/wait for external approval.
4. Preconditions and approvals satisfied → execute.
5. Unrecoverable or exceeded attempts → escalate/stop.

**Evaluate trained Q-learning and rules on the same independently seeded scenario distribution, without training during evaluation.** Report mean and dispersion over at least 3 seeds/runs (prefer 5 if quick).

### Metrics

- Workflow completion percentage.
- Mean cumulative reward, episode length, and action/tool-call count.
- Approval request count; invalid/unauthorised attempts (actual policy violations must remain zero).
- Training return curve and comparison table against baseline.
- Clearly state if Q-learning does not beat the baseline; analyse rather than fabricate improvement.

### Acceptance tests

- Deterministic seeded replay; valid transition probabilities; state always in allowed space; no unauthorised state mutations; approval never self-granted; terminal transitions stop bootstrapping; Q-values update on known toy transition; episode always terminates or truncates.

---

## 10. Evaluation scenarios and minimum evidence

Use the same **fictional onboarding theme**, but **run each module independently**. Scenarios need not represent end-to-end integration.

| Scenario | Search | CSP | Uncertainty | Planning | RL |
|---|---|---|---|---|---|
| Normal onboarding | Find records/person | Allocate legal staff | Evaluate evidence | Find valid plan | Finish workflow |
| Conflicting records | Retrieve relevant records | N/A | Escalate or select supported hypothesis | N/A | Verify before acting |
| Unavailable authorised IT staff | Find alternate path/staff | No-feasible/alternate allocation | N/A | Replan if model allows | Block/choose alternate |
| Restricted payroll record | No disclosure | Never assign forbidden actor | Never authorise access | Never produce illegal action | Block prohibited action |
| Pending/rejected Finance approval | Find policy | Explain blocked assignment | Confidence cannot grant approval | Block procurement | Request/escalate; cannot self-approve |
| Deadline / workflow failure | Relevant task lookup | Explain infeasibility | N/A | Replan or fail honestly | Learn cost of retries/delays |

For **each** module, save at least:

- One clear CLI demonstration showing its input, algorithm, output and reason.
- Tests covering correctness, failure cases and safety invariants.
- A small evaluation result generated by the code, not hand-written claims.
- `docs/<module>.md` explaining algorithm, modelling assumptions, complexity/limitations and a baseline if appropriate.

---

## 11. Mandatory executable commands

Set up:

```bash
python -m venv .venv
# Activate according to your OS, then:
python -m pip install -e ".[dev]"
python -m pytest -q
```

All five **standalone** commands must work after installation, run from repository root and not require data from other modules' output:

```bash
python demos/demo_search.py
python demos/demo_csp.py
python demos/demo_uncertainty.py
python demos/demo_planning.py
python demos/demo_rl.py
```

All five experiment commands must work using configured small/default runs (especially do not make RL training unreasonably slow by default):

```bash
python experiments/evaluate_search.py
python experiments/evaluate_csp.py
python experiments/evaluate_uncertainty.py
python experiments/evaluate_planning.py
python experiments/evaluate_rl.py
```

For the RL demo, allow a configurable episode count and seed, and either train a small reproducible agent or load a locally produced demonstration Q-table. If loading a file, document how the user generates it; ensure a fresh checkout works.

Scripts should locate project resources relative to `Path(__file__).resolve()` or an explicit CLI argument rather than relying on the current working directory. Print human-readable output. Ensure demo commands return nonzero on genuine failures and do not silently swallow exceptions.

---

## 12. Testing, quality, and integrity rules

### Testing expectations

- Use `pytest` and deterministic fixtures. At least **6 meaningful tests per module**; ideally more.
- Separate correctness tests from timing comparisons; time-based tests should not be brittle.
- Avoid tests that merely check whether a function returns a nonempty object.
- Implement independent solution/plan verifiers for CSP and Planning where feasible.
- Add reproducible numeric worked-example tests for Bayesian update and Q-learning update.
- Add regression tests for permission leaks, approval bypass, invalid action attempts and missing data.
- Document all seeds, numbers of episodes, synthetic probabilities, thresholds, and dataset counts used in experiments.

### Code quality

- Type hints on public functions; docstrings for non-obvious logic.
- Clear, small functions and domain-oriented naming.
- Handle missing files, malformed JSON, invalid role/IDs and empty cases with informative errors.
- Keep dependencies modest; avoid huge frameworks for simple algorithms.
- `.gitignore` for `.venv/`, `__pycache__/`, `.pytest_cache/`, secret files, and large generated artefacts.
- Do not include fabricated screenshots, fake experimental data, hard-coded machine paths, or statements that an algorithm was empirically evaluated if it was not.

### Documentation

The root `README.md` must include: project objective; **five independent modules** statement; synthetic data contents; repository tree; exact setup and commands; examples of input/output; algorithms used; key metrics; result locations; assumptions; limitations; current non-integration scope; team contribution mapping and references.

`docs/architecture.md` should use a simple diagram:

```text
                           Synthetic enterprise data
                             /    /    |    \    \
                       Search  CSP  Uncertainty Planning RL
                          |     |       |         |       |
                       demo  demo    demo      demo    demo
```

The arrows mean **read-only fixture access only**, **NOT** intermodule information flow. Mark any planned final integration as future work, not implemented.

### Suggested ownership for eight students

| Member | Assigned work |
|---|---|
| 1 | Search — BFS/DFS organisational graph |
| 2 | Search — document retrieval, TF-IDF and role filtering |
| 3 | CSP — formulation, constraints, baseline |
| 4 | CSP — backtracking, MRV, forward checking, tests |
| 5 | Uncertainty — Bayesian model, conflicts, calibration |
| 6 | Planning — preconditions/effects, search, replanning |
| 7 | RL — MDP simulation and safety enforcement |
| 8 | RL — Q-learning, rule-based baseline, experiments |

All members help review dataset assumptions, test cases and documentation. These assignments are for responsibility tracking, not an instruction to create isolated, incompatible mini-projects.

---

## 13. Implementation order for Codex

Follow this sequence, **without requesting extra user input unless absolutely blocked**:

1. Read this complete specification and create the project skeleton, package configuration and README.
2. Generate the coherent synthetic dataset, policies, approval fixtures and documented data dictionary; validate references and units.
3. Implement Search and its tests/demo/evaluation.
4. Implement CSP and its tests/demo/evaluation.
5. Implement Bayesian Uncertainty and its tests/demo/evaluation.
6. Implement Planning and its tests/demo/evaluation.
7. Implement RL environment first, then tabular Q-learning and rule baseline; add tests/demo/evaluation.
8. Run the full test suite and **all ten** demo/experiment commands. Fix any broken or flaky output.
9. Generate small authentic `results/` artifacts and concise module write-ups using computed measurements.
10. In the final Codex response, report exactly what was built, which commands passed, where results are stored, outstanding limitations and any omitted requirements. Do not claim runs that were not actually executed.

If runtime becomes a problem, use a smaller default RL run and let the user opt into long training with a CLI flag. Prefer a smaller **correct, tested implementation** over a complicated unfinished design.

## 14. Final acceptance checklist (Codex must satisfy)

- [ ] The repo installs in a fresh Python 3.11+ virtual environment.
- [ ] Five distinct module implementations exist: Search, CSP, Uncertainty, Planning, RL.
- [ ] No AI module imports or calls another AI module.
- [ ] Every module independently reads controlled synthetic data and has a runnable demo.
- [ ] Five evaluation scripts run and produce honest reports.
- [ ] At least 30 meaningful module-level tests pass, including safety/failure cases.
- [ ] Search has BFS/DFS and document retrieval, with permission-safe results.
- [ ] CSP has formal constraints, a real backtracking solver and a heuristic comparison.
- [ ] Uncertainty has a real Bayesian update and a justified escalation decision.
- [ ] Planning has a real precondition/effect state-space planner and a replanning case.
- [ ] RL has a valid MDP simulator, Q-learning, reward curves and a rule baseline.
- [ ] Permissions and external approvals cannot be bypassed by any module.
- [ ] README documents commands, scenarios, metrics and important limitations.
- [ ] No frontend, GenAI coordinator, or cross-module integration was implemented.

---

## 15. Academic note

The specifications in the supplied course handouts describe a wider **semester-long** enterprise agent. The five independent implementations here are deliberately scoped for the user's requested implementation stage. In the final project, course guidance expects integration and a GenAI component; those are **future requirements** and should be disclosed accurately in any submission or presentation. Cite all external code, papers, datasets and libraries and ensure students can explain the algorithms they submit.
