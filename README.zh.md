[English](README.md) | [繁體中文](README.zh.md)

# create-agent

Design and create specialized Claude Code agents with YAML frontmatter configuration.

## 說明

Create Agent guides you through designing specialized sub-agents (`~/.claude/agents/*.md`) with appropriate model selection, tool sets, and role definitions for context isolation.

## 功能特色

- Designs role-specific agent profiles for Claude Code
- Selects the right model (Haiku/Sonnet/Opus) for each role
- Configures tool permissions appropriate to the agent's purpose
- Sets maxTurns to control agent scope and cost
- Creates structured YAML frontmatter with description and system prompt
- Follows the established 11-agent architecture pattern

## 使用方式

透過以下觸發語句呼叫 Claude Code 來使用此技能：

- "create an agent"
- "build an agent"
- "建立 agent"
- "新增 agent"
- "做一個專家 agent"

## 相關技能

- [`create-skill`](https://github.com/joneshong-skills/create-skill)
- [`create-command`](https://github.com/joneshong-skills/create-command)
- [`skill-lifecycle`](https://github.com/joneshong-skills/skill-lifecycle)

## 安裝

將技能目錄複製到 Claude Code 技能資料夾：

```
cp -r create-agent ~/.claude/skills/
```

放置在 `~/.claude/skills/` 的技能會被 Claude Code 自動發現，無需額外註冊。
