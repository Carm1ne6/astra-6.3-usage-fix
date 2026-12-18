# Sources for usage-review

## Rodrigo Roim, OpenAI Core Experimentation team

"Maintaining software with the GPT-6 family", OpenAI blog, 14 Oct 2026. Costs are standard API prices, including subagents and follow-up turns. Models: GPT-6 Astra and GPT-6.1 Sol, not GPT-6.3 Astra.

- "GPT-6.1 Sol Ultra produced 92% as many findings as GPT-6 Astra Ultra at 14% of the API cost."
- "GPT-6 Astra Ultra: $109.06 API cost, 142 findings, $0.77 per finding. GPT-6.1 Sol Ultra: $15.12 API cost, 131 findings, $0.12 per finding. GPT-6.1 Sol Medium: $5.27 API cost, 86 findings, $0.06 per finding."
- "Try them with GPT-6.1 Sol Medium, and consider increasing effort for broader audits if the results are promising."
- "Finding error patterns like this helps us develop prompts that correct for them, so the more cost-effective model can achieve results similar to those of the more expensive one."
- https://developers.openai.com/blog/maintaining-software-with-the-gpt-6-family

## Codex

- Config reference, `review_model`: "Optional model override used by `/review` (defaults to the current session model)." https://learn.chatgpt.com/docs/config-file/config-reference
- Pricing, "What counts as Code Review usage?": "Code Review usage applies only when Codex runs reviews through GitHub, for example, when you tag `@Codex` for review in a pull request or enable automatic reviews on your repository. Reviews run locally or outside of GitHub count toward your general usage limits." https://learn.chatgpt.com/docs/pricing
- Auto-review: "ChatGPT plans exclude eligible Auto-review checks from Codex usage limits." https://learn.chatgpt.com/docs/sandboxing/auto-review

## Ours

- `review_model = "gpt-6.2-sol"` as the default. Roim measured GPT-6.1 Sol against GPT-6 Astra; we apply the same idea to the current pair.
- Steps 2, 3 and 5.
