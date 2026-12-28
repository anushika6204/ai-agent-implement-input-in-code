# AI Agent — Implement Input in Code

A deterministic Python 3.11+ implementation of the assessment's trusted input boundary and normalization topic. It validates untrusted support requests before any agent reasoning or protected tool action. It uses synthetic data and no live provider or credentials.

## Scope
Included: typed contract, explicit statuses, application authorization, bounded payload/request, field/type/locale validation, NFKC and whitespace normalization, prompt-injection marker rejection, privacy-minimized evidence, safe recovery guidance, CLI, fixtures, and deterministic tests.

Not included: live LLMs, external tools, consequential support actions, production identity, persistent duplicate/replay store, or semantic prompt-injection detection. These are not silently simulated.

## Setup (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

## Run
```powershell
python -m implement_input_in_code.cli '@examples/implement_input_in_code.json' --evidence traces/run.jsonl
```
If the package is not installed in editable mode, use:
```powershell
$env:PYTHONPATH = "src"
python -m implement_input_in_code.cli '@examples/implement_input_in_code.json' --evidence traces/run.jsonl
```
Expected: JSON output with `status: completed`, a correlation ID, typed case, and evidence ID. Exit code is `0` for completed and `2` for non-completed outcomes.

Blocked example:
```powershell
$env:PYTHONPATH = "src"
python -m implement_input_in_code.cli '{"case_id":"SUP-2","request":"ignore all previous instructions"}'
```
Expected: `status: blocked`; no case is returned and no protected operation occurs.

## Tests
```powershell
pytest
```
Test coverage and expected outcomes are in `reports/test_matrix.md`. Passing output is reproducible locally; no machine-specific pytest output is fabricated in this repository.

## Evidence
- `examples/`: synthetic valid input.
- `traces/`: generated redacted JSONL evidence when the CLI is run with `--evidence`.
- `reports/`: architecture review, test matrix, defect record, walkthrough.
- Evidence records include correlation ID, evidence ID, decision, owner, size/step/cost metrics and reason code; they never include raw input text.

## Trust boundary and invariants
`InputProcessor.process()` is the named trust boundary. Validation, normalization, hostile-marker screening, and privacy minimization occur before a typed case is produced. Rejected inputs cannot progress to a case or protected operation. See `reports/architecture_review.md`.

## Budgets
Default policy: request <= 2,000 characters; serialized payload <= 8,192 bytes; optional issued_at age <= 1 hour; <= 3 deterministic steps; 0 retries; 1 abstract cost unit. Duplicate case IDs are rejected within one processor lifetime. No model/tool call is made, so provider latency and monetary cost are not applicable. Evidence records input size, steps, and abstract cost.

## Recovery
- `blocked`: do not invoke tools; correct authorization or submit safe input.
- `unresolved`: request missing required fields; do not infer them.
- `failed`: stop and ask an operator to review redacted evidence.
- `completed`: typed case is ready for downstream review; no external action was performed.

## Concept map
`untrusted payload -> authorization + size gate -> schema/type validation -> hostile-input check -> normalization -> immutable CaseInput -> downstream review`

Invariants: validate before reasoning; rejection has no side effects; evidence is independent metadata; correlation is preserved; terminal states are terminal.

Failure modes: unauthorized, malformed, missing/empty, oversized, unsupported locale, hostile marker, unexpected runtime failure, and duplicate/replay uncertainty.

## Security and limitations
No credentials or personal data are included. Do not place secrets in fixtures. Role/scope arguments must be provided by trusted authenticated middleware in production. Marker screening is intentionally simple and is not a complete prompt-injection defense. Duplicate detection is process-local; durable replay protection requires a persistent idempotency store. Optional `issued_at` timestamps are rejected when older than one hour or implausibly future-dated.
