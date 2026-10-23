# Contributing

Use Python 3.11+, an isolated virtual environment and editable installation from
the repository root. Run `python -m pytest -q`; run a module's demo and experiment
after changing it. For a complete release check use
`python tools/validate_repository.py`. Failures must be fixed before claiming validation.

Keep every AI module independent: no imports/calls/output dependencies across
search, csp, uncertainty, planning, or rl. Shared static JSON and file-only IO are
permitted. Do not add an orchestrator, GenAI component, frontend, service, live data
or real credentials for this requested deliverable.

Use readable core algorithms, public type annotations, clear fixture IDs, seeded
RNGs and explicit mathematical assumptions. Preserve permission-before-retrieval,
normative role checks and external approval provenance. A high posterior, plan or
Q-value is not authority. Test invalid attempts as well as masked legal policies.
Do not weaken independent CSP/plan verifiers to make failing tests pass.

`python tools/generate_data.py` reproduces the base/scenario tables. Scenario
replacement is whole-table only. Update the data dictionary and relevance labels
when modifying fixtures. Generated results must come from executed scripts; record
seed/episode changes and document baseline wins as accurately as learner wins.
Avoid brittle assertions on runtime or image bytes. Keep small reports, curves and
Q-tables; large training artifacts belong under ignored `results/large/`.

Cite borrowed code and methods, keep dependencies constrained, and record genuine
student contributions in `docs/contributions.md`. Source/model references are in
README and module write-ups. A synthetic experiment is not a production claim.
