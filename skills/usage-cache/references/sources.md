# Sources for usage-cache

## OpenAI prompt caching guide

https://developers.openai.com/api/docs/guides/prompt-caching (checked 18 Dec 2026). It is written for the API; Codex talks to the same models through the Responses API, so the same prefix rules apply to what Codex sends.

- "Prompt caching is enabled by default for supported OpenAI models."
- "Pay the model's reduced cached-input rate for reused tokens, discounted up to 95%."
- "Cache reuse requires the entire rendered prefix to match. If content or a relevant setting changes before a breakpoint, the prefix after that change cannot match the existing cache entry."
- Settings that change the prefix, from the guide's table:
  - `model`: "A different model can use different weights and caching behavior."
  - `tools`: "Changes tool names, descriptions, schemas, ordering, or tool-specific instructions."
  - `reasoning.effort`: "Can change model-side reasoning instructions."
  - compaction: "Replaces earlier conversation content with a compacted context that can prevent reuse from the first changed token onward."
- "If developer instructions or shared material contain timestamps, user-specific content, or other dynamic content, place those at the end rather than the beginning, or move them into later conversation messages."
- "Append new messages rather than rewriting earlier turns. Summarization, compaction, or context truncation can change the prefix and reset cache reuse."
- "Compare total input cost before and after compaction: fewer input tokens can still save money even when the cache-hit rate falls."

## Codex

- Credits per 1M tokens on GPT-6.3 Astra: 200 input, 10 cached input. "Codex credit billing has no separate cache-write charge." https://learn.chatgpt.com/docs/pricing
- AGENTS.md: "Codex builds an instruction chain when it starts (once per run; in the TUI this usually means once per launched session)." https://learn.chatgpt.com/docs/agent-configuration/agents-md

## User reports

- openai/codex issue 69179, "[Bug] Severe prompt cache collapse on gpt-6.3-astra", opened 18 Dec 2026. A user report, not an OpenAI statement.
- openai/codex issue 67551, "GPT-6.3 Astra Excessive cached context consumption and rapid rate limit depletion", opened 12 Dec 2026.

## Ours

- The order of the stack at the top of a Codex request is our summary, not an OpenAI diagram.
- The 70% line, and rule 6 (same tools all session), which follows from the `tools` row above.
