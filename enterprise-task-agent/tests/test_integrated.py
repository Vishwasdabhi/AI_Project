import pytest
from enterprise_agent.workflow import run_case, tickets, search


@pytest.mark.parametrize("case,count", [("onboarding", 7), ("account_recovery", 3)])
def test_normal_task_handoffs_and_execution(case, count):
    run = run_case(case)
    assert run["status"] == "COMPLETED" and len(run["events"]) == count
    assert run["handoffs"][-1]["agent"] == "Management"
    assert all(e["message"] for e in run["events"])
    assert run["events"][-1]["received"]
    for event in run["events"]:
        assert run["schedule"]["assignment"][event["id"]] == (event["actor"], event["start"])
    assert run["execution"]["trace"][-1]["action"] == "EXECUTE_IT_TASK"
    assert run["execution"]["trace"][-1]["before"]["verified"]
    assert run["execution"]["trace"][-1]["before"]["approval_status"] == "approved"


@pytest.mark.parametrize("scenario,expected", [
    ("missing_records", "NEEDS_VERIFICATION"), ("approval_pending", "BLOCKED_BY_EXTERNAL_APPROVAL"),
    ("approval_rejected", "BLOCKED_BY_EXTERNAL_APPROVAL"), ("impossible_deadline", "UNSAT"),
    ("unavailable_staff", "UNSAT"), ("insufficient_budget", "UNSAT"), ("restricted_access", "NEEDS_VERIFICATION")])
def test_preflight_prevents_all_execution(scenario, expected):
    r = run_case(scenario=scenario, narration=False)
    assert r["status"] == expected and r["events"] == [] and "execution" not in r


@pytest.mark.parametrize("case", ["onboarding", "account_recovery"])
def test_fallback_and_staff_reassignment(case):
    r = run_case(case, "workflow_failure", narration=False)
    assert r["status"] == "COMPLETED" and "primary" in r["replans"][0]["failure"]
    assert any("fallback" in e["name"] for e in r["events"])
    r = run_case(case, "staff_change", narration=False)
    assert r["status"] == "COMPLETED" and r["schedule"]["assignment"] != r["previous_schedule"]["assignment"]
    assert run_case(case, "deadline_change", narration=False)["status"] == "UNSAT"


def test_external_decision_is_scoped_to_one_simulation():
    for decision, expected in [("approved", "COMPLETED"), ("rejected", "BLOCKED_BY_EXTERNAL_APPROVAL")]:
        r = run_case(scenario="approval_pending", external_decision=decision, narration=False)
        assert r["status"] == expected and r["approval_event"]["approver"] == "EMP-001"
    assert run_case(scenario="approval_pending", narration=False)["status"] == "BLOCKED_BY_EXTERNAL_APPROVAL"
    with pytest.raises(ValueError):
        run_case(external_decision="approved")


def test_benchmark_retrieval_does_not_disclose_tickets_to_other_roles():
    assert len(tickets()) == 163
    assert search("email account ticket 900", "IT_ADMIN")["matches"][0]["id"] == "EB-900"
    assert all(not r["id"].startswith("EB-") for r in search("email account ticket 900", "EMPLOYEE")["matches"])
    r = run_case("account_recovery", "conflicting_records", narration=False)
    assert r["status"] == "NEEDS_VERIFICATION" and r["events"] == []

