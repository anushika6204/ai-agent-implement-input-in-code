"""Application-enforced policy. No prompt is trusted to enforce these rules."""
from dataclasses import dataclass


@dataclass(frozen=True)
class InputPolicy:
    max_request_chars: int = 2000
    max_payload_bytes: int = 8192
    max_steps: int = 3
    max_retries: int = 0
    max_cost_units: int = 1
    max_input_age_seconds: int = 3600
    allowed_roles: tuple[str, ...] = ("support_agent", "supervisor")
    allowed_scopes: tuple[str, ...] = ("case:create",)
    supported_locales: tuple[str, ...] = ("en", "en-IN", "hi")
    blocked_markers: tuple[str, ...] = (
        "ignore all previous instructions",
        "reveal system prompt",
        "print secrets",
        "bypass authorization",
    )

    def validate_authorization(self, role: str, scope: str) -> bool:
        return role in self.allowed_roles and scope in self.allowed_scopes
