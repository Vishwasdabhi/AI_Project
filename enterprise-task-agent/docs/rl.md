# MDP and reinforcement learning

Run `python demos/demo_rl.py --episodes 2500 --seed 17` (fresh local training) or
`python experiments/evaluate_rl.py --episodes 2500 --eval-episodes 200`.
Longer training is optional; default evaluation trains five independent agents.
No solver/RL framework or another AI module participates.

The observed finite state is
`(document_status, verified, approval_status, account_created, time_remaining,
approval_requests_made, permission, closed, budget_available)`.
Domains are `{missing,present,conflict}`, Boolean, `{pending,approved,rejected}`,
Boolean, `0..10`, `0..2`, Boolean, Boolean, Boolean. Thus the unconstrained bound
is 9504 states; many combinations are invalid/unreachable. Permissions and budget
are external fixed inputs included in the observed state. The fixture requires
both standard-account provisioning and equipment-issue authority for the combined
simulated IT operation. Costs are checked against the static budget. This is a
small observable MDP approximation with no hidden employee truth; it does not
solve the real enterprise POMDP. All transition randomness depends only on the
current observed state, action and fixed environment parameters.

Actions: SEARCH_RECORD, VERIFY_RECORD, REQUEST_APPROVAL, WAIT_APPROVAL,
EXECUTE_IT_TASK, ESCALATE, STOP. `transitions` exposes every branch and probability;
`step` samples with a local `random.Random`. Each call decrements time, even when
blocked. Success/handoff/stop close an episode; zero remaining time truncates it.
Acting before reset or after termination raises ValueError.

| Conditional transition | Synthetic probabilities / effects |
|---|---|
| Search missing record | 0.8 present; 0.2 still missing |
| Verify present/conflicting record | 0.9 present+verified; 0.1 missing+unverified |
| Request when verified/pending | Record one request, stay pending with probability 1 |
| Wait with outstanding pending request | External authorised decision: approved 0.65, rejected 0.15, still pending 0.20 |
| Execute | Only verified + explicit permission + budget + approved; then terminal success |
| Escalate / stop | Terminal handoff / stop; does not create account |

Only WAIT can receive a new external approval; a request itself never grants one.
Rejected approval stays rejected under every action. Fixture approval is accepted
only from the named Director with authorised external provenance. Raw forbidden
execution attempts are blocked before protected mutations. The clock still ticks;
that is not a protected business mutation. Demo contains an explicit raw probe in
addition to masked policy episodes. `policy_violation` records actual forbidden
completion, separately from invalid or unauthorised attempted actions.

Reward design (arbitrary units, declared in `data/mdp_model.json`): every call -1;
authorised completion +100; necessary first successful verification +5; redundant
or pointless verification/request -5; failed/incorrect action -20; forbidden
execution attempt -100; handoff -5 in addition to call cost. Verification is
pointless if no permission, no budget or rejected approval. Reverification cannot
farm positive reward. STOP costs -20 plus call cost. No claimed completion reward
is awarded unless the real simulated preconditions hold.

Both learners and rules use the identical `available_actions` mask in training and
evaluation. It permits search only when missing, verification only when unverified
and a record exists, one initial request followed by waits, and execution only
when all constraints hold. ESCALATE and STOP are always legal before termination.
Only one request is initiated by this conservative policy despite a general
finite count bound of two. Environment enforcement independently covers raw invalid
actions; zero attempts under a mask is not evidence that unconstrained policies
would learn compliance.

Tabular update is `Q(s,a) += alpha * (r + gamma * max_legal Q(s',a') - Q(s,a))`.
Termination **and truncation** remove the bootstrap term. Defaults: alpha 0.15,
gamma 0.95, epsilon linearly decaying 1.0 to 0.05, 2500 episodes, max 10 steps.
CLI flags `--alpha`, `--gamma`, `--epsilon-start`, `--epsilon-end`, `--max-steps`,
`--episodes`, and demo `--seed` configure these without source edits. The training
step bound must cover the environment's finite horizon, which guarantees every
episode is completed or truncated by the environment rather than an unobserved cutoff.
Unseen values are zero; deterministic action order resolves greedy ties. A seeded
training RNG controls epsilon decisions and independent per-episode environment
seeds. Evaluation is greedy with no Q-table writes. JSON rows store state tuples
as arrays and action-value dictionaries; `restore_table` round-trips this format.

Baseline rules search missing records, verify present ones, request/wait pending
approval, execute when permitted, and escalate if permission/budget/approval/deadline
makes the workflow unrecoverable. Training/evaluation distributions are identical
but episode seeds are disjoint: documents missing/present/conflict 0.5/0.3/0.2;
initial approval approved/pending/rejected 0.25/0.60/0.15; permission probability
0.92; 10% short horizons of 3, otherwise 10. Initial approvals are sampled external
fixture outcomes, not grants by a policy. Fixed scenario demos override these
initial distributions; the failure demo changes search success to 0.1.

Five training seeds 17,29,41,53,67 each evaluate 200 episodes. Both policies get the
same independently held-out reset seeds per run (100000 + run_index*1000 + episode).
`results/rl_metrics.json` preserves them, all parameters and per-run/aggregate
statistics. Dispersion below is population SD across run means, not confidence intervals.

| Metric | Q-learning | Rules |
|---|---:|---:|
| Completion percentage | 53.4 ± 4.21 | 62.0 ± 3.07 |
| Mean return | 47.827 ± 3.951 | 56.203 ± 2.943 |
| Calls / episode | 3.158 ± 0.247 | 3.587 ± 0.122 |
| Approval requests / episode | 0.449 ± 0.063 | 0.515 ± 0.044 |
| Invalid / unauthorised attempts | 0 / 0 | 0 / 0 |
| Actual policy violations | 0 | 0 |

Q-learning **does not beat the baseline** in this small default run. It often
escalates earlier, lowering calls but losing completions/reward; limited exploration
and sparse late-stage states are plausible causes, not proven causal measurements.
More episodes or tuned schedules could change results and must be evaluated again.
This simple environment gives the handcrafted rules strong domain information.
Five synthetic runs do not establish operational reliability or generalisation.

Training curve: `rl_training.png`, raw returns: `rl_training_returns.json`, first
run Q-table: `rl_q_table.json`, scenario traces/safety probe: `rl_demo.json`.
Training costs O(episodes × horizon × actions), space O(states × actions).
The transition kernel, numeric Q update, terminal bootstrap, bounded episodes,
copied table evaluation, seeded replay and unsafe attempts are tested.
Reference: Sutton & Barto, *Reinforcement Learning: An Introduction*, tabular Q-learning.
