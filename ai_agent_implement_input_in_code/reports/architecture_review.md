# Architecture and critical review

## Boundary and flow
`InputProcessor.process()` in `core.py` is the trust boundary. It accepts a mapping, applies application-level role/scope authorization, payload and request limits, required-field/type checks, locale checks, hostile-marker screening, then Unicode/whitespace normalization and typed `CaseInput` construction. No model, network, or protected tool is called.

## Invariants
1. No input reaches downstream reasoning before validation and normalization.
2. A rejected input never produces a `CaseInput` and never triggers a protected operation.
3. Generated/claimed content is not evidence; evidence is independently created by the boundary and records only metadata.
4. Evidence must carry a correlation ID and evidence ID.
5. Terminal states cannot transition back to active states.

## Proposal vs verified result
A user request or extracted field is an untrusted proposal. A `CaseInput` is a verified result only with respect to this deterministic schema/policy boundary; it is not proof that the customer's claim is true.

## Failure modes and ownership
- Missing fields: unresolved; caller requests exact missing data.
- Invalid types / hostile text / unsupported locale / oversize: blocked; input boundary owns rejection.
- Unauthorized role or scope: blocked; application policy owns denial.
- Serialization or unexpected runtime failure: failed at the CLI/process boundary; operator reviews redacted evidence.
- Duplicate/replay: duplicate case IDs are rejected within the processor lifetime; durable protection across restarts requires an external idempotency store. Optional `issued_at` is rejected if stale.

## Threat and safety analysis
- Authorization is enforced in Python, not in a prompt.
- Limits bound payload bytes, request characters, steps, retries and cost units (deterministic flow uses at most 3 steps, 0 retries and 1 abstract cost unit).
- Evidence omits raw request, customer details, and secrets.
- Prompt-injection markers are rejected before any reasoning stage. This deterministic marker list is not a semantic detector and can miss novel or obfuscated attacks.
- The layer creates a typed case only; it does not authorize refunds, replacements, account changes, or any other consequential action.

## Tempting unsafe design and improvement
Unsafe design: use `str(value)` to coerce arbitrary objects into request text, and log the full payload for debugging. This can silently reinterpret hostile objects and leak personal data. The implementation instead requires strings, normalizes them with NFKC, and emits metadata-only evidence. Regression test: Unicode compatibility/whitespace normalization.

## Evidence sufficiency
Sufficient for this assessment: deterministic test results, a trace with correlation/evidence IDs, policy counters, and a test matrix. Not sufficient: model-generated claims, a success message without tests, or a trace that repeats the raw request.

## Assumptions, limitations, residual risk
Synthetic data only. Role/scope values are supplied by a trusted caller; production identity must come from authenticated middleware. No durable replay store, semantic injection classifier, timeout cancellation, live provider, or external action exists. These are intentionally out of scope and must not be inferred from passing tests.
