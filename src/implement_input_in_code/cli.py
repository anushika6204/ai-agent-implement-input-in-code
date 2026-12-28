"""Command-line demonstration."""
import argparse
import json
from .core import InputProcessor


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and normalize one support case input.")
    parser.add_argument("payload", help="JSON object or @path to a JSON file")
    parser.add_argument("--evidence", default=None, help="Append redacted JSONL evidence here")
    parser.add_argument("--role", default="support_agent")
    parser.add_argument("--scope", default="case:create")
    args = parser.parse_args()
    raw = open(args.payload[1:], encoding="utf-8").read() if args.payload.startswith("@") else args.payload
    payload = json.loads(raw)
    result = InputProcessor(evidence_path=args.evidence).process(payload, role=args.role, scope=args.scope)
    print(json.dumps(result.to_dict(), indent=2))
    raise SystemExit(0 if result.status.value == "completed" else 2)


if __name__ == "__main__":
    main()
