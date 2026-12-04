# Cross-department enterprise task agent

A local multi-agent system that carries out cross-department requests such as employee onboarding and account recovery. Type a request: a manager agent interprets it into subtasks, HR, Finance, Administration and IT agents gather evidence and act within their own tools and permissions, and every decision is made or checked by the five AI modules (search, CSP, planning, Bayesian reasoning, reinforcement learning). The final report shows what completed, what was blocked and why, or what needs human review.

## Run on your computer

From this directory, use Python 3.11+ and an isolated environment. On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe tools/fetch_model.py
.\.venv\Scripts\python.exe -m enterprise_agent.app
```

On Linux or macOS:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python tools/fetch_model.py
.venv/bin/python -m enterprise_agent.app
```

Open [the workbench](http://127.0.0.1:8765). Use `--port 8766` if the default port is occupied. Ctrl+C stops the server. The one-time setup downloads the pinned CPU language model (approximately 139 MB including its tokenizer). A second setup run verifies the files and skips valid downloads. Inference, retrieval, simulation and plotting then work offline. No private key is required.

Optional: a Claude backend interprets requests and writes agent messages; every output is checked against the records and verified facts, and anything that fails falls back to the local model ([details](docs/genai.md)).

```sh
.venv/bin/python -m pip install -e ".[dev,claude]"
ant auth login   # or set ANTHROPIC_API_KEY
ENTERPRISE_AGENT_LLM=claude .venv/bin/python -m enterprise_agent.app
```

## Demonstrate the system

1. Run the default request (**Onboarding / Normal**, seed 7). Seven tasks complete. Inspect the interpretation, the evidence table, the schedule, the Q-policy's IT tool calls, the agent activity table and the final report.
2. Edit the request to `EMP-017 starts Monday and only needs an IT account.` Only four tasks are scheduled and no approval is needed. Try `hello` or `Please onboard EMP-005` to see a clarification instead of a guess.
3. Select **Outdated records**: the joining record is stale, so HR consults the HR system of record before proceeding. **Missing records** ends with a reviewer; **Conflicting records** proceeds on the more reliable source and IT re-verifies.
4. Select **Approval pending**. The schedule carries a condition; the IT policy requests approval and waits. Leave the director response on *sample* (seed 7 samples a rejection) or choose approve/reject.
5. Select **Workflow failure**, **Staff change** and **Deadline change** to see replanning; **Restricted access** (requester EMPLOYEE) is refused before any record is read.
6. Choose **Account recovery**, or type `Password reset needed, I am locked out of email (ticket 1955).` Any of the 163 EnterpriseBench tickets can be named; a VPN ticket such as 717 goes to a reviewer.
7. In **Records & directory**, compare keyword/TF-IDF and BFS/DFS, and search `email account` as IT_ADMIN, then EMPLOYEE. **Evaluation** shows the stored measurements and the RL training curve.

## Data, algorithms and results

The coursework data include 17 fictional employees, 22 documents, seven onboarding tasks, an HR system of record and external policy fixtures. The workbench separately indexes 163 original service tickets from the EnterpriseBench paper. The account-recovery tasks, deadlines, simulated approvals and permissions were designed for this project. Source, pinned revision and license are in [dataset provenance](data/enterprisebench/README.md).

The core algorithms are implemented in Python without AI libraries. The manager agent interprets the request; HR or IT retrieves permitted records and categorical Bayes assesses them (consulting a second source when confidence is low); the CSP schedules permitted staff, treating pending approvals as conditions; a uniform-cost STRIPS planner orders the work and replans after failures; and at the protected IT step a masked Q-learning policy (or the rule baseline) verifies, requests approval, waits, executes or escalates. A local SmolLM2-135M-Instruct model phrases department messages by choosing among verified facts. Each case runs in memory and makes no changes to enterprise accounts or employee records.

| Measured (see [experiments](docs/experiments.md)) | Result |
|---|---|
| RL, default model: return Q-learning / rules / exact optimum | 55.45 / 56.20 / 56.45 |
| RL, unreliable search: Q-learning / rules / optimum | 23.28 / −8.65 / 23.28 |
| Integrated runs at seed 7 (48) | 20 completed, 10 infeasible, 8 approval-blocked, 6 to reviewer, 4 access denied |
| Request parser on 24 held-out phrasings | 20 correct |

| Directory | Contents |
|---|---|
| src/enterprise_agent | Five algorithm packages; agents.py (department and manager agents), request.py, llm.py, integration.py; local web app |
| data | Coursework fixtures, scenarios, model assumptions and EnterpriseBench records |
| demos, experiments | Standalone algorithm demos and measurements, integrated case evaluation |
| tests, tools | Regression tests, fixture generator, model installer and validation harness |
| results | Captured metrics, generated reports, validation logs, Q-table and training curve |
| docs | Final report, data dictionary, architecture, experiments and contribution mapping |

After setup, activate the environment or use its Python executable for the following commands.

```sh
python -m pytest -q
python experiments/evaluate_integrated.py
python tools/validate_repository.py
```

The validation harness also runs each standalone command, e.g. `python demos/demo_csp.py` and `python experiments/evaluate_rl.py`. Replace the suffix with search, csp, uncertainty, planning or rl. The shared entry points remain available for isolated module comparisons. The original CODEX_PROJECT_SPEC.md describes the earlier independent-module stage.

Read the [final report](docs/final_report.md), [architecture](docs/architecture.md), [agents and language models](docs/genai.md), [experiments](docs/experiments.md), [execution record](results/validation.json) and [team responsibilities](docs/contributions.md).
