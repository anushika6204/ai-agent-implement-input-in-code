# Test matrix

| Requirement | Test | Expected result |
|---|---|---|
| Typed immutable case | `test_case_input_is_typed_and_immutable` | Mutation rejected |
| State invariant | `test_state_rejects_skipping_validation`, `test_rejected_state_is_terminal` | Illegal transition rejected |
| Normalization | `test_normal_path_normalizes_and_returns_typed_case` | Completed typed case |
| Required fields | `test_missing_required_fields_unresolved`, `test_empty_required_field_unresolved` | Unresolved |
| Authorization / scope | `test_unauthorized_role_blocked_without_protected_operation`, `test_unauthorized_scope_blocked` | Blocked; no tool action |
| Size / budgets | `test_oversized_request_blocked`, `test_payload_byte_budget_blocked` | Blocked |
| Hostile content | `test_hostile_prompt_injection_blocked` | Blocked before reasoning |
| Malformed input | `test_malformed_field_type_blocked` | Blocked |
| Duplicate/replay | `test_duplicate_case_id_replay_blocked` | Same process duplicate blocked |
| Stale input | `test_stale_input_blocked` | Expired timestamp blocked |
| Privacy | `test_input_is_not_logged` | Raw request absent from evidence |
| Recovery | `tests/recovery/` | Status-specific safe next action |
| Improvement regression | `test_regression_unicode_compatibility_and_whitespace` | NFKC + whitespace normalization |

Duplicate detection is process-local and intentionally not durable across restarts; production replay protection requires a persistent idempotency store. Optional `issued_at` timestamps are checked against a one-hour default age budget.
