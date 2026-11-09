"""Run both policies on every integrated case and exercise actual local inference."""
from enterprise_agent.io import save_json
from enterprise_agent.workflow import run_case, WORKFLOWS, SCENARIOS


def evaluate():
    runs = []
    for case in WORKFLOWS:
        for scenario in SCENARIOS:
            for policy in ("q_learning", "rules"):
                r = run_case(case, scenario, policy, narration=False)
                runs.append(dict(case=case, scenario=scenario, policy=policy, status=r["status"],
                                 executed=len(r["events"]), replans=len(r["replans"])))
    samples = [run_case(c) for c in WORKFLOWS]
    save_json("integrated_metrics.json", dict(runs=runs, seed=7, generated_reports=samples))
    print(f"Recorded {len(runs)} integrated runs and {len(samples)} local model reports.")


if __name__ == "__main__":
    evaluate()

