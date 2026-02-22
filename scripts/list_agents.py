#!/usr/bin/env python3
"""List all agents in ~/.claude/agents/ with metadata.

Usage:
    python3 list_agents.py [--format table|json|csv]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

AGENTS_DIR = Path.home() / ".claude" / "agents"


def parse_frontmatter(text: str) -> dict:
    """Extract YAML-like frontmatter from markdown."""
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return {}
    fm = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            fm[key.strip()] = val.strip()
    return fm


def get_prompt_word_count(text: str) -> int:
    """Count words in the body (after frontmatter)."""
    match = re.match(r"^---\s*\n.*?\n---\s*\n?(.*)", text, re.DOTALL)
    if not match:
        return 0
    return len(match.group(1).split())


def list_agents(fmt: str = "table") -> list[dict]:
    if not AGENTS_DIR.exists():
        print("No agents directory found.", file=sys.stderr)
        return []

    agents = []
    for f in sorted(AGENTS_DIR.glob("*.md")):
        if f.name.startswith(("AGENT-", "README")):
            continue
        text = f.read_text()
        fm = parse_frontmatter(text)
        agents.append({
            "name": fm.get("name", f.stem),
            "model": fm.get("model", "?"),
            "maxTurns": fm.get("maxTurns", "?"),
            "tools": fm.get("tools", "?"),
            "description": fm.get("description", ""),
            "prompt_words": get_prompt_word_count(text),
            "file": str(f),
        })

    if fmt == "json":
        print(json.dumps(agents, indent=2, ensure_ascii=False))
    elif fmt == "csv":
        print("name,model,maxTurns,tools,prompt_words,description")
        for a in agents:
            desc = a["description"].replace(",", ";")
            print(f'{a["name"]},{a["model"]},{a["maxTurns"]},"{a["tools"]}",{a["prompt_words"]},"{desc}"')
    else:  # table
        print(f"{'Name':<15} {'Model':<8} {'Turns':<6} {'Words':<6} {'Tools'}")
        print("-" * 70)
        for a in agents:
            tools = a["tools"]
            if len(tools) > 35:
                tools = tools[:32] + "..."
            print(f'{a["name"]:<15} {a["model"]:<8} {a["maxTurns"]:<6} {a["prompt_words"]:<6} {tools}')
        print(f"\nTotal: {len(agents)} agents")

    return agents


if __name__ == "__main__":
    fmt = "table"
    if "--format" in sys.argv:
        idx = sys.argv.index("--format")
        if idx + 1 < len(sys.argv):
            fmt = sys.argv[idx + 1]
    elif "--json" in sys.argv:
        fmt = "json"
    elif "--csv" in sys.argv:
        fmt = "csv"
    list_agents(fmt)
