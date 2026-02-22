[English](README.md) | [繁體中文](README.zh.md)

# create-agent

Design and create specialized Claude Code agents with YAML frontmatter configuration.

## Description

Create Agent guides you through designing specialized sub-agents (`~/.claude/agents/*.md`) with appropriate model selection, tool sets, and role definitions for context isolation.

## Features

- Designs role-specific agent profiles for Claude Code
- Selects the right model (Haiku/Sonnet/Opus) for each role
- Configures tool permissions appropriate to the agent's purpose
- Sets maxTurns to control agent scope and cost
- Creates structured YAML frontmatter with description and system prompt
- Follows the established 11-agent architecture pattern

## Usage

Invoke by asking Claude Code with trigger phrases such as:

- "create an agent"
- "build an agent"
- "建立 agent"
- "新增 agent"
- "做一個專家 agent"

## Related Skills

- [`create-skill`](https://github.com/joneshong-skills/create-skill)
- [`create-command`](https://github.com/joneshong-skills/create-command)
- [`skill-lifecycle`](https://github.com/joneshong-skills/skill-lifecycle)

## Install

Copy the skill directory into your Claude Code skills folder:

```
cp -r create-agent ~/.claude/skills/
```

Skills placed in `~/.claude/skills/` are auto-discovered by Claude Code. No additional registration is needed.
