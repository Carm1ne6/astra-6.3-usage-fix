# Sources for usage-subagents

## Codex docs, Subagents

https://learn.chatgpt.com/docs/agent-configuration/subagents (checked 18 Dec 2026)

- "Subagent workflows consume more tokens than comparable single-agent runs"
- "If you don't configure a subagent model or `model_reasoning_effort`, the subagent inherits the parent agent's model and reasoning effort."
- "use parallel agents for read-heavy tasks such as exploration, tests, triage, and summarization."
- "For example, use `gpt-6-luna` for fast scans or increase Sol's reasoning effort for a more demanding task."
- "A good subagent prompt should explain how to divide the work, whether Codex should wait for all agents before continuing, and what summary or output to return."
- `agents.max_concurrent_threads_per_session`: "Cap concurrently open spawned-agent threads, excluding the primary."

## Config reference

https://learn.chatgpt.com/docs/config-file/config-reference

- `agents.default_subagent_model`: "Default model for spawned agents. An explicit spawn model takes precedence."
- `agents.default_subagent_reasoning_effort`: "Default reasoning effort for spawned agents. An explicit spawn effort takes precedence."

## Codex pricing

- Credits per 1M tokens: GPT-6.3 Astra 200 / 10 / 1,000, GPT-6.2 Sol 50 / 2.5 / 250, GPT-6 Luna 2.5 / 0.25 / 12.5. https://learn.chatgpt.com/docs/pricing

## Ours

- Start with 2 or 3 agents, the 15-line return, the example prompt, and the profile values (`gpt-6.2-sol` at medium, at most 3 at once).
