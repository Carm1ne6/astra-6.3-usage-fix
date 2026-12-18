---
name: usage-fresh-chat
description: Write a short handoff file so the work continues in a fresh chat that starts from a page of notes instead of the whole history. Use when a chat gets long, was compacted, or the task changes.
---

# Move the work to a fresh chat

A long chat re-sends all of its history with every message. A fresh chat that starts from a one-page handoff carries a few hundred tokens instead.

## Steps

1. Write `HANDOFF.md` in the project root, at most 60 lines, with these sections:

   ```markdown
   # Handoff: <task in one line>

   ## Goal
   <what done looks like, in 1 to 3 lines>

   ## Done so far
   - <change>: <file or commit>

   ## State now
   - Works: <...>
   - Fails: <the exact command and the first error line>

   ## Next steps
   1. <the very next action>
   2. <...>

   ## Decisions
   - <decision>: <why, in one line>

   ## Tried and failed
   - <approach>: <why it failed>

   ## Read first
   - <path>: <why> (10 paths at most)
   ```

2. Write facts you checked, not plans you hoped for. Copy error lines exactly.
3. Ask the user before you commit `HANDOFF.md` or add it to `.gitignore`.
4. Tell the user to start a new chat (`/new` in the CLI, or a new chat in the app) and send:

   ```
   Read HANDOFF.md and continue from Next steps. Open only the files it lists unless you need more.
   ```

5. In the new chat, read `HANDOFF.md` first, then only the files under "Read first".
6. When the task is done, delete `HANDOFF.md` or replace it with the next one.

## When to use it

- `$usage-report` shows a chat that was compacted, or many requests over 150,000 tokens.
- The task changes, even inside the same project.
- You switch models: a new chat keeps the cache clean (`$usage-cache`).

## Don't

- Don't paste the chat history into the handoff. Summarize it.
- Don't list every file you touched. List the ones the next step needs.

## References

- references/sources.md: where the idea comes from.
