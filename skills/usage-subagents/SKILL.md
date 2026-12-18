---
name: usage-subagents
description: Run subagents without burning the limit. A cheaper default model for spawned agents, a cap on how many run at once, and short returns. Use before you spawn subagents, or when the usage report shows a big subagent share.
---

# Subagents on a budget

OpenAI's Codex docs: "Subagent workflows consume more tokens than comparable single-agent runs." And: "If you don't configure a subagent model or `model_reasoning_effort`, the subagent inherits the parent agent's model and reasoning effort." So a GPT-6.3 Astra chat at xhigh spawns GPT-6.3 Astra agents at xhigh.

## Before you spawn

1. **Does it split?** Use agents for read-heavy work. Codex docs: "use parallel agents for read-heavy tasks such as exploration, tests, triage, and summarization." Keep edits to the same files in one agent.
2. **Small, clear task: no subagents.** Just do it.
3. **Give each agent a cheaper model in the prompt:**
   - Search, scans, triage, log reading: GPT-6 Luna. Codex docs: "use `gpt-6-luna` for fast scans".
   - Reading code and writing a short report: GPT-6.2 Sol at medium.
   - GPT-6.3 Astra only for the one agent that does the hard part.
4. **Cap the count.** Start with 2 or 3 agents.
5. **Cap the return.** Each agent returns at most 15 lines: the answer, the file paths, the open questions. No full logs.
6. **Say whether to wait.** Codex docs: a good subagent prompt explains "whether Codex should wait for all agents before continuing, and what summary or output to return."

## Example prompt

```
Spawn 2 agents with gpt-6-luna at low effort.
Agent 1: find every place that reads SESSION_TIMEOUT. Agent 2: find the tests that cover login.
Each returns at most 15 lines: file:line and one line why. Wait for both, then plan the fix yourself.
```

## Defaults in config

This repo's profile (`codex -p lean`) sets:

```toml
[agents]
default_subagent_model = "gpt-6.2-sol"
default_subagent_reasoning_effort = "medium"
max_concurrent_threads_per_session = 3
```

A model or effort you name in the spawn request wins over these defaults.

## Don't

- Don't spawn agents to "double check" work a test can check.
- Don't let agents return their whole transcript to the parent chat.
- Don't run many GPT-6.3 Astra agents at xhigh at the same time. They share one 5-hour window.

## References

- references/sources.md: the Codex docs lines and config keys.
