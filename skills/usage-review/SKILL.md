---
name: usage-review
description: Run code reviews on a cheaper model first and spend GPT-6.3 Astra only where the findings matter. Sets review_model, scopes the diff, escalates on evidence. Use before /review or a large audit.
---

# Cheaper reviews

Codex pricing: "Reviews run locally or outside of GitHub count toward your general usage limits." A `/review` on GPT-6.3 Astra at a high effort reads the whole diff at Astra's rate.

Rodrigo Roim (OpenAI) measured a review task on the GPT-6 family: "GPT-6.1 Sol Ultra produced 92% as many findings as GPT-6 Astra Ultra at 14% of the API cost." His advice for a new kind of review: "Try them with GPT-6.1 Sol Medium, and consider increasing effort for broader audits if the results are promising." His numbers are for GPT-6 Astra and GPT-6.1 Sol, not for GPT-6.3 Astra.

## Steps

1. **Review on Sol by default.** Set `review_model = "gpt-6.2-sol"` in config. `review_model` is the "Optional model override used by `/review` (defaults to the current session model)." This repo's profile (`codex -p lean`) sets it.
2. **Scope the diff.** Review one change at a time, not the whole branch at once. Name the files or the risk you care about: "Review only the auth changes for broken session expiry."
3. **Escalate on evidence.** When Sol flags something you can't judge, open a fresh chat on GPT-6.3 Astra with just that finding, the file and the line range.
4. **Big audits:** start on GPT-6.2 Sol at medium on one folder. Widen the scope or raise the effort only if the first pass finds real issues.
5. **Measure on your repo.** Run the same review once on Sol and once on Astra on a past bug you know. Keep the cheaper one if it finds the bug.

## Good to know

- Reviews through GitHub (tagging @Codex on a pull request, or automatic reviews) count as Code Review usage. Reviews you run locally count toward your general limits.
- Auto-review of approvals is free on ChatGPT plans: "ChatGPT plans exclude eligible Auto-review checks from Codex usage limits."

## Don't

- Don't run `/review` at xhigh on every small commit.
- Don't ask two models to review the same diff by default. Escalate only what the first review flags.

## References

- references/sources.md: the Roim numbers in full and the Codex lines.
