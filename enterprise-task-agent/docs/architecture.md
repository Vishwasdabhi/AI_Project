# Deliberately independent architecture

```text
                           Synthetic enterprise data
                             /    /    |    \    \
                       Search  CSP  Uncertainty Planning RL
                          |     |       |         |       |
                       demo  demo    demo      demo    demo
```

Arrows mean read-only static fixture access, **not intermodule information flow**.
Each directory under `src/enterprise_agent` implements its own model and algorithm.
There are no imports, calls, output dependencies, coordinator, API or shared
decision engine among the five AI modules. `enterprise_agent.io` only loads JSON
and locates/writes files. Root package import executes no algorithms.

Each module has its own demo, experiments, tests and outputs. CLI modules contain
their own evaluation drivers. `tools/validate_repository.py` invokes commands and
records their exit codes; it neither reads decisions nor chains module outputs.
The import-boundary test checks all module source files using AST inspection.

The same incoming EMP-017, tasks, roles, source IDs, and working-slot vocabulary
make the separate demonstrations comparable. Models intentionally answer different
questions: a directory path does not grant access; Bayesian belief does not approve
expenditure; the planner's resource layers do not claim CSP staff/time feasibility;
an RL simulation is not executing a live business workflow.

Final-semester integration and a GenAI component remain future coursework. Neither
is implemented or claimed as complete here. The five completed independent modules
cover the requested mid-stage deliverable, including the optional-for-evaluation
Planning module.
