# Cross-department enterprise task agent

A local Python workbench for simulating employee onboarding and account recovery. Select a case and a scenario to see the records used, the evidence decision, the staff schedule, the action plan, the IT tool calls and the department handoffs. The final report shows whether the requested work completed, was blocked, or needs human review.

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

## Demonstrate the system

1. Run **Onboarding / Normal** with seed 7. Seven tasks should complete. Inspect the HR evidence origin, the schedule, the Q-policy's verification and execution calls, and Management's report.
2. Select **Workflow failure**. The primary IT route fails before committing effects. The planner computes a fallback from the observed state. **Staff change** and **Deadline change** demonstrate a fresh schedule after a pre-execution update.
3. Select **Approval pending** and run with **Await decision**. The schedule is blocked. Choose the simulated director's approval or rejection and run again to see the difference. Each run starts a separate simulation.
4. Switch to **Account recovery / Normal**. EnterpriseBench ticket 900 supplies the issue. Three tasks triage the ticket, restore the account and record closure. **Conflicting records** requires human verification.
5. In **Records & directory**, compare keyword/TF-IDF and BFS/DFS. Search for `email account` as IT_ADMIN, then EMPLOYEE. IT-only benchmark tickets are visible only in the IT role view. **Evaluation** shows stored experimental measurements and the RL training curve.

## Data, algorithms and results

The coursework data include 17 fictional employees, 22 documents, seven onboarding tasks and external policy fixtures. The workbench separately indexes 163 original service tickets from the EnterpriseBench paper. The account-recovery tasks, deadlines, simulated approvals and permissions were designed for this project. Source, pinned revision and license are in [dataset provenance](data/enterprisebench/README.md).

The core algorithms are implemented in Python. The coordinator passes permitted retrieval results to categorical Bayes, validated CSP assignments to a uniform-cost STRIPS planner, and planned IT operations to a masked Q-learning policy or rule baseline. A local SmolLM2-135M-Instruct model generates grounded department messages and a manager report. The UI offers simulated roles for a local coursework operator. Each case runs in memory and makes no changes to enterprise accounts or employee records.

| Directory | Contents |
|---|---|
| src/enterprise_agent | Five algorithm packages, workflow coordinator, departmental agents and local web app |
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

Read the [final report](docs/final_report.md), [architecture](docs/architecture.md), [experiments](docs/experiments.md), [execution record](results/validation.json) and [team responsibilities](docs/contributions.md).
