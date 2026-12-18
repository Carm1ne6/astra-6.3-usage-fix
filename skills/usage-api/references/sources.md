# Sources for usage-api

All checked 18 Dec 2026. The pricing and model pages carry no date of their own.

## GPT-6.3 Astra model page

https://developers.openai.com/api/docs/models/gpt-6.3-astra

- Input $8, cached input $0.40, cache writes $10, output $40 per 1M tokens (short context).
- "Above 272,000 input tokens, long-context rates apply to the entire request. Standard input costs $16, cached input costs $0.80, and output costs $60 per million tokens."
- "The cache write price covers 30 minutes of retention. A 12-hour cache write costs $20 per million tokens for short-context requests at Standard pricing."
- "Batch costs half the Standard rate. Fast mode costs twice the Standard rate for the same context length."

## API pricing page

https://developers.openai.com/api/docs/pricing

- "Above 272,000 input tokens, Long rates apply to all input and output tokens in that request."
- "For GPT-6.3 Astra, GPT-6.2 Astra, and GPT-6.2 Sol, these rates apply only to the Batch API. These models don't support Flex processing."
- Background windows: rates "are 30% below Standard for the 2-hour completion window and 40% below Standard for the 8-hour completion window."
- GPT-6.2 Sol $2.00 / $0.10 / $10.00, GPT-6.1 Terra $1.00 / $0.05 / $5.00, GPT-6 Luna $0.10 / $0.01 / $0.50 (input / cached input / output).

## Prompt caching guide

https://developers.openai.com/api/docs/guides/prompt-caching

- "OpenAI bills those instruction tokens at the uncached input-token rate on every request, even if you repeat identical instructions."
- "To make reusable instructions eligible for caching, put them in a `developer` message at the beginning of `input`."
- "Cache-write pricing is not an additive fee: input tokens use the uncached-input, cached-input, or cache-write rate."
- "Keep the top-level `reasoning.effort` at its original value as changing that setting can rewrite instructions in the hidden system instructions."
- "The minimum cacheable prompt length is 1,024 tokens for GPT-5.6 and later".

## Compaction guide

https://developers.openai.com/api/docs/guides/compaction

- Server-side compaction is set with `context_management` and `compact_threshold`. The guide's example uses `compact_threshold: 200_000`.
- "Compaction helps you balance quality, cost, and latency as conversations grow."

## Reasoning and persistent reasoning

- "OpenAI recommends reserving at least 25,000 tokens for reasoning and outputs when you start experimenting with these models." https://developers.openai.com/api/docs/guides/reasoning
- "Persistent reasoning can increase token usage and cost." https://developers.openai.com/api/docs/guides/persistent-reasoning

## Codex pricing

- "If you use Codex with an API key, API pricing applies instead of your ChatGPT limits." https://learn.chatgpt.com/docs/pricing

## Ours

- The order of the levers.
- Using `model_auto_compact_token_limit = 200000` in Codex to stay under the step. Compaction can still let a single request grow past 272,000 tokens; it makes it less likely, not impossible.
