---
name: usage-report
description: Show where Codex usage went. Which chats, models and efforts used the 5-hour and weekly limits, what they cost in credits, and what to fix first. Reads local logs only. Use when limits run out fast.
---

# Where did my usage go?

## Run it

1. Run `scripts/usage_report.py` from this skill's folder with Python 3.8 or newer. It is read-only: it opens the logs, changes nothing and sends nothing anywhere.
   - Last 7 days: `python3 scripts/usage_report.py` (on Windows: `python scripts\usage_report.py`)
   - Longer: `--days 30`, or `--all` for every log.
   - More chats in the table: `--top 20`. Machine-readable: `--json`.
   - Logs in another place: `--codex-home PATH`. The default is `$CODEX_HOME`, or `~/.codex`.
2. Show the user the report as it prints. Don't round or retell the numbers.
3. Explain the first 3 lines of WHAT TO FIX FIRST in plain words, and name the skill each one points to.
4. Offer one change for this week, not five.

## How to read it

- **Credits** use OpenAI's Codex rate card at Standard speed. Fast costs 2x on GPT-6.3 Astra, and the logs don't say which chats ran on Fast, so a Fast chat cost twice what the report shows.
- **Re-sent chat history** is cached input. Every request sends the whole chat again. Cached tokens cost 1/20 of new input on GPT-6.3 Astra, but a long chat re-sends a lot of them.
- **5h% and week%** show how far each limit window moved after that chat's requests. Usage on other devices, in ChatGPT and in cloud tasks moves the same windows, so treat them as close, not exact.
- **Auto-review** shows 0 credits: "ChatGPT plans exclude eligible Auto-review checks from Codex usage limits."
- Files with no token data (imported or empty chats) are skipped and counted at the end.

## What each finding means

| Finding | Open |
| --- | --- |
| Most tokens ran at xhigh or above | `$usage-pick-model` |
| Most credits went on re-sent history | `$usage-context`, then `$usage-fresh-chat` |
| Low cached share | `$usage-cache` |
| Many requests over 150k tokens of context | `$usage-context` |
| Many tokens in subagents | `$usage-subagents` |
| Chats that got compacted | `$usage-fresh-chat` |
| Requests over 272k input tokens | `$usage-api` (API keys only) |

## Don't

- Don't paste the logs or the JSON anywhere outside this computer. They show your folder names.
- Don't change settings because of one chat. Look at a week first.

## References

- references/sources.md: read it when the user asks where a rate or a rule comes from.
