#!/usr/bin/env python3
"""Validate git commit messages.

Ensures commit messages:
1. Have a subject line of 72 characters or fewer
2. Contain an 'Assisted-by:' trailer in the format 'Assisted-by: Tool (Model)'
3. Do NOT use 'Co-Authored-By:' for Vibe/Mistral

Reads a Vibe pre_tool hook payload from stdin. Exits 0 with no output to
allow the tool call, or prints a JSON deny response to block it.
"""

import json
import re
import sys

# This hook only runs inside Vibe, so the only AI tool worth detecting
# in Co-Authored-By trailers is Vibe itself (and Mistral, its maker).
AI_PATTERNS = [
    r"[Vv]ibe",
    r"[Mm]istral",
]


def extract_commit_messages(command: str) -> list[str]:
    """Extract commit messages from each git commit/merge subcommand.

    Splits chained commands (&&, ||, ;) and extracts -m flags from each
    git commit or git merge subcommand independently. Returns a list of
    messages, one per commit/merge subcommand found.

    Handles:
    - git commit -m "message"
    - git commit -m "title" -m "body"
    - git commit -m "$(cat <<'EOF' ... EOF)"  (heredoc)
    - git merge --no-ff branch -m "message"
    """
    all_messages = []

    # Split into subcommands by chaining operators
    subcommands = re.split(r"\s*(?:&&|\|\||;)\s*", command)

    for subcmd in subcommands:
        # Only process subcommands that are git commit or git merge
        if not re.search(r"\bgit\s+(commit|merge)\b", subcmd):
            continue

        messages = []

        # Heredoc style: -m "$(cat <<'EOF' ... EOF)"
        heredoc_pattern = r'-m\s+"\$\(cat\s+<<[\'"]?(\w+)[\'"]?\s*\n(.*?)\n\1\s*\n?\)"'
        for match in re.finditer(heredoc_pattern, subcmd, re.DOTALL):
            messages.append(match.group(2))

        # Simple -m "..." or -m '...'
        simple_pattern = r"-m\s+(?:\"([^\"]*)\"|'([^']*)')"
        for match in re.finditer(simple_pattern, subcmd):
            msg = match.group(1) or match.group(2)
            # Skip command substitutions (already handled by heredoc pattern)
            if msg.startswith("$("):
                continue
            messages.append(msg)

        if messages:
            all_messages.append("\n\n".join(messages))

    return all_messages


def validate_subject(message: str) -> tuple[bool, str]:
    """Validate the subject line (first line) of the commit message.

    Returns (is_valid, error_message).
    """
    if not message:
        return True, ""

    subject = message.split("\n")[0].strip()
    if len(subject) > 72:
        return False, (
            f"Subject line is {len(subject)} characters (max 72). "
            f"Shorten it: '{subject}'"
        )

    return True, ""


def validate_trailers(message: str) -> tuple[bool, str]:
    """Validate commit message trailers.

    Returns (is_valid, error_message).
    """
    if not message:
        return True, ""

    # Check for Co-Authored-By with AI tool references
    co_authored_pattern = r"Co-Authored-By:.*(?:" + "|".join(AI_PATTERNS) + r")"
    if re.search(co_authored_pattern, message):
        return False, (
            "Do not use 'Co-Authored-By' for AI tools. "
            "Use 'Assisted-by: Tool (Model)' instead."
        )

    # Check for Assisted-by trailer with correct format: Assisted-by: Tool (Model)
    assisted_by_pattern = r"Assisted-by:\s+[^\s(]+\s*\([^)]+\)"
    if not re.search(assisted_by_pattern, message):
        if re.search(r"Assisted-by:", message):
            return False, (
                "Assisted-by trailer format is incorrect. "
                "Use: Assisted-by: Tool (Model)"
            )
        return False, (
            "Commit message must include an 'Assisted-by:' trailer "
            "(e.g., 'Assisted-by: Vibe (Mistral 5 Flash)')."
        )

    return True, ""


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})

    # Only check bash and process_start
    if tool_name not in ("file_system.bash", "process.start"):
        sys.exit(0)

    command = tool_input.get("command", "")
    if not command:
        sys.exit(0)

    # Check if this is a git commit or merge command
    if not re.search(r"\bgit\s+(commit|merge)\b", command):
        sys.exit(0)

    # Skip dry-run and help
    if re.search(r"--dry-run|--help|-h\b", command):
        sys.exit(0)

    messages = extract_commit_messages(command)

    # If we can't extract any messages (e.g., -F file, interactive editor,
    # --amend without -m), we can't validate — let it through.
    if not messages:
        sys.exit(0)

    # Validate each commit/merge message independently
    for message in messages:
        # Check subject line length first
        subject_ok, subject_error = validate_subject(message)
        if not subject_ok:
            response = {"decision": "deny", "reason": subject_error}
            print(json.dumps(response))
            sys.exit(0)

        # Then check trailers
        is_valid, error = validate_trailers(message)
        if not is_valid:
            response = {"decision": "deny", "reason": error}
            print(json.dumps(response))
            sys.exit(0)

    sys.exit(0)


if __name__ == "__main__":
    main()
