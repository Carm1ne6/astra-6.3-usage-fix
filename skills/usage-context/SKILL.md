---
name: usage-context
description: Keep what each request carries small. One task per chat, paths instead of pasted files, short command output, compact or restart before a chat gets huge. Use when the usage report shows big requests or most credits on re-sent history.
---

# Keep the context small

Every request re-sends the whole chat. A chat at 200,000 tokens costs about that much input on every next message, even when most of it is cached. OpenAI's pricing page: "extended sessions that require the agent to hold more context will use significantly more per message."

## Rules

1. **One task per chat.** When the task changes, start a new chat. Carry over only a short handoff (`$usage-fresh-chat`), not the history.
2. **Point, don't paste.** Give file paths and line ranges, not whole files. Give the error and the command that produced it, not the full log. OpenAI's tip: "Provide only relevant files and, when possible, narrow the sources or date range."
3. **Read only what the task needs.** Search first (`rg`), then open the part that matters. Read big files in ranges. Eric Provencher (OpenAI): "Prompting the model to read files before every edit is a great way to burn context and slow work down."
4. **Short command output.** Filter with `rg`, `head` or `tail`, use quiet flags, and never print lockfiles, minified files or whole logs. Ryan Lopopolo (OpenAI) on CLIs: "they're super token efficient and they can be made more token efficient really easily."
5. **Compact after a long run.** `/compact` in the CLI: "Use after long runs so Codex retains key points without blowing the context window."
6. **Keep the fixed load small.** AGENTS.md, skills and MCP tool lists ride along on every request. Run `$usage-audit` to measure them.
7. **Search only when needed.** "retrieval" is on OpenAI's list of what affects usage. `web_search = "cached"` is Codex's default; set `"disabled"` in projects that never need the web.

## Settings that help

| Key | What it does |
| --- | --- |
| `tool_output_token_limit` | "Token budget for storing individual tool/function outputs in history." Lower it if your tools print a lot. |
| `model_auto_compact_token_limit` | "Token threshold that triggers automatic history compaction". A lower value compacts sooner. |
| `web_search` | `disabled`, `cached`, `indexed` or `live`. |
| `project_doc_max_bytes` | How much AGENTS.md Codex loads, 32 KiB by default. |

This repo's profile (`codex -p lean`) keeps `web_search = "cached"` and leaves the other three at Codex's defaults. Tune them only after `$usage-report` shows the problem.

## Signs the chat is too big

- The report shows many requests over 150,000 tokens, or a chat was compacted.
- Codex starts to forget early decisions or repeat work.
- You scrolled up to find the task.

Then: `$usage-fresh-chat`.

## Don't

- Don't paste a whole file "for context". Give the path.
- Don't keep one chat open all day for unrelated tasks.

## References

- references/sources.md: OpenAI's words behind each rule.
