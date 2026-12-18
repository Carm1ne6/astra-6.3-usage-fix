# Sources for usage-pick-model

## Model selection (OpenAI)

- "For most tasks in ChatGPT or Codex, start with GPT-6.2 Sol."
- "Use GPT-6 Luna for small, repeatable tasks, especially simple automations that run frequently."
- "If you can, experiment using the same inputs to compare results and keep the lightest setting that meets your quality bar."
- The table of picks has three columns: "Get more usage", "Balanced" and "Higher quality outputs". The rows in SKILL.md are copied from the coding and design tables.
- https://learn.chatgpt.com/docs/model-selection (checked 18 Dec 2026)

## Launch page

- "At medium effort, a setting people more commonly use for day-to-day work, GPT-6.3 Astra achieves the highest scores and the lowest cost per task across key benchmarks."
- https://openai.com/index/introducing-gpt-6-3-astra/

## Reasoning guide

- "Lower effort favors speed and lower token usage, while at higher effort the model thinks more completely to provide higher quality responses."
- On xhigh: "Only use when your evals show a clear benefit that justifies the extra latency and cost."
- "Treat `reasoning.effort` as a tuning knob, not the primary way to recover quality."
- https://developers.openai.com/api/docs/guides/reasoning

## Codex pricing

- Credits per 1M tokens: GPT-6.3 Astra 200 / 10 / 1,000; GPT-6.2 Sol 50 / 2.5 / 250; GPT-6.1 Terra 25 / 1.25 / 125; GPT-6 Luna 2.5 / 0.25 / 12.5.
- Fast: 2x for GPT-6.3 Astra.
- https://learn.chatgpt.com/docs/pricing
- Config reference, `service_tier`: "Use `fast` or another tier advertised by the active model". https://learn.chatgpt.com/docs/config-file/config-reference

## Rodrigo Roim, OpenAI Core Experimentation team

"Maintaining software with the GPT-6 family", 14 Oct 2026. His numbers are for GPT-6 Astra and GPT-6.1 Sol, not GPT-6.3 Astra, at API prices:

- "GPT-6.1 Sol Ultra produced 92% as many findings as GPT-6 Astra Ultra at 14% of the API cost."
- "Compare different models and efforts for that small task, since a cheaper configuration may be enough."
- "At the same time, future model releases can make these corrections obsolete, so it's important to revisit prompts when new models are released."
- https://developers.openai.com/blog/maintaining-software-with-the-gpt-6-family

## Ours

- The "Against GPT-6.3 Astra" column is our arithmetic from the credit table.
- "Only after medium failed on this task" is our reading of the launch page and the reasoning guide together.
