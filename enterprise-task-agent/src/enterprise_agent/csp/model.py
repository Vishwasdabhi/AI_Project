"""Joint (employee, start) domains; all occupied slots use [start, start+duration)."""
from __future__ import annotations

from dataclasses import dataclass

Value = tuple[str, int]
Assignment = dict[str, Value]


@dataclass
class Problem:
    tasks: list[dict]
    employees: list[dict]
    policies: dict
    approvals: dict

    @classmethod
    def from_data(cls, data: dict) -> "Problem":
        problem = cls(*(data[k] for k in ("tasks", "employees", "policies", "approvals")))
        problem.validate_input()
        return problem

    def validate_input(self) -> None:
        tids = {t["id"] for t in self.tasks}
        eids = {e["id"] for e in self.employees}
        if len(tids) != len(self.tasks) or len(eids) != len(self.employees):
            raise ValueError("Duplicate task or employee IDs")
        for task in self.tasks:
            if type(task["duration_slots"]) is not int or task["duration_slots"] <= 0:
                raise ValueError("Duration must be a positive integer working slot count")
            if type(task["deadline_slot"]) is not int or task["deadline_slot"] < 0:
                raise ValueError("Deadline must be a nonnegative integer exclusive end")
            if task["cost"] < 0 or set(task["predecessors"]) - tids:
                raise ValueError("Negative cost or unknown predecessor")
            if not set(task["eligible_roles"]) <= self.policies["role_permissions"].keys():
                raise ValueError("Unknown eligible role")
            normative = self.policies["approval_actions"].get(task.get("required_permission"))
            if normative and task.get("approval_key") not in (None, normative):
                raise ValueError("Task approval key conflicts with normative policy")
        if self.policies["maximum_budget"] < 0:
            raise ValueError("Negative budget")

    def approval_blockers(self) -> list[str]:
        blockers = []
        for task in self.tasks:
            # Normative action mapping cannot be bypassed by omitting a task approval_key.
            key = self.policies["approval_actions"].get(task.get("required_permission")) or task.get("approval_key")
            if key:
                approval = self.approvals.get(key, {})
                required = self.policies["required_approvers"].get(key)
                approver = next((e for e in self.employees if e["id"] == approval.get("approver_id")), {})
                if not (approval.get("status") == "approved" and required is not None
                        and approval.get("required_approver_role") == required
                        and approver.get("role") == required
                        and approval.get("source") == "external_fixture"):
                    blockers.append(f"{task['id']}: external approval {key} is {approval.get('status', 'missing')} or lacks authorised provenance")
        return blockers

    def domains(self) -> dict[str, list[Value]]:
        domains = {}
        for task in self.tasks:
            values = []
            for employee in sorted(self.employees, key=lambda e: e["id"]):
                permission = task.get("required_permission")
                role_permissions = self.policies["role_permissions"].get(employee["role"], [])
                if employee["role"] not in task["eligible_roles"]:
                    continue
                if permission and (permission not in employee["permissions"] or permission not in role_permissions):
                    continue
                available = set(employee["availability_slots"])
                for start in range(task["deadline_slot"] - task["duration_slots"] + 1):
                    if set(range(start, start + task["duration_slots"])) <= available:
                        values.append((employee["id"], start))
            domains[task["id"]] = values
        return domains


def validate_solution(problem: Problem, assignment: Assignment) -> list[str]:
    """Independent full checker; does not trust solver domains/consistency pruning."""
    errors = []
    tasks = {t["id"]: t for t in problem.tasks}
    staff = {e["id"]: e for e in problem.employees}
    if set(assignment) != set(tasks):
        return ["Assignment must include exactly every task"]
    if sum(t["cost"] for t in tasks.values()) > problem.policies["maximum_budget"]:
        errors.append("Budget exceeded")
    # Recheck approval provenance and authority directly, separately from search.
    for tid, task in tasks.items():
        normative = problem.policies["approval_actions"].get(task.get("required_permission"))
        key = normative or task.get("approval_key")
        if normative and task.get("approval_key") not in (None, normative):
            errors.append(f"{tid}: approval key conflicts with normative policy")
        if key:
            a = problem.approvals.get(key, {})
            role = problem.policies["required_approvers"].get(key)
            actor = staff.get(a.get("approver_id"), {})
            if (not role or a.get("status") != "approved" or a.get("source") != "external_fixture"
                    or a.get("required_approver_role") != role or actor.get("role") != role):
                errors.append(f"{tid}: invalid external approval")
        value = assignment[tid]
        if not isinstance(value, (tuple, list)) or len(value) != 2:
            errors.append(f"{tid}: invalid assignment value")
            continue
        eid, start = value
        employee = staff.get(eid)
        if employee is None or type(start) is not int or start < 0:
            errors.append(f"{tid}: unknown staff or invalid start")
            continue
        end = start + task["duration_slots"]
        permission = task.get("required_permission")
        if employee["role"] not in task["eligible_roles"]:
            errors.append(f"{tid}: ineligible role")
        if permission and (permission not in employee["permissions"] or permission not in
                           problem.policies["role_permissions"].get(employee["role"], [])):
            errors.append(f"{tid}: missing permission")
        if not set(range(start, end)) <= set(employee["availability_slots"]):
            errors.append(f"{tid}: unavailable")
        if end > task["deadline_slot"]:
            errors.append(f"{tid}: missed deadline")
    if any("invalid assignment" in error or "invalid start" in error for error in errors):
        return errors
    for tid, task in tasks.items():
        for predecessor in task["predecessors"]:
            if assignment[tid][1] < assignment[predecessor][1] + tasks[predecessor]["duration_slots"]:
                errors.append(f"{tid}: predecessor {predecessor} unfinished")
    ordered = list(tasks)
    for i, left in enumerate(ordered):
        for right in ordered[i + 1:]:
            le, ls = assignment[left]
            re, rs = assignment[right]
            if le == re and ls < rs + tasks[right]["duration_slots"] and rs < ls + tasks[left]["duration_slots"]:
                errors.append(f"{left}/{right}: overlapping employee allocation")
    return errors
