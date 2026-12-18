# Sources for usage-fresh-chat

- Codex pricing: "larger projects, long-running tasks, or extended sessions that require the agent to hold more context will use significantly more per message." https://learn.chatgpt.com/docs/pricing
- Codex commands, `/new`: "Reset the chat context without leaving the CLI when you want a fresh prompt in the same repo." https://learn.chatgpt.com/docs/developer-commands
- Ryan Lopopolo, "Harness engineering: leveraging Codex in an agent-first world", OpenAI, 11 Feb 2026: "One of the earliest lessons we learned was simple: give Codex a map, not a 1,000-page instruction manual." The handoff is a small map of where the work stands. https://openai.com/index/harness-engineering/
- OpenAI's caching guide: a different `model` changes the cached prefix, so a model switch is a good moment for a fresh chat. https://developers.openai.com/api/docs/guides/prompt-caching

## Ours

- The `HANDOFF.md` template, the 60-line and 10-path caps, and the opening message for the new chat.
