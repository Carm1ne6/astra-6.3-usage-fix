# Sources for usage-report

## Credit rates

OpenAI's Codex pricing page, "Credits per 1M tokens" at Standard speed (input / cached input / output):

| Model | Input | Cached input | Output |
| --- | --- | --- | --- |
| GPT-6.3 Astra | 200 | 10 | 1,000 |
| GPT-6.2 Astra | 200 | 10 | 1,000 |
| GPT-6 Astra | 250 | 25 | 1,250 |
| GPT-6.2 Sol | 50 | 2.5 | 250 |
| GPT-6.1 Sol | 50 | 2.5 | 250 |
| GPT-6.1 Terra | 25 | 1.25 | 125 |
| GPT-6 Sol | 50 | 5 | 250 |
| GPT-6 Luna | 2.5 | 0.25 | 12.5 |
| GPT-5.6 Sol | 125 | 12.5 | 750 |
| GPT-5.6 Terra | 50 | 5 | 300 |
| GPT-5.6 Luna | 5 | 0.5 | 30 |

- "Codex credit billing has no separate cache-write charge."
- Fast: 2x for GPT-6.3 Astra, in included usage and in credits.
- https://learn.chatgpt.com/docs/pricing (checked 18 Dec 2026)

## What uses more

- "Tasks that look similar can consume different amounts of your allowance. Model choice, context, reasoning, tool use, retrieval, and caching all affect usage, so prompt length alone isn't a reliable estimate."
- "larger projects, long-running tasks, or extended sessions that require the agent to hold more context will use significantly more per message."
- "Cloud tasks may use more of your allowance than local messages."
- Same page.

## Limits

- Help center, Codex rate card: "A 5-hour reset doesn't refill your weekly allowance." https://help.openai.com/en/articles/12642688
- Auto-review docs: "ChatGPT plans exclude eligible Auto-review checks from Codex usage limits." https://learn.chatgpt.com/docs/sandboxing/auto-review
- In Codex itself, `/status` shows the session's token usage and `/usage daily`, `/usage weekly` or `/usage cumulative` show account token activity. https://learn.chatgpt.com/docs/developer-commands

## Ours

- The script, the 150,000-token line for a "big" request, the thresholds behind each finding, and the way limit movement is split between chats that ran at the same time.
- Codex's session log format is not documented. The script reads the `token_count` events Codex writes to `~/.codex/sessions`; if a future Codex changes them, the report may show less.
