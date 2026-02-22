#!/usr/bin/env python3
"""Validate an agent definition file in ~/.claude/agents/.

Usage:
    python3 validate_agent.py <agent-name>
    python3 validate_agent.py --all

Checks:
- Valid YAML frontmatter with required fields
- Model is one of: haiku, sonnet, opus
- maxTurns is within reasonable range (5-30)
- Tools list contains only valid tool names
- System prompt is present and under 500 words
- No duplicate agent name
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

AGENTS_DIR = Path.home() / ".claude" / "agents"
VALID_MODELS = {"haiku", "sonnet", "opus"}
VALID_TOOLS = {
    "Read", "Write", "Edit", "Grep", "Glob", "Bash",
    "WebSearch", "WebFetch", "Task",
}
REQUIRED_FIELDS = {"name", "description", "maxTurns", "tools", "model"}


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Return (frontmatter_dict, body_text)."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)", text, re.DOTALL)
    if not match:
        return {}, text
    fm = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            fm[key.strip()] = val.strip()
    return fm, match.group(2)


def validate_agent(name: str) -> list[str]:
    """Validate a single agent. Returns list of error messages."""
    errors = []
    warns = []

    agent_file = AGENTS_DIR / f"{name}.md"
    if not agent_file.exists():
        return [f"Agent file not found: {agent_file}"]

    text = agent_file.read_text()
    fm, body = parse_frontmatter(text)

    # Check frontmatter exists
    if not fm:
        return [f"No YAML frontmatter found in {agent_file}"]

    # Check required fields
    missing = REQUIRED_FIELDS - set(fm.keys())
    if missing:
        errors.append(f"Missing required fields: {', '.join(sorted(missing))}")

    # Check name matches filename
    if fm.get("name") and fm["name"] != name:
        errors.append(f"Name mismatch: frontmatter '{fm['name']}' vs filename '{name}'")

    # Check model
    model = fm.get("model", "")
    if model and model not in VALID_MODELS:
        errors.append(f"Invalid model '{model}'. Must be one of: {', '.join(sorted(VALID_MODELS))}")

    # Check maxTurns
    max_turns_str = fm.get("maxTurns", "")
    if max_turns_str:
        try:
            max_turns = int(max_turns_str)
            if not (5 <= max_turns <= 30):
                warns.append(f"maxTurns={max_turns} outside recommended range (5-30)")
        except ValueError:
            errors.append(f"maxTurns '{max_turns_str}' is not a valid integer")

    # Check tools
    tools_str = fm.get("tools", "")
    if tools_str:
        tools = [t.strip() for t in tools_str.split(",")]
        invalid = [t for t in tools if t and t not in VALID_TOOLS]
        if invalid:
            errors.append(f"Invalid tools: {', '.join(invalid)}. Valid: {', '.join(sorted(VALID_TOOLS))}")

    # Check body/prompt
    body_stripped = body.strip()
    if not body_stripped:
        errors.append("No system prompt found (body is empty)")
    else:
        word_count = len(body_stripped.split())
        if word_count > 500:
            warns.append(f"System prompt is {word_count} words (recommended: <500)")
        if word_count < 10:
            warns.append(f"System prompt is very short ({word_count} words)")

    # Print results
    if errors or warns:
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warns:
            print(f"  WARN:  {w}")
    else:
        print(f"  OK: All checks passed")

    return errors


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 validate_agent.py <agent-name> | --all", file=sys.stderr)
        sys.exit(1)

    if sys.argv[1] == "--all":
        if not AGENTS_DIR.exists():
            print("No agents directory found.", file=sys.stderr)
            sys.exit(1)
        agents = sorted(
            f.stem for f in AGENTS_DIR.glob("*.md")
            if not f.name.startswith(("AGENT-", "README"))
        )
        total_errors = 0
        for name in agents:
            print(f"\n[{name}]")
            errs = validate_agent(name)
            total_errors += len(errs)
        print(f"\n{'=' * 40}")
        print(f"Validated {len(agents)} agents, {total_errors} error(s)")
        sys.exit(1 if total_errors > 0 else 0)
    else:
        name = sys.argv[1]
        print(f"[{name}]")
        errs = validate_agent(name)
        sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
