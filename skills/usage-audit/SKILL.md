---
name: usage-audit
description: Measure what every Codex request carries before you type a word. The AGENTS.md chain, MCP servers, skills and cost settings. Then trim it. Use once per project, and after you add MCP servers or grow AGENTS.md.
---

# Audit the fixed load

Codex sends your AGENTS.md files, the tool list (including every enabled MCP server) and the skills list with every request. OpenAI's tips for making limits last include "Reduce the size of your AGENTS.md" and "Limit the number of MCP servers you use."

## Run it

1. Run `scripts/usage_audit.py` from this skill's folder with Python 3.8 or newer, from the project folder or with `--project PATH`. It is read-only.
2. Show the user the report as it prints.
3. Go through WHAT TO FIX FIRST with the user, one item at a time. Change nothing without a yes.

## Trim AGENTS.md

Ryan Lopopolo (OpenAI): "Context is a scarce resource. A giant instruction file crowds out the task, the code, and the relevant docs". His team keeps a short file, "roughly 100 lines", that "serves primarily as a map, with pointers to deeper sources of truth elsewhere."

1. Back up the file first (`AGENTS.md.bak`).
2. Keep: hard rules, the commands to build and test, where things live.
3. Move: long how-tos and style guides go into docs or a skill; leave a one-line pointer.
4. Delete: rules the model already follows, and dated notes.
5. Rules for one folder go into that folder's own AGENTS.md, so they load only there.
6. Show the user the diff before you save.

## Trim MCP servers

OpenAI: "Every MCP server adds more context to your messages and uses more of your limit. Disable MCP servers when you don't need them."

- Turn a server off for now: `enabled = false` under `[mcp_servers.NAME]` in `~/.codex/config.toml`.
- Keep a server but expose fewer tools: `enabled_tools = ["tool_a", "tool_b"]`.
- Make these changes between chats, not during a task (`$usage-cache`).

## Settings worth a look

| Setting | Why |
| --- | --- |
| `service_tier = "fast"` | 2x usage on GPT-6.3 Astra |
| `model_reasoning_effort` at xhigh, max or ultra | `$usage-pick-model` |
| no `agents.default_subagent_model` | subagents inherit the parent's model and effort |
| no `review_model` | `/review` runs on the session model |
| `web_search = "live"` | retrieval affects usage |

## Don't

- Don't delete AGENTS.md rules the user wrote without showing the diff.
- Don't edit config files while a Codex task is running.

## References

- references/sources.md: where each rule comes from.
