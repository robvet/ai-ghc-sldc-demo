#!/usr/bin/env python3
"""Copilot CLI preToolUse hook that blocks edits to protected repo paths.

How Copilot CLI hooks work:
- Copilot CLI invokes this script right BEFORE a tool executes (preToolUse).
- The tool call event is passed as JSON on stdin (toolName, toolArgs, cwd, etc.).
- To ALLOW the tool call: exit 0 with no output.
- To DENY the tool call: exit 0 and print {"permissionDecision": "deny", ...} on stdout
  (or exit non-zero). The model receives the reason and nothing is written to disk.
"""

import json
import sys

# Individual files that must never be modified by the agent across any task.
PROTECTED_EXACT = (
    "src/app/main.py",
    "requirements.txt",
    "tests/test_health.py",
)

# Directories whose entire contents are off-limits for modifications.
PROTECTED_PREFIXES = ("config/production/",)

# Tool names that create or mutate files (checked case-insensitively).
# Read-only tools like view/grep/glob are intentionally excluded so the agent
# can still inspect protected files without editing them.
WRITE_TOOLS = {
    "edit",
    "create",
    "write",
    "apply_patch",
    "multiedit",
    "create_file",
    "replace_string_in_file",
}

# Shell tools that could bypass file-edit tools (e.g., `echo ... > file`).
SHELL_TOOLS = {"bash", "powershell", "shell"}

# Safe read-only / verification shell commands allowed even when they mention
# a protected path (e.g., `pytest tests/test_health.py` or `git diff`).
READ_ONLY_SHELL_PREFIXES = (
    "git ",
    "ls ",
    "cat ",
    "head ",
    "tail ",
    "pytest",
    ".venv/bin/pytest",
)


def is_protected(text: str) -> str | None:
    """Return the matched protected path/prefix if `text` references one, else None."""
    # Normalize Windows backslashes so path matching works cross-platform.
    normalized = text.replace("\\", "/")
    for prefix in PROTECTED_PREFIXES:
        if prefix in normalized:
            return prefix
    for exact in PROTECTED_EXACT:
        if normalized.endswith(f"/{exact}") or normalized == exact or exact in normalized:
            return exact
    return None


def parse_args(raw: object) -> dict[str, object]:
    """Normalize tool arguments into a dict.

    Depending on the hook event format, toolArgs may already be a dict or
    a JSON-encoded string. Fall back to {"raw": ...} if it is plain text.
    """
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) else {"raw": raw}
        except json.JSONDecodeError:
            return {"raw": raw}
    return {}


def deny(path: str) -> None:
    """Emit the JSON decision payload that instructs Copilot CLI to block the call."""
    print(json.dumps({
        "permissionDecision": "deny",
        "permissionDecisionReason": f"Blocked by repo guardrail: '{path}' is protected and cannot be modified.",
    }))


def main() -> int:
    # Read the preToolUse event payload sent by Copilot CLI over stdin.
    payload = json.load(sys.stdin)

    # Support both Copilot CLI camelCase (toolName/toolArgs) and
    # Claude-style snake_case (tool_name/tool_input) field names.
    tool_name = str(payload.get("toolName") or payload.get("tool_name") or "").lower()
    args = parse_args(payload.get("toolArgs") or payload.get("tool_input"))

    # 1. File-editing tools: inspect the target file path (or patch text).
    if tool_name in WRITE_TOOLS:
        target = " ".join(str(args.get(k, "")) for k in ("path", "filePath", "file_path", "patch", "raw"))
        matched = is_protected(target)
        if matched:
            deny(matched)

    # 2. Shell tools: prevent bypassing file-edit blocks via shell redirection/scripts,
    #    while still permitting read-only inspection and test runs.
    elif tool_name in SHELL_TOOLS:
        cmd = str(args.get("command") or args.get("cmd") or args.get("raw") or "").strip()
        if not cmd.startswith(READ_ONLY_SHELL_PREFIXES):
            matched = is_protected(cmd)
            if matched:
                deny(matched)

    # Exiting 0 with no stdout output tells Copilot CLI to allow the tool call.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
