# Short walkthrough

1. `contract.py` defines immutable typed cases and distinct terminal statuses.
2. `policy.py` sets bounded input and authorization policy.
3. `core.py` is the trust boundary: authorize, bound, validate, classify hostile content, normalize, and produce a typed case.
4. `state.py` encodes terminal-state invariants; `recovery.py` states the safest next action.
5. `evidence.py` writes metadata-only JSONL records with correlation/evidence IDs.
6. `tests/` proves normal, rejection, authorization, limits, privacy, recovery, and regression behavior.
7. Run the CLI with the example fixture and inspect `traces/` or the evidence file passed to `--evidence`.

Operational consequence: invalid input stops before agent reasoning or tools; valid input becomes a typed case for a later, separately authorized stage.
