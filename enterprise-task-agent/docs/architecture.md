# Integrated case execution

```text
Case selection + simulated role
    → permitted record retrieval + directory lookup
    → Bayesian claim assessment → reviewer if confidence is insufficient
    → CSP schedule and independent constraint checker
    → staff-bound STRIPS plan and replay verifier
    → simulated action effects; guarded IT operation via MDP + selected policy
    → department messages → manager report and case ledger
```

Each run loads fresh inputs. The coordinator in workflow.py owns the case. The original five algorithm packages expose independently testable interfaces. The HTTP handler in app.py serves only the UI assets and explicit read/simulation endpoints on loopback.

The selected workflow determines the tasks and evidence it needs. Record search filters roles before scoring. Bayes consumes observations derived from the permitted records. A low-confidence decision stops the run and identifies the reviewer from the directory. CSP checks approval provenance, roles, occupied slots, dependencies, deadlines and budget. A simulated external director response is scoped to the selected pending case and checked by the CSP.

An accepted allocation binds the actor and exclusive resource of each planning action. Preconditions encode completed predecessors, permissions, approval keys and route availability. Each effect records one completed task. Uniform-cost search chooses a route, then the verifier replays actions in scheduled finish order. The planner can reuse the prefix after a primary route failure. A staff or deadline update observed before execution triggers CSP and planning again.

At the protected IT step the coordinator supplies the assigned actor, upstream verification, budget and external approval to the MDP. The policy can verify, execute or hand off. Only simulated success commits the planned effect. Department agents receive their own event facts and predecessor messages. Management receives the departmental summaries and verified outcome. The model has no mutation tool. The ledger is the authoritative run record.
