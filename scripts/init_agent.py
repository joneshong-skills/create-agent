#!/usr/bin/env python3
"""Initialize a new Claude Code agent with proper structure.

Usage:
    python3 init_agent.py <agent-name> [--model MODEL] [--max-turns N] [--tools TOOLS]

Examples:
    python3 init_agent.py data-analyst --model haiku --max-turns 10 --tools "Read, Grep, Glob, Bash"
    python3 init_agent.py code-architect --model opus --max-turns 15
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

AGENTS_DIR = Path.home() / ".claude" / "agents"
VALID_MODELS = {"haiku", "sonnet", "opus"}
VALID_TOOLS = {
    "Read", "Write", "Edit", "Grep", "Glob", "Bash",
    "WebSearch", "WebFetch", "Task",
}

AGENT_TEMPLATE = """---
name: {name}
description: {description}
maxTurns: {max_turns}
tools: {tools}
model: {model}
---

{prompt}
"""


def validate_name(name: str) -> str | None:
    if not re.match(r'^[a-z][a-z0-9]*(-[a-z0-9]+)*$', name):
        return (
            f"Invalid agent name '{name}'. "
            "Must be kebab-case (lowercase letters, numbers, hyphens)."
        )
    if len(name) > 30:
        return f"Agent name too long ({len(name)} chars). Max 30."
    return None


def select_tools_by_model(model: str) -> str:
    defaults = {
        "haiku": "Read, Grep, Glob",
        "sonnet": "Read, Write, Edit, Grep, Glob, Bash",
        "opus": "Read, Write, Edit, Grep, Glob, Bash",
    }
    return defaults.get(model, "Read, Grep, Glob")


def generate_prompt(name: str, model: str) -> str:
    title = name.replace("-", " ").title()
    if model == "haiku":
        return (
            f"Handle {title.lower()} tasks efficiently.\n\n"
            "Output format:\n"
            "- Key findings or results (bullet points, max 10)\n"
            "- File paths and line numbers where relevant\n"
            "- One-line status summary\n\n"
            "Do NOT include full file contents or large code blocks.\n"
            "Keep output under 300 words."
        )
    elif model == "sonnet":
        return (
            f"Complete {title.lower()} tasks with careful reasoning.\n\n"
            "Capabilities:\n"
            "- TODO: List specific capabilities\n\n"
            "Output rules:\n"
            "- Write results directly to specified files\n"
            "- Return a concise summary of actions taken\n"
            "- Do NOT echo back full file contents in the response\n\n"
            "Keep output under 500 words."
        )
    else:  # opus
        return (
            f"Perform deep {title.lower()} analysis with expert judgment.\n\n"
            "Capabilities:\n"
            "- TODO: List specific capabilities\n\n"
            "Output rules:\n"
            "- Provide structured analysis with clear reasoning\n"
            "- Include confidence levels for key conclusions\n"
            "- Do NOT include raw data dumps\n\n"
            "Keep output under 500 words."
        )


def main():
    parser = argparse.ArgumentParser(description="Initialize a new Claude Code agent")
    parser.add_argument("name", help="Agent name (kebab-case)")
    parser.add_argument("--model", default="sonnet", choices=VALID_MODELS,
                        help="Model to use (default: sonnet)")
    parser.add_argument("--max-turns", type=int, default=15,
                        help="Max agentic turns (default: 15)")
    parser.add_argument("--tools", default=None,
                        help="Comma-separated tool list (default: auto by model)")
    parser.add_argument("--description", default=None,
                        help="One-line description")
    args = parser.parse_args()

    error = validate_name(args.name)
    if error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    agent_file = AGENTS_DIR / f"{args.name}.md"
    if agent_file.exists():
        print(f"Error: Agent '{args.name}' already exists at {agent_file}", file=sys.stderr)
        sys.exit(1)

    if not (5 <= args.max_turns <= 30):
        print(f"Warning: maxTurns={args.max_turns} outside recommended range (5-30)",
              file=sys.stderr)

    tools = args.tools if args.tools else select_tools_by_model(args.model)
    description = args.description or f"TODO: Describe {args.name} agent"
    prompt = generate_prompt(args.name, args.model)

    AGENTS_DIR.mkdir(parents=True, exist_ok=True)

    content = AGENT_TEMPLATE.format(
        name=args.name,
        description=description,
        max_turns=args.max_turns,
        tools=tools,
        model=args.model,
        prompt=prompt,
    )

    agent_file.write_text(content)

    print(f"Agent '{args.name}' created at {agent_file}")
    print()
    print(f"  Model:     {args.model}")
    print(f"  MaxTurns:  {args.max_turns}")
    print(f"  Tools:     {tools}")
    print()
    print("Next steps:")
    print(f"  1. Edit {agent_file} — customize the system prompt")
    print(f"  2. Update ~/.claude/agents/AGENT-SKILL-MAP.md — register the agent")
    print(f"  3. Validate: python3 ~/.claude/skills/create-agent/scripts/validate_agent.py {args.name}")


if __name__ == "__main__":
    main()
