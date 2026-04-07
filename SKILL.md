---
name: create-agent
description: >-
  This skill should be used when the user asks to "create an agent", "build an agent",
  "make a specialized agent", "add a new agent", "design an agent profile",
  "建立 agent", "新增 agent", "做一個專家 agent", "特化 agent",
  mentions creating custom agents for Claude Code,
  or discusses agent specialization, agent design, or agent architecture.
version: 0.2.0
tools: Read, Write, Edit, Bash, Glob, Grep, sandbox_execute
argument-hint: "<domain or specialty>"
---

# Create Agent

Design and create specialized Claude Code agents (`~/.claude/agents/*.md`).
Each agent is a role definition that skills can delegate sub-tasks to via the Task tool,
providing context isolation and model-appropriate cost optimization.

## Agent Delegation

This skill runs in the main context (no delegation needed — it creates the agents themselves).

## Core Concepts

### What is an Agent?

An agent is a **role definition file** with YAML frontmatter that controls:
- **model**: Which LLM to use (haiku/sonnet/opus)
- **maxTurns**: How many agentic turns before stopping
- **tools**: Which built-in tools are available
- **System prompt**: Instructions that shape behavior and output format

### Agent vs Skill

| | Agent | Skill |
|---|---|---|
| **What** | WHO does the work (role) | HOW to do the work (procedure) |
| **Lives in** | `~/.claude/agents/*.md` | `~/.claude/skills/*/SKILL.md` |
| **Invoked by** | `Task(subagent_type: <name>)` | `/skill-name` or auto-trigger |
| **Contains** | Role + constraints + output format | Workflow + scripts + references |
| **Reuse** | Many skills share one agent | Each skill is independent |

### Model Selection Guide

| Model | Cost | Best For | Typical maxTurns |
|-------|------|----------|-----------------|
| **haiku** | $ | Mechanical tasks, search, data extraction, simple Bash | 10-15 |
| **sonnet** | $$ | Reasoning, writing, code implementation, design | 15-20 |
| **opus** | $$$$ | Complex architecture, nuanced analysis, critical decisions | 10-15 |

**Decision heuristic:**
- Can a junior dev do it with clear instructions? → **haiku**
- Does it need creative judgment or multi-step reasoning? → **sonnet**
- Is it a high-stakes decision requiring deep analysis? → **opus**

### Tool Selection

Only grant tools the agent actually needs. Fewer tools = more focused agent.

| Tool Set | Use Case | Examples |
|----------|----------|---------|
| Read, Grep, Glob | Read-only analysis | explorer, researcher |
| Read, Write, Edit, Grep, Glob, Bash | Full implementation | worker, designer |
| Bash, Read, Write | External tool execution | media, browser |
| WebSearch, WebFetch, Read, Grep, Glob | Web research | researcher |
| Read, Write, Edit, Grep, Glob | Content creation | writer |

**Note**: MCP tools (Playwright, DeepWiki, etc.) are session-level — they're available to
ALL agents when the MCP server is connected. Don't list them in the `tools` frontmatter.

## Workflow

### Step 1: Understand the Domain

Ask (only what is missing):
1. "What domain or specialty should this agent cover?"
2. "What specific tasks will it handle?" — Collect 2-3 concrete examples
3. "Will multiple skills delegate to it, or is it for one skill?"
4. "Does it need to produce code, text, or execute commands?"

### Step 2: Check Existing Agents

**Preferred (Sandbox)**:
```python
# sandbox_execute
import sys
sys.path.insert(0, "/Users/joneshong/.claude/skills/create-agent/scripts")
import list_agents
inventory = list_agents.get_all()
output(inventory)
```

**Fallback (Bash)**:
```bash
~/.local/bin/python3 ~/.claude/skills/create-agent/scripts/list_agents.py
```

Evaluate overlap:
- **>70% overlap** → enhance the existing agent instead
- **Complementary** → proceed, ensure clear role boundaries
- **Distinct** → safe to create

### Step 3: Design the Agent Profile

Determine these parameters:

| Parameter | Decision |
|-----------|----------|
| **name** | kebab-case, noun-based (e.g., `researcher`, `media`, `writer`) |
| **model** | Match complexity to cost (see Model Selection Guide) |
| **maxTurns** | Simple=10, moderate=15, complex=20 |
| **tools** | Minimal set needed (see Tool Selection) |
| **output format** | What should the agent return? (summary, file paths, structured data) |

### Step 4: Create the Agent File

```bash
~/.local/bin/python3 ~/.claude/skills/create-agent/scripts/init_agent.py <agent-name> \
  --model <haiku|sonnet|opus> \
  --max-turns <N> \
  --tools "Read, Write, Edit, Bash"
```

Then customize the system prompt in the generated file. The prompt should include:

1. **Role statement** (1 sentence): What this agent does
2. **Capabilities** (bullet list): What it can handle
3. **Output rules** (2-3 rules): Format constraints to prevent context bloat
4. **Anti-patterns** (optional): What NOT to do

### Step 5: Register in the Mapping

Update `~/.claude/agents/AGENT-SKILL-MAP.md`:
1. Add the agent to the **Agent Inventory** table
2. Map which skills will delegate to it
3. If creating a new skill simultaneously, coordinate with `create-skill`

### Step 6: Validate

```bash
~/.local/bin/python3 ~/.claude/skills/create-agent/scripts/validate_agent.py <agent-name>
```

Checks:
- Valid YAML frontmatter (name, description, maxTurns, tools, model)
- Model is one of: haiku, sonnet, opus
- maxTurns is reasonable (5-30)
- Tools list contains only valid tool names
- System prompt is present and under 500 words
- No duplicate agent name

## Agent Design Patterns

### Pattern A: Focused Specialist
One domain, one model, minimal tools.
```yaml
name: media
model: haiku
maxTurns: 10
tools: Bash, Read, Write
```
Best for: mechanical, repeatable tasks (media processing, OCR, data extraction)

### Pattern B: Creative Professional
Needs reasoning, judgment, and writing ability.
```yaml
name: writer
model: sonnet
maxTurns: 15
tools: Read, Write, Edit, Grep, Glob
```
Best for: content creation, documentation, design, code implementation

### Pattern C: Multi-Tool Expert
Broad tool access for complex implementation tasks.
```yaml
name: worker
model: sonnet
maxTurns: 20
tools: Read, Edit, Write, Grep, Glob, Bash
```
Best for: code implementation, system configuration, multi-step automation

### Pattern D: Read-Only Analyst
Analysis without modification capability.
```yaml
name: reviewer
model: sonnet
maxTurns: 15
tools: Read, Grep, Glob
```
Best for: code review, auditing, investigation, pattern analysis

## System Prompt Best Practices

### DO
- Start with a clear role statement
- Specify output format explicitly
- Include word/line limits for responses
- Mention what NOT to return (e.g., "Do NOT echo full file contents")

### DON'T
- Write multi-page prompts (agent prompt should be <200 words)
- Include workflow steps (that belongs in the SKILL.md)
- Duplicate information from the skill that invokes it
- Use second person ("you should...") — use imperative form

### Template

```markdown
[Role statement: 1 sentence]

Capabilities:
- [Capability 1]
- [Capability 2]

Output format:
- [Format rule 1]
- [Format rule 2]

Do NOT [anti-pattern 1].
Do NOT [anti-pattern 2].
```

## Quick Reference

### Current Agent Inventory

| Agent | Model | maxTurns | Purpose |
|-------|-------|----------|---------|
| explorer | haiku | 10 | Codebase exploration |
| worker | sonnet | 20 | Code implementation |
| reviewer | sonnet | 15 | Code review |
| researcher | haiku | 15 | Web research |
| browser | haiku | 20 | Browser automation |
| writer | sonnet | 15 | Document generation |
| media | haiku | 10 | Media processing |
| designer | sonnet | 20 | Visual design |

### Naming Conventions

- **Nouns** preferred over verbs: `researcher` not `research`, `writer` not `write`
- **Role-based**: describe WHAT it is, not what it does
- **Kebab-case**: `code-analyst` not `codeAnalyst`
- **Short**: 1-2 words max

## See Also

- **`create-skill`** — To create a new skill (workflow/procedure), see `create-skill`.

## Sandbox Optimization

This skill is **sandbox-optimized**. Batch operations run inside `sandbox_execute`:

- **Agent inventory scan**: Import `scripts/list_agents.py` in sandbox to read all `~/.claude/agents/*.md` frontmatter in one pass
- **Batch validation**: Import `scripts/validate_agent.py` in sandbox to validate multiple agent files without per-file subprocess overhead

Principle: **Deterministic batch work → sandbox; reasoning/presentation → LLM.**

## Continuous Improvement

After every invocation:
1. **Reflect** — Did the agent profile match the domain well?
2. **Record** — Append a lesson to `lessons.md`
3. **Refine** — Update patterns when recurring themes emerge

### Scripts
- **`scripts/init_agent.py`** — Scaffold a new agent file
- **`scripts/list_agents.py`** — List all agents with metadata
- **`scripts/validate_agent.py`** — Validate agent file structure
