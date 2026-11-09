"""Integrated local case simulation. Each request starts from immutable fixture inputs."""
from dataclasses import asdict, replace
from functools import lru_cache
import re

from .io import ROOT, load_data, read_json
from .search.document_search import retrieve
from .search.graph_search import Directory
from .uncertainty.bayesian import infer
from .csp.model import Problem, validate_solution
from .csp.solver import solve
from .planning.model import Action, PlanningProblem
from .planning.planner import plan, replay
from .rl.environment import WorkflowEnv, Action as Tool
from .rl.baseline import rule_policy
from .rl.q_learning import train, TrainingConfig, greedy
from .agents import handoff, report

SCENARIOS = ("normal", "missing_records", "conflicting_records", "approval_pending",
             "approval_rejected", "unavailable_staff", "impossible_deadline",
             "insufficient_budget", "restricted_access", "workflow_failure", "staff_change", "deadline_change")
WORKFLOWS = ("onboarding", "account_recovery")


@lru_cache(maxsize=1)
def tickets() -> list[dict]:
    records = read_json(ROOT / "data/enterprisebench/it_tickets.json")
    return [dict(id=f"EB-{r['id']}", title=f"IT ticket {r['id']}", body=r["Issue"],
                 allowed_roles=["IT_MANAGER", "IT_ADMIN"], origin_id=f"EB-{r['id']}",
                 timestamp=r["assigned_date"]) for r in records]


def search(query: str, role: str, method: str = "tfidf", graph: str = "bfs") -> dict:
    d = load_data()
    roles = set(d["policies"]["role_permissions"])
    directory = Directory(d["employees"], roles, d["policies"]["graph_links"])
    return dict(matches=retrieve(d["documents"] + tickets(), query, role, roles, method),
                directory=asdict(directory.find("EMP-014", role="HR_MANAGER", requester_role=role, algorithm=graph)))


@lru_cache(maxsize=1)
def learned_policy():
    model = read_json(ROOT / "data/mdp_model.json")
    env = WorkflowEnv.from_data(load_data(), model, distribution=True)
    return train(env, TrainingConfig())[0]


def recovery_case(data: dict, scenario: str) -> None:
    """Coursework extension for published ticket 900, with explicit local recovery policy."""
    policy = data["policies"]
    policy["required_approvers"]["recovery"] = "DIRECTOR"
    policy["approval_actions"]["recover_account"] = "recovery"
    for role in ("IT_ADMIN", "IT_MANAGER"):
        policy["role_permissions"][role].append("recover_account")
    for employee in data["employees"]:
        if employee["role"] in ("IT_ADMIN", "IT_MANAGER"):
            employee["permissions"].append("recover_account")
    status = {"approval_rejected": "rejected", "approval_pending": "pending"}.get(scenario, "approved")
    data["approvals"]["recovery"] = dict(status=status, required_approver_role="DIRECTOR",
        approver_id="EMP-001" if status == "approved" else None, source="external_fixture")
    tasks = []
    for tid, name, dept, role, permission, pred, key in [
        ("TRIAGE", "Verify ticket", "IT", "IT_ADMIN", "provision_standard_account", [], None),
        ("RECOVER", "Restore standard account", "IT", "IT_ADMIN", "recover_account", ["TRIAGE"], "recovery"),
        ("CLOSE", "Record service closure", "Administration", "ADMIN_OFFICER", "create_admin_record", ["RECOVER"], None)]:
        tasks.append(dict(id=tid, name=name, department=dept, eligible_roles=[role], required_permission=permission,
                          predecessors=pred, approval_key=key, duration_slots=1, cost=0,
                          deadline_slot=1 if scenario == "impossible_deadline" else 8))
    data["tasks"] = tasks


def verify_claim(data, case, role, scenario):
    model = read_json(ROOT / "data/evidence_model.json")
    roles = set(data["policies"]["role_permissions"])
    if case == "onboarding":
        docs = [d for d in data["documents"] if scenario != "missing_records" or d["id"] not in {"DOC-006", "DOC-007"}]
        hits = retrieve(docs, "joining date slot EMP 017", role, roles, limit=22)
        visible = {h["id"] for h in hits}
        evidence = []
        for d in data["documents"]:
            if d["id"] in visible & {"DOC-006", "DOC-007"}:
                finding = re.search(r"slot (\d+)", d["body"])
                if finding and (scenario == "conflicting_records" or d["id"] == "DOC-006"):
                    evidence.append(dict(value="slot_" + finding[1], origin_id=d["origin_id"],
                        timestamp=d["timestamp"], source_class="official" if d["id"] == "DOC-006" else "email"))
        priors = model["hypotheses"]
    else:
        docs = [d for d in tickets() if scenario != "missing_records" or d["id"] != "EB-900"]
        hits = retrieve(docs, "ticket 900 email account", role, roles, limit=3)
        priors = {"account_issue": .5, "other": .5}
        evidence = []
        # This historical case is replayed at the ticket date.
        record = next(d for d in tickets() if d["id"] == "EB-900")
        if any(h["id"] == record["id"] for h in hits):
            model = dict(model, as_of=record["timestamp"], accept_threshold=.80)
            value = "account_issue" if "email account" in record["body"].lower() else "other"
            evidence.append(dict(value=value, origin_id=record["id"], timestamp=record["timestamp"], source_class="ticket"))
            if scenario == "conflicting_records":
                evidence.append(dict(evidence[0], origin_id="LOCAL-COUNTERREPORT", value="other"))
    if scenario == "missing_records":
        evidence = []
    return hits, infer(priors, evidence, model)


def bind_plan(data, allocation, route_task):
    facts = {"primary_route", "fallback_route"}
    for employee in data["employees"]:
        for p in set(employee["permissions"]) & set(data["policies"]["role_permissions"][employee["role"]]):
            facts.add(f"permission:{employee['id']}:{p}")
    actions, task_ids = [], {}
    for task in data["tasks"]:
        tid = task["id"]
        actor, _ = allocation[tid]
        required = {f"done:{p}" for p in task["predecessors"]}
        key = task.get("approval_key")
        if key:  # CSP has independently validated the entire assignment and external approver.
            facts.add("approval:" + key)
        variants = ("primary", "fallback") if tid == route_task else ("",)
        for route in variants:
            name = task["name"] + (f" ({route})" if route else "")
            pre = required | ({route + "_route"} if route else set())
            actions.append(Action(name, frozenset(pre), frozenset({"done:" + tid}),
                cost=3 if route == "fallback" else 1, resources=frozenset({actor}), actor_id=actor,
                required_permission=task["required_permission"], approval_key=key))
            task_ids[name] = tid
    goal = frozenset("done:" + t["id"] for t in data["tasks"])
    return PlanningProblem(frozenset(facts), tuple(actions), goal), task_ids


def tool_execution(data, task, actor, state, policy, seed, verified):
    """The critical planner action is committed only on successful MDP execution."""
    model = read_json(ROOT / "data/mdp_model.json")
    model["search_success"] = data["scenario"].get("rl_search_success", model["search_success"])
    permission = f"permission:{actor}:{task['required_permission']}" in state and data["scenario"].get("rl_permission", True)
    key = task["approval_key"]
    env = WorkflowEnv(model, permission=permission, approval="approved" if "approval:" + key in state else "pending",
                      distribution=False, budget_available=sum(t["cost"] for t in data["tasks"]) <= data["policies"]["maximum_budget"])
    initial = env.reset(seed)
    # The upstream identity check supplies the record. IT must verify that record
    # in its own tool context before operating on the protected resource.
    env.state = replace(initial, document_status="present" if verified else "missing")
    trace = []
    while True:
        before = env.state
        action = rule_policy(before) if policy == "rules" else greedy(learned_policy(), before)
        after, reward, ended, truncated, info = env.step(action)
        trace.append(dict(action=action.value, before=asdict(before), after=asdict(after), reward=reward, event=info["event"]))
        if ended or truncated:
            return dict(completed=after.account_created, trace=trace, policy=policy, actor=actor)


def run_case(case="onboarding", scenario="normal", policy="q_learning", seed=7, narration=True, improved=True,
             external_decision=None):
    if case not in WORKFLOWS or scenario not in SCENARIOS or policy not in ("rules", "q_learning"):
        raise ValueError("Unknown workflow, scenario or policy")
    data = load_data(scenario="normal" if scenario in ("staff_change", "deadline_change") else scenario)
    ticket = case == "account_recovery"
    if ticket:
        recovery_case(data, scenario)
    role = "IT_ADMIN" if ticket else "HR_MANAGER"
    if scenario == "restricted_access":
        role = "EMPLOYEE"
    out = dict(workflow=case, scenario=scenario, events=[], role=role, plan=[], replans=[], seed=seed)
    if external_decision:
        if scenario != "approval_pending" or external_decision not in ("approved", "rejected"):
            raise ValueError("External decisions apply only to the pending approval scenario")
        key = "recovery" if ticket else "equipment"
        data["approvals"][key].update(status=external_decision, approver_id="EMP-001")
        out["approval_event"] = dict(key=key, approver="EMP-001", decision=external_decision,
                                     source="simulated external director")
    def finish(status, reason):
        out.update(status=status, reason=reason)
        if narration:
            out["handoffs"] = report(out)
        return out
    hits, belief = verify_claim(data, case, role, scenario)
    directory = Directory(data["employees"], set(data["policies"]["role_permissions"]), data["policies"]["graph_links"])
    path = directory.find("EMP-014", role="IT_MANAGER" if ticket else "HR_MANAGER", requester_role=role)
    out["search"] = dict(matches=hits[:3], directory=asdict(path))
    out["evidence"] = belief
    if belief["decision"] != "ACCEPT_EVIDENCE" or (ticket and belief["candidate_value"] != "account_issue"):
        reviewer = path.path[-1] if path.path else "an authorised reviewer"
        return finish("NEEDS_VERIFICATION", f"Route the evidence to {reviewer} for verification.")
    problem = Problem.from_data(data)
    solution = solve(problem, improved)
    out["schedule"] = asdict(solution)
    if solution.status != "SAT":
        return finish(solution.status, " ".join(solution.reasons))
    if validate_solution(problem, solution.assignment):
        raise RuntimeError("Schedule failed verification")
    route = "RECOVER" if ticket else "T-IT-01"
    critical = "RECOVER" if ticket else "T-IT-02"
    domain, ids = bind_plan(data, solution.assignment, route)
    state = domain.initial
    tasks = {t["id"]: t for t in data["tasks"]}
    def remaining(current):
        result = plan(replace(domain, initial=current))
        if result.status != "SOLVED":
            return None
        # Execute in finish-slot order, preserving solver order for ties.
        ordered = tuple(sorted(result.actions, key=lambda a:
            solution.assignment[ids[a.name]][1] + tasks[ids[a.name]]["duration_slots"]))
        replay(current, ordered, domain.goal)
        return list(ordered)
    actions = remaining(state)
    out["plan"] = [a.name for a in actions or []]
    if scenario in ("staff_change", "deadline_change"):
        # An external update arrives after planning and before the first action.
        old_schedule = out["schedule"]
        if scenario == "staff_change":
            lost_actor = solution.assignment[route][0]
            next(e for e in data["employees"] if e["id"] == lost_actor)["availability_slots"] = []
            change = f"{lost_actor} became unavailable."
        else:
            tasks[route]["deadline_slot"] = 1
            change = f"{route} must now finish by slot 1."
        solution = solve(Problem.from_data(data), improved)
        out["schedule"] = asdict(solution)
        out["previous_schedule"] = old_schedule
        if solution.status != "SAT":
            out["replans"].append(dict(failure=change, revised=[]))
            return finish(solution.status, change + " " + " ".join(solution.reasons))
        domain, ids = bind_plan(data, solution.assignment, route)
        state = domain.initial
        actions = remaining(state)
        out["replans"].append(dict(failure=change, revised=[a.name for a in actions or []]))
    while actions:
        action = actions.pop(0)
        tid = ids[action.name]
        task = tasks[tid]
        actor, start = solution.assignment[tid]
        if scenario == "workflow_failure" and tid == route and "primary_route" in action.preconditions:
            state = state - {"primary_route"}
            actions = remaining(state)
            out["replans"].append(dict(failure=action.name, revised=[a.name for a in actions or []]))
            continue
        if tid == critical:
            verified = ("done:TRIAGE" if ticket else "done:T-HR-01") in state
            out["execution"] = tool_execution(data, task, actor, state, policy, seed, verified)
            if not out["execution"]["completed"]:
                return finish("ESCALATED", "IT handed the case to a human before changing the protected resource.")
        state = action.apply(state)
        out["events"].append(dict(id=tid, name=action.name, actor=actor, department=task["department"],
                                  start=start, finish=start + task["duration_slots"]))
        if narration:
            event = out["events"][-1]
            received = [e["message"] for e in out["events"][:-1] if e["id"] in task["predecessors"]]
            event["received"] = received
            event["message"] = handoff(task["department"], [
                f"{actor} completed {action.name} at slot {event['finish']}.",
                f"{action.name} finished at slot {event['finish']} under {actor}."
            ], received)
    if not domain.goal <= state:
        return finish("NO_PLAN", "The available routes cannot reach the case goal.")
    return finish("COMPLETED", f"All {len(tasks)} scheduled tasks completed in the simulation.")

