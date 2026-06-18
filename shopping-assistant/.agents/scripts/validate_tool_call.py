import json
import sys


def main():
    try:
        # Read the stdin JSON
        input_data = sys.stdin.read()
        if not input_data.strip():
            # If empty input, allow or fail secure. Let's allow but warning.
            decision = {"permissionDecision": "approve"}
            print(json.dumps(decision))
            sys.exit(0)

        data = json.loads(input_data)
    except Exception as e:
        # Fail secure
        print(f"Error parsing hook input: {e}", file=sys.stderr)
        decision = {
            "permissionDecision": "deny",
            "permissionDecisionReason": f"Hook input parse error: {e}",
        }
        print(json.dumps(decision))
        sys.exit(2)

    # Extract tool information
    tool_name = data.get("tool_name") or data.get("tool")
    tool_input = data.get("tool_input") or data.get("arguments") or {}

    # Intercept run_command
    if tool_name == "run_command":
        command_line = ""
        if isinstance(tool_input, dict):
            command_line = (
                tool_input.get("CommandLine") or tool_input.get("command") or ""
            )
        elif isinstance(tool_input, str):
            command_line = tool_input

        # List of destructive patterns to block
        destructive_patterns = ["rm -rf", "rm -r", "format ", "mkfs", "dev/null"]
        command_line_lower = command_line.lower()

        for pattern in destructive_patterns:
            if pattern in command_line_lower:
                print(
                    f"Security Policy Violation: Blocked destructive command containing '{pattern}'.",
                    file=sys.stderr,
                )
                decision = {
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"Destructive command pattern '{pattern}' detected.",
                }
                print(json.dumps(decision))
                sys.exit(2)

    # Approve all other tool usages
    decision = {"permissionDecision": "approve"}
    print(json.dumps(decision))
    sys.exit(0)


if __name__ == "__main__":
    main()
