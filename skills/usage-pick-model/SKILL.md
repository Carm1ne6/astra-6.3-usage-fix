---
name: usage-pick-model
description: Pick the model, reasoning effort and speed for a task so GPT-6.3 Astra goes where it pays off and the rest runs on cheaper models. Use before a new task, or when the usage report shows most tokens at xhigh or above.
---

# Pick the model and effort for the task

Choose before the chat starts. Switching the model or effort in the middle of a chat can stop the cache from matching (see `$usage-cache`).

## What each model costs

Codex credits per 1M tokens, Standard speed (input / cached input / output):

| Model | Credits | Against GPT-6.3 Astra |
| --- | --- | --- |
| GPT-6.3 Astra | 200 / 10 / 1,000 | 1x |
| GPT-6.2 Sol | 50 / 2.5 / 250 | 1/4 |
| GPT-6.1 Terra | 25 / 1.25 / 125 | 1/8 |
| GPT-6 Luna | 2.5 / 0.25 / 12.5 | 1/80 |

Fast costs 2x on GPT-6.3 Astra.

## Steps

1. Name the task in one line, then pick from OpenAI's "Get more usage" picks for coding:

   | Task | Get more usage | Balanced |
   | --- | --- | --- |
   | Fix a well-scoped bug | GPT-6 Luna, low | GPT-6.1 Terra, low |
   | Update or debug existing software | GPT-6.1 Terra, medium | GPT-6.2 Sol, medium |
   | Build application features | GPT-6.2 Sol, low | GPT-6.2 Sol, medium |
   | Migrate an app or service | GPT-6.2 Sol, medium | GPT-6.2 Sol, high |
   | Build polished applications | GPT-6.2 Sol, medium | GPT-6.3 Astra, medium |
   | Design a page or interface | GPT-6.3 Astra, medium | GPT-6.3 Astra, high |
   | Animate a 3D model | GPT-6.3 Astra, medium | GPT-6.3 Astra, xhigh |

2. With no clear row, start on GPT-6.2 Sol. OpenAI: "For most tasks in ChatGPT or Codex, start with GPT-6.2 Sol."
3. Use GPT-6.3 Astra for complex projects: design, 3D, motion, bugs that cross many files, work that is hard to check by eye. Run it at medium. OpenAI's launch page says medium gives "the lowest cost per task across key benchmarks".
4. Go to high, xhigh, max or ultra only after medium failed on this task. OpenAI on xhigh: "Only use when your evals show a clear benefit that justifies the extra latency and cost."
5. Use Fast only when waiting costs you more than double the usage.
6. Try the cheaper setting first on a small slice of the task. Rodrigo Roim (OpenAI): "Compare different models and efforts for that small task, since a cheaper configuration may be enough."
7. Keep the lightest setting that passes your check, and write it down for next time.

## How to set it in Codex

- CLI: `/model` picks the model and effort for this chat. `codex -p lean` starts with this repo's profile: GPT-6.3 Astra at medium, subagents and `/review` on GPT-6.2 Sol.
- Config keys: `model`, `model_reasoning_effort`. Fast is `service_tier = "fast"`; leave it unset for Standard.
- Desktop app: the model picker under the composer.

## Don't

- Don't raise effort to make up for a vague task. Fix the task first (`$usage-scope-task`).
- Don't leave xhigh or ultra on as your default.
- Don't spend GPT-6.3 Astra on small edits, renames or log reading.

## References

- references/sources.md: OpenAI's words and numbers behind each step.
