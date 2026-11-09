# Cross-department enterprise task agent

## Problem and scope

An operations coordinator needs a defensible answer to a request such as “onboard EMP-017” or “restore access for service ticket 900.” The output is a simulated execution ledger showing evidence, who did the work, when each task finished, dependencies, approvals, failures and handoffs. Inputs are structured requests, records, staff availability, task costs and deadlines. The twelve scenario choices include external failures and updates that arrive after initial scheduling.

## Architecture and module decisions

| Component | Input and decision | Output used downstream |
|---|---|---|
| Search | Role-filtered TF-IDF over documents or published ticket issues. BFS locates a reviewer. The explorer also offers keyword ranking and DFS. | Permitted evidence with source IDs and reviewer path |
| Uncertainty | Group reports by origin, apply source reliability and freshness, then normalise categorical posteriors. | An accepted claim permits scheduling. Weak or contradictory evidence routes the case to review. |
| CSP | Assign each task a permitted employee and legal interval under availability, precedence, budget and approval constraints. Compare plain backtracking with MRV and forward checking. | Independently checked actor and time assignments |
| Planning | Bind actors and permissions to STRIPS actions. Uniform-cost search can choose the more expensive fallback. Replay the actions against preconditions. | Ordered effects, route choices and schedule for execution |
| MDP / RL | Supply the planned actor and external authority to the finite MDP. IT verifies the retrieved record in its tool context, then acts or escalates. A seeded tabular Q-policy and deterministic rules are selectable. | Successful execution permits the protected effect. The trace records tool calls, rewards and outcomes. |
| Departmental GenAI | HR, Finance, Administration and IT receive verified event facts and messages from predecessors. Management receives their summaries and the case outcome. | Local CPU model produces grounded handoffs and a manager summary displayed alongside the ledger. |

The reporting model is SmolLM2-135M-Instruct with int8 ONNX weights. Greedy decoding is constrained to token sequences supported by verified facts. For departmental and manager summaries the model can select which verified fact to emphasise. This deliberately limits language variety and protects employee IDs, approval states and action outcomes. Messages never authorise a mutation. Model weights are pinned by revision and SHA-256. [Base model](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct) · [Pinned ONNX distribution](https://huggingface.co/onnx-community/SmolLM2-135M-Instruct-ONNX/tree/b8a5c0f183b78c55955a5364f610c36668b5e681)

## Research adaptation

Vishwakarma et al. motivate enterprise agents that retrieve fragmented records and work within permissions. This project uses their published IT incident records for retrieval and one specific service case. Ticket **900** describes email account access trouble. Its Issue field supplies evidence, while its published Resolution is withheld. For historical replay, freshness is evaluated as of the incident date. A single ticket report has assumed reliability .85 and acceptance threshold .80. The conflict scenario adds a separate, equally strong contradictory local report. Onboarding uses .90 and checks the official joining record. Its conflict scenario also admits the older email as evidence.

The local extension binds a validated CSP schedule to planning actions and requires the learned or rule policy to finish the protected IT operation before that effect is recorded. WorkArena++ motivates dependent knowledge-work tasks and τ-bench motivates policy-following tool execution. Only the EnterpriseBench service data are used here. Dataset results refer to this project's fixtures and scenarios. [EnterpriseBench paper](https://aclanthology.org/2025.emnlp-main.466/) · [Dataset provenance](../data/enterprisebench/README.md) · [WorkArena++](https://arxiv.org/abs/2407.05291) · [τ-bench](https://arxiv.org/abs/2406.12045)

## Execution and recovery

In normal onboarding the schedule assigns seven tasks across the four operational departments. HR verification is a predecessor of account creation. Equipment issue also needs Finance's budget check and an externally approved purchase. Recovery uses three tasks and an independent recovery approval key. Its local policy assigns zero monetary cost, so a reduced budget alone still allows it to complete. The searchable benchmark corpus includes 163 distinct tickets. The implemented recovery workflow targets ticket 900 specifically.

A primary route failure consumes no additional working slot in this model. The coordinator removes the failed route, retains completed effects, searches from the changed state and replays the fallback. A staffing change or a tighter deadline arrives before the first scheduled action in its respective scenario, invalidating the original allocation. Re-solving can find alternate staff or report infeasibility. Pending approvals halt the run. The optional director response in the UI supplies a synthetic external decision to a fresh run.

## Evaluation

The integrated experiment covers two workflows, twelve scenarios and two policies at seed 7. Of 48 combinations, 16 completed, 14 were infeasible, 10 requested evidence verification and 8 were blocked on approval. Most scenarios deliberately inject blockers, so the completion fraction is not a real-world reliability estimate. Two normal runs also execute the local language model and save the generated reports. [Integrated results](../results/integrated_metrics.json)

In the separate policy experiment, five agents train for 2,500 episodes each. Rules achieve 62.0% mean completion versus 53.4% for Q-learning on paired held-out episode seeds. This comparison uses the original random initial-state distribution. Integrated runs instead start IT with workflow-specific evidence and approval. The default policy comparison is therefore not a head-to-head benchmark on EnterpriseBench. Full retrieval, Bayesian, CSP and planner measurements are in [experiment results](experiments.md).

## Limits and contributions

This is a local single-operator simulation with selectable roles and predefined workflows. Requests use a structured selector. The app does not authenticate real employees, provision accounts, store persistent cases, or measure language quality with human reviewers. Working slots describe staff allocation. Tool steps within the IT operation have their own finite horizon. Source reliability, reward values and local enterprise policies are design assumptions. Each run is isolated, so concurrent simulations do not reserve resources across cases.

See the [team responsibility map](contributions.md) for the proposed allocation and the distinction between suggested responsibilities and verified student contributions. The software, datasets, model, tests, results and demonstration commands are documented in the [README](../README.md).

