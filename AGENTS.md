# AGENTS.md: spend GPT-6.3 Astra usage where it pays off

Codex sends this file with every request, so it stays short.

## Skills
- On a small, clear task (a quick fix, one file, a question), open no skill and start no subagent. Just do the task.
- Before a task bigger than a quick fix, scope it with $usage-scope-task.
- When the user asks where usage went or why limits run out, run $usage-report.
- Start subagents only when the user asks for parallel work, and follow $usage-subagents.
- When the task changes or this chat has grown long, offer a fresh chat with $usage-fresh-chat.

## Rules
- Read only the files the task needs. Search first, then open the part you need. Read big files in ranges.
- Keep command output short: filter with rg, head or tail, and use quiet flags. Never print whole logs, lockfiles or minified files.
- While you work, run the check that covers your change. Run the full test suite once, at the end.
- Don't read a file again in the same chat unless it changed.
- Don't edit AGENTS.md, skills or Codex config during a task unless the user asked.
- Ask before you start a cloud task.
- Answer short: the result first, then anything the user must do. No recap of the diff unless asked.
