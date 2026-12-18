# Sources

Every rule in this repo comes from one of the sources below, checked on 18 December 2026. Text in quotation marks is copied word for word. Rules marked OURS are our own. Each skill also has a `references/sources.md` with the exact lines it rests on.

## OpenAI docs and pages

- Codex pricing, with the credit rates per 1M tokens, the Fast multipliers, what uses more of your allowance and "What can I do to make my usage limits last longer?" (`$usage-report`, `$usage-audit`, `$usage-context`, `$usage-scope-task`): https://learn.chatgpt.com/docs/pricing
- Help center, Codex rate card ("A 5-hour reset doesn't refill your weekly allowance."): https://help.openai.com/en/articles/12642688
- Model selection, with the "Get more usage", "Balanced" and "Higher quality outputs" picks ("For most tasks in ChatGPT or Codex, start with GPT-6.2 Sol.", `$usage-pick-model`): https://learn.chatgpt.com/docs/model-selection
- GPT-6.3 Astra launch post ("At medium effort, a setting people more commonly use for day-to-day work, GPT-6.3 Astra achieves the highest scores and the lowest cost per task across key benchmarks.", the profile's effort): https://openai.com/index/introducing-gpt-6-3-astra/
- Reasoning models (effort, "Only use when your evals show a clear benefit that justifies the extra latency and cost.", reserving 25,000 tokens): https://developers.openai.com/api/docs/guides/reasoning
- Prompt caching (prefix matching, what changes the prefix, dynamic content last, `developer` message instead of `instructions`, `configuration_update`, `$usage-cache` and `$usage-api`): https://developers.openai.com/api/docs/guides/prompt-caching
- Compaction (`context_management`, `compact_threshold`, the 200,000 example): https://developers.openai.com/api/docs/guides/compaction
- GPT-6.3 Astra model page (prices, the 272,000-token long-context step, cache writes, Batch and Fast): https://developers.openai.com/api/docs/models/gpt-6.3-astra
- API pricing (Batch, no Flex for Astra, discounted background windows, Sol, Terra and Luna prices): https://developers.openai.com/api/docs/pricing
- Persistent reasoning ("Persistent reasoning can increase token usage and cost."): https://developers.openai.com/api/docs/guides/persistent-reasoning
- Subagents ("Subagent workflows consume more tokens than comparable single-agent runs", subagents inherit the parent's model and effort, `gpt-6-luna` for fast scans, `$usage-subagents`): https://learn.chatgpt.com/docs/agent-configuration/subagents
- Config reference (`review_model`, `agents.default_subagent_model`, `agents.default_subagent_reasoning_effort`, `tool_output_token_limit`, `model_auto_compact_token_limit`, `web_search`, `service_tier`, `mcp_servers.<id>.enabled` and `enabled_tools`): https://learn.chatgpt.com/docs/config-file/config-reference
- Config profiles (`--profile NAME` overlays `~/.codex/NAME.config.toml`; since 0.134.0 it no longer reads `[profiles.NAME]`): https://learn.chatgpt.com/docs/config-file/config-advanced
- AGENTS.md discovery (the global file, the chain from the project root down, `project_doc_max_bytes` 32 KiB, `$usage-audit`): https://learn.chatgpt.com/docs/agent-configuration/agents-md
- Build skills ("Starting in 0.176.0, the default list includes only names and locations."): https://learn.chatgpt.com/docs/build-skills
- Codex commands (`/compact`, `/new`, `/status`, `/usage`): https://learn.chatgpt.com/docs/developer-commands
- Auto-review ("ChatGPT plans exclude eligible Auto-review checks from Codex usage limits."): https://learn.chatgpt.com/docs/sandboxing/auto-review
- Use ChatGPT efficiently, "Scope the task" (`$usage-scope-task`): https://learn.chatgpt.com/docs/prompting#use-work-efficiently
- Codex release 0.178.0, 15 Dec 2026 (new chats default to GPT-6.3 Astra for eligible accounts with no model configured): https://github.com/openai/codex/releases/tag/rust-v0.178.0

## OpenAI people

- Rodrigo Roim, Core Experimentation team, "Maintaining software with the GPT-6 family", 14 Oct 2026: "GPT-6.1 Sol Ultra produced 92% as many findings as GPT-6 Astra Ultra at 14% of the API cost." Used in `$usage-review` and `$usage-pick-model`. His numbers are for GPT-6 Astra and GPT-6.1 Sol, not GPT-6.3 Astra: https://developers.openai.com/blog/maintaining-software-with-the-gpt-6-family
- Eric Provencher, "Rethinking skills and prompts for GPT-6 Astra", 11 Sep 2026, written for GPT-6 Astra: "Prompting the model to read files before every edit is a great way to burn context and slow work down." Used in `$usage-context` and the AGENTS.md rule on reading files: https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra
- Ryan Lopopolo, Member of the Technical Staff, "Harness engineering: leveraging Codex in an agent-first world", 11 Feb 2026: "Context is a scarce resource." and an AGENTS.md of "roughly 100 lines" that serves "as a map". Used in `$usage-audit` and `$usage-fresh-chat`: https://openai.com/index/harness-engineering/
- Ryan Lopopolo on the Latent Space podcast, "Extreme Harness Engineering for Token Billionaires", on CLIs being "super token efficient". Quoted from the machine transcript; the episode is from before GPT-6.3 Astra.

## User reports

These are reports by Codex users, not OpenAI statements. No rule depends on them; they show the problem is real.

- openai/codex issue 67551, "GPT-6.3 Astra Excessive cached context consumption and rapid rate limit depletion" (12 Dec 2026)
- openai/codex issue 68839, "Abnormally rapid shared quota depletion on ChatGPT Plus" with GPT-6.3 Astra Medium (17 Dec 2026)
- openai/codex issue 69179, "[Bug] Severe prompt cache collapse on gpt-6.3-astra" (18 Dec 2026)

## OURS

- The usage report: how it reads the logs, the 150,000-token line for a big request, the thresholds behind each finding, and how it splits limit movement between chats that ran at the same time. Codex's session log format is not documented, so a future Codex may need an update here.
- The audit: the 4-bytes-per-token estimate and the 100-line and 40-skill flags.
- The profile values: `review_model` and `agents.default_subagent_model` on GPT-6.2 Sol at medium, at most 3 subagents at once, `web_search = "cached"` set on purpose, and the optional `model_auto_compact_token_limit = 200000` line.
- The `HANDOFF.md` template in `$usage-fresh-chat`, the brief in `$usage-scope-task`, the 15-line return for subagents, and the 70% cached-share line in `$usage-cache`.
- AGENTS.md: running one check while working and the full suite once at the end, not re-reading unchanged files, not editing config during a task, asking before a cloud task, short answers. Each follows a source above (Provencher on tests and reading, the caching guide, Codex pricing on cloud tasks and output size), but the wording and the choice are ours.
- Installer design: a separate profile file, one marked block in AGENTS.md, backups of anything that differs, and a second run that changes nothing.

## Not used

- `text.verbosity` or `model_verbosity` as a way to save tokens on GPT-6.3 Astra: no OpenAI page we read recommends it for Astra.
- `reasoning.context` on GPT-6.3 Astra: the reasoning guide names other models only.
- X posts about Codex limits and token savings: we could not check them first-hand, so no rule depends on them.
- Third-party tools that compress prompts or command output: this repo uses only OpenAI's own settings and habits.

## Where sources disagree

- **Model.** Codex 0.178.0 starts new chats on GPT-6.3 Astra, while OpenAI's model selection guide says to start most tasks on GPT-6.2 Sol. This repo is for people who want Astra, so the profile keeps Astra for the main chat at medium, and moves subagents and reviews to Sol. `$usage-pick-model` says when Sol, Terra or Luna is enough.
- **Compaction.** The caching guide warns that compaction "can change the prefix and reset cache reuse"; the compaction guide and `/compact` recommend it for long runs. We compact long chats only, and prefer a fresh chat from a short handoff when the task changes.
- **Reviews.** Roim measured GPT-6.1 Sol against GPT-6 Astra. We apply the same idea to GPT-6.2 Sol and GPT-6.3 Astra and say so; `$usage-review` asks you to measure it on your own repo.
