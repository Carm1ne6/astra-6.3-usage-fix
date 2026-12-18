# Sources for usage-context

## Codex pricing (OpenAI)

https://learn.chatgpt.com/docs/pricing (checked 18 Dec 2026)

- "Small scripts or routine functions may consume only a fraction of your allowance, while larger projects, long-running tasks, or extended sessions that require the agent to hold more context will use significantly more per message."
- "Model choice, context, reasoning, tool use, retrieval, and caching all affect usage, so prompt length alone isn't a reliable estimate."
- Under "What can I do to make my usage limits last longer?":
  - "Control the size of your prompts. Be precise with the instructions you give the agent, but remove unnecessary context."
  - "Limit source material. Provide only relevant files and, when possible, narrow the sources or date range."
  - "Reduce the size of your AGENTS.md."
  - "Limit the number of MCP servers you use."

## Codex commands

- `/compact`: "Summarize the visible chat to free tokens." and "Use after long runs so Codex retains key points without blowing the context window."
- `/new`: "Reset the chat context without leaving the CLI when you want a fresh prompt in the same repo."
- https://learn.chatgpt.com/docs/developer-commands

## Config reference

https://learn.chatgpt.com/docs/config-file/config-reference

- `tool_output_token_limit`: "Token budget for storing individual tool/function outputs in history."
- `model_auto_compact_token_limit`: "Token threshold that triggers automatic history compaction (unset uses model defaults)."
- `web_search`: "Web search mode (default: `"cached"`; cached uses an OpenAI-maintained index without external web access ...). Use `"live"` for unrestricted live retrieval, or `"disabled"` to remove the tool." With `--yolo` or another full-access sandbox setting it defaults to `"live"`.
- `project_doc_max_bytes`: 32 KiB by default (AGENTS.md docs: "Codex skips empty files and stops adding files once the combined size reaches the limit defined by `project_doc_max_bytes` (32 KiB by default).")

## OpenAI engineers

- Eric Provencher, "Rethinking skills and prompts for GPT-6 Astra", OpenAI blog, 11 Sep 2026 (written for GPT-6 Astra): "Prompting the model to read files before every edit is a great way to burn context and slow work down." and "Requiring a stack of docs or a full repo map before every edit is excessive for a typo fix." https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra
- Ryan Lopopolo, "Harness engineering: leveraging Codex in an agent-first world", OpenAI, 11 Feb 2026: "Context is a scarce resource." https://openai.com/index/harness-engineering/
- Ryan Lopopolo on the Latent Space podcast, "Extreme Harness Engineering for Token Billionaires" (machine transcript): "But the CLI are nice 'cause they're super token efficient and they can be made more token efficient really easily." The episode is from before GPT-6.3 Astra.

## Ours

- The 200,000-token example, the 150,000-token line in the report, and the "signs the chat is too big" list.
