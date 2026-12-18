---
name: usage-cache
description: Keep Codex's prompt cache hitting, so re-sent context is billed at the cached rate (1/20 of new input on GPT-6.3 Astra). Use when the usage report shows a low cached share, or before changing AGENTS.md, skills, MCP servers or the model.
---

# Keep the cache hitting

Every request sends the whole chat again. When the start of the request matches what was sent before, those tokens are cached input: 10 credits per 1M on GPT-6.3 Astra instead of 200. OpenAI: "Cache reuse requires the entire rendered prefix to match."

The start of every Codex request is the same stack: Codex's own instructions, the tool list (built-in tools and MCP servers), your AGENTS.md files, the skills list, then the chat. Change anything near the top and everything after it is billed as new input again.

## Rules

1. **Pick the model and effort before the chat.** In OpenAI's caching guide, a different `model`, different `tools` or a different `reasoning.effort` changes what the prefix holds. If a task needs another model, start a new chat with a handoff (`$usage-fresh-chat`).
2. **Change AGENTS.md, skills, MCP servers and config between chats, not during a task.** Codex reads AGENTS.md when a run starts, so an edit takes effect in the next session anyway.
3. **Keep dynamic text out of AGENTS.md.** No dates, timestamps, ticket numbers or "current status" lines. OpenAI: "place those at the end rather than the beginning, or move them into later conversation messages."
4. **Append, don't rewrite.** Editing an earlier message and sending it again throws away the cache from that point on. OpenAI: "Append new messages rather than rewriting earlier turns."
5. **Compact when the chat is long, not every few turns.** Compaction "can change the prefix and reset cache reuse", but it also cuts what every later request sends. OpenAI: "fewer input tokens can still save money even when the cache-hit rate falls."
6. **Same tools all session.** Turning MCP servers on and off mid-task changes the tool list, which sits near the top of every request.

## Check

1. Run `$usage-report` and look at the cached share in TOKENS and in TOP CHATS.
2. Under about 70% (our line, not OpenAI's): look for edits to AGENTS.md, skills, MCP servers or the model during those chats.
3. A chat that drops to a low cached share with no change on your side may be on OpenAI's side. Users report cache drops on GPT-6.3 Astra in openai/codex issue 69179, with no answer from OpenAI as of 18 Dec 2026.

## Don't

- Don't put the date or a changing status line at the top of AGENTS.md.
- Don't switch models back and forth inside one chat to save usage. Each switch can cost more than it saves.

## References

- references/sources.md: OpenAI's caching guide lines behind each rule.
