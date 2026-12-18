# Sources for usage-audit

## Codex pricing, "What can I do to make my usage limits last longer?"

https://learn.chatgpt.com/docs/pricing (checked 18 Dec 2026)

- "Reduce the size of your AGENTS.md. If you work on a larger project, you can control how much context you inject through AGENTS.md files by nesting them within your repository."
- "Limit the number of MCP servers you use. Every MCP server adds more context to your messages and uses more of your limit. Disable MCP servers when you don't need them."

## How Codex loads AGENTS.md

https://learn.chatgpt.com/docs/agent-configuration/agents-md

- "In your Codex home directory (defaults to `~/.codex`, unless you set `CODEX_HOME`), Codex reads `AGENTS.override.md` if it exists. Otherwise, Codex reads `AGENTS.md`. Codex uses only the first non-empty file at this level."
- "Starting at the project root (typically the Git root), Codex walks down to your current working directory."
- "Codex skips empty files and stops adding files once the combined size reaches the limit defined by `project_doc_max_bytes` (32 KiB by default)."

The script follows these rules. It does not read `project_doc_fallback_filenames` from profile files, only from `config.toml`.

## Skills

- "Starting in 0.176.0, the default list includes only names and locations. The goal is to keep the initial prompt short and prevent unrelated descriptions from triggering a skill." https://learn.chatgpt.com/docs/build-skills

## MCP config

- `mcp_servers.<id>.enabled`, `mcp_servers.<id>.enabled_tools` and `disabled_tools`: https://learn.chatgpt.com/docs/config-file/config-reference

## Ryan Lopopolo, OpenAI

"Harness engineering: leveraging Codex in an agent-first world", 11 Feb 2026, https://openai.com/index/harness-engineering/

- "Context is a scarce resource. A giant instruction file crowds out the task, the code, and the relevant docs"
- "One of the earliest lessons we learned was simple: give Codex a map, not a 1,000-page instruction manual."
- "(roughly 100 lines) is injected into context and serves primarily as a map, with pointers to deeper sources of truth elsewhere."

## Ours

- The script, the 4-bytes-per-token estimate, the 100-line and 40-skill flags, and the trim steps.
