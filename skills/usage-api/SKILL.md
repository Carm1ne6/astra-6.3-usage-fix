---
name: usage-api
description: Cut GPT-6.3 Astra API bills. Stay under the 272K long-context step, get cache hits, use Batch and discounted background windows, cap output. Use when you run Codex or your own app on an API key instead of a ChatGPT plan.
---

# GPT-6.3 Astra on an API key

"If you use Codex with an API key, API pricing applies instead of your ChatGPT limits." So the bill is in dollars per token, and these levers matter.

## Prices per 1M tokens (Standard, up to 272,000 input tokens)

| | Input | Cached input | Cache write (30 min) | Output |
| --- | --- | --- | --- | --- |
| GPT-6.3 Astra | $8.00 | $0.40 | $10.00 | $40.00 |
| GPT-6.2 Sol | $2.00 | $0.10 | | $10.00 |
| GPT-6.1 Terra | $1.00 | $0.05 | | $5.00 |
| GPT-6 Luna | $0.10 | $0.01 | | $0.50 |

## Levers, biggest first

1. **Stay under 272,000 input tokens per request.** OpenAI: "Above 272,000 input tokens, long-context rates apply to the entire request." That is $16 input, $0.80 cached and $60 output per 1M for the whole request. In Codex, compact before that: `model_auto_compact_token_limit = 200000` (200,000 is the example threshold in OpenAI's compaction guide). In your own app: `context_management` with `compact_threshold`.
2. **Get cache hits.** Cached input is $0.40 instead of $8. Keep the start of every request identical (`$usage-cache`). On GPT-6.2 and later, put reusable rules in a `developer` message at the start of `input`, not in top-level `instructions`: OpenAI "bills those instruction tokens at the uncached input-token rate on every request".
3. **Change effort without breaking the cache.** Append a `configuration_update` item instead of changing `reasoning.effort` on the request.
4. **Batch what can wait.** "Batch costs half the Standard rate." GPT-6.3 Astra has no Flex.
5. **Background windows.** Eligible background requests cost "30% below Standard for the 2-hour completion window and 40% below Standard for the 8-hour completion window".
6. **Cap output.** Reasoning tokens are billed as output. Set `max_output_tokens`, and leave room: OpenAI recommends "reserving at least 25,000 tokens for reasoning and outputs".
7. **Cheaper model for the easy calls.** Route search, extraction and triage to GPT-6.2 Sol, GPT-6.1 Terra or GPT-6 Luna (`$usage-pick-model`).
8. **Persistent reasoning costs more.** "Persistent reasoning can increase token usage and cost." Compare it against a fixed effort before you use it at scale.

## Check

- Read `usage.input_tokens_details.cached_tokens` on responses, or the Prompt Caching Dashboard on platform.openai.com.
- Log input tokens per request. Any request over 272,000 is billed at long-context rates.

## Don't

- Don't use the 12-hour cache write ($20 per 1M) unless the same prefix really comes back hours later.
- Don't put timestamps or user data at the top of the prompt.

## References

- references/sources.md: OpenAI's pricing lines, word for word.
