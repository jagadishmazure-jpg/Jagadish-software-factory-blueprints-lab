# Software Factory Blueprints Lab — Stages, Transitions, Nested Stages

By Aventure Cloud. Fictional, offline, standard-library-only Python lab.
NorthHarvest is a fictional company used for learning examples.

## What it proves
- A blueprint is a map: stages are places, transitions are the only allowed roads.
- Invalid transitions (skipping stages, unknown targets) are **rejected** and state is unchanged.
- Nested stages: a parent stage cannot be left until required children complete.
- Guards: a transition can require evidence (for example `design_approved`, `tests_passed`).
- Every move is recorded in an audit history.

## Run
```bash
python3 demo.py
python3 -m unittest discover -s tests -v
python3 eval_gate.py
```
No network, no cloud account, no external packages. Deployment shape (shown, not run)
is described in `knowledge/notes.md`.
