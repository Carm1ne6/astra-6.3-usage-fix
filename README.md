<div align="center">

<img alt="Astra 6.3 usage fix. Ten Codex skills that make your limits last, the way OpenAI's docs and engineers recommend." src="assets/banner.png" width="100%">

<br/>

[![Tests](https://img.shields.io/github/actions/workflow/status/Carm1ne6/astra-6.3-usage-fix/test.yml?branch=main&style=flat-square&label=tests&logo=github)](https://github.com/Carm1ne6/astra-6.3-usage-fix/actions/workflows/test.yml)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-10-0969DA?style=flat-square)](#-the-10-skills)
[![Codex](https://img.shields.io/badge/Codex-0.134%2B-1F1E1D?style=flat-square)](#-install)
[![Tested](https://img.shields.io/badge/tested_on-Windows%2C_Linux%2C_macOS-1f883d?style=flat-square)](#-check-the-repo)
[![Sources checked](https://img.shields.io/badge/sources_checked-2026--12--18-1f883d?style=flat-square)](SOURCES.md)
[![Stars](https://img.shields.io/github/stars/Carm1ne6/astra-6.3-usage-fix?style=flat-square&logo=github&color=0969DA)](https://github.com/Carm1ne6/astra-6.3-usage-fix/stargazers)
[![License](https://img.shields.io/badge/license-MIT-1F1E1D?style=flat-square)](LICENSE)

[![Install in 1 paste](https://img.shields.io/badge/Install-in_1_paste-0969DA?style=for-the-badge&logo=github&logoColor=white)](#-install)
[![Follow @0xCarnagee](https://img.shields.io/badge/Follow-@0xCarnagee-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=0xCarnagee)

**[🚀&nbsp;Install](#-install)** &nbsp;·&nbsp;
**[📊&nbsp;Usage report](#-the-usage-report)** &nbsp;·&nbsp;
**[🧭&nbsp;Pick a skill](#-pick-a-skill)** &nbsp;·&nbsp;
**[🧰&nbsp;The 10 skills](#-the-10-skills)** &nbsp;·&nbsp;
**[🔍&nbsp;Sources](SOURCES.md)** &nbsp;·&nbsp;
**[🧹&nbsp;Uninstall](#-uninstall)**

<sub>⭐ If this saves you a limit, star the repo so others can find it, and follow <a href="https://x.com/0xCarnagee">@0xCarnagee</a> for more Codex setups.</sub>

</div>

---

## ⚡ What is this?

GPT-6.3 Astra is the best model in Codex, and the fastest way to hit your 5-hour limit. This repo makes the limit last, the way OpenAI's own docs and engineers recommend: **a usage report that reads your own Codex logs, 10 Agent Skills, one block of AGENTS.md rules and one lean Codex profile**, in one install.

- 📊 **See where your usage went.** `$usage-report` reads the logs Codex keeps on your computer and shows which chats, models and efforts used your 5-hour and weekly limits, what each cost at OpenAI's credit rates, and what to fix first. Nothing leaves your computer.
- 🔎 **See what every request carries.** `$usage-audit` measures your AGENTS.md chain, MCP servers, skills and cost settings, then helps you trim them.
- 🧰 **8 more skills for the habits that save the most:** the right model and effort per task, a tight brief, cache hits, small context, a fresh chat with a handoff, cheap subagents, cheap reviews, and API bills.
- 📜 **12 short lines for AGENTS.md**, added as one marked block. Short on purpose, because Codex sends AGENTS.md with every request. Your own lines stay.
- 🧩 **A lean Codex profile:** `codex -p lean` runs GPT-6.3 Astra at medium effort, and moves subagents and `/review` to GPT-6.2 Sol, which costs a quarter of Astra's credits per token. Your `config.toml` is never touched.
- 🔍 **Every rule has a source** in [SOURCES.md](SOURCES.md): OpenAI's docs, the launch page, Codex releases and posts by OpenAI engineers. The few rules that are our own are marked OURS.

> [!TIP]
> **Fastest way in:** paste the prompt from [Install](#-install) into Codex, then type `$usage-report`.

[![Ask ChatGPT how to make your limits last](https://img.shields.io/badge/Ask_ChatGPT:_where_does_my_usage_go%3F-0969DA?style=for-the-badge&logo=openai&logoColor=white)](https://chatgpt.com/?q=Read%20github.com%2FCarm1ne6%2Fastra-6.3-usage-fix%20and%20help%20me%20make%20my%20GPT-6.3%20Astra%20limits%20last%20longer%20in%20Codex.%20Ask%20me%202%20short%20questions%2C%20one%20at%20a%20time%20%28what%20I%20work%20on%2C%20and%20when%20my%20limits%20run%20out%29%2C%20then%20name%20the%20skill%20and%20the%20exact%20%24%20command%20to%20type%20in%20Codex.)

---

## 📊 The usage report

Type `$usage-report` in Codex, or run it yourself: `python3 skills/usage-report/scripts/usage_report.py --days 7`. Example on made-up logs:

```

CODEX USAGE, all logs: 4 chats, Dec 17 to Dec 17
Plan: plus. After your last request (Dec 17 14:14): 5-hour window 64% used, resets Thu Dec 17 15:55; weekly window 10% used, resets Mon Dec 21 03:15

WHERE THE CREDITS WENT (OpenAI's Codex rate card, Standard speed)
  re-sent chat history (cached input)        106   18%
  new input                                 123   21%
  output                                    361   61%   (reasoning is 40% of output tokens)
  total credits                             590
  tokens: 11.4M input (94% cached), 374.5k output

BY MODEL AND EFFORT
  gpt-6.3-astra        xhigh        9.9M tokens       495 credits   84%
  gpt-6.3-astra        medium       1.6M tokens        89 credits   15%
  gpt-6.2-sol          medium       330k tokens       6.0 credits    1%

TOP CHATS (by 5-hour limit used, then weekly, then credits)
  started      folder               model / effort           tokens  credits cached   5h%  week% comp
  Dec 17 11:00 shop-app             gpt-6.3-astra xhigh        8.4M      399    95%    34      5    1
  Dec 17 12:30 shop-app [subagent]  gpt-6.3-astra xhigh        1.5M       96    90%    21      3    0
  Dec 17 13:15 landing              gpt-6.3-astra medium       1.6M       89    96%     5      1    0
  Dec 17 13:50 scripts [exec]       gpt-6.2-sol medium         330k      6.0    95%     3      0    0
  5h% and week% = how much of each limit window this chat's requests used. 2.5x means two and a half
  whole windows over the chat's life. Close, not exact: usage on other devices, in ChatGPT or in
  cloud tasks moves the same windows.

WHAT TO FIX FIRST
  1. 84% of your tokens ran at xhigh or above. OpenAI's launch page says GPT-6.3 Astra at medium gets the lowest cost per task. Start at medium, go up only when a task fails: $usage-pick-model
  2. 22 of 115 requests carried more than 150k tokens of context. Trim what goes into the chat and compact sooner: $usage-context
  3. 1 chat(s) ran long enough to be compacted. Move long work to a fresh chat with a short handoff: $usage-fresh-chat
Read-only. Nothing left this computer.
```

It also shows your plan's current 5-hour and weekly windows, credits split into re-sent history, new input and output, and every model and effort you used. `--json` gives the same data for your own scripts. It needs Python 3.8 or newer and nothing else.

## 🧭 Pick a skill

| You want to… | Type this in Codex |
| --- | --- |
| See which chats, models and efforts used your limits | `$usage-report` |
| Measure and trim what every request carries | `$usage-audit` |
| Pick the cheapest model and effort that still does the job | `$usage-pick-model` |
| Turn a rough request into a tight brief before work starts | `$usage-scope-task fix the failing login test` |
| Keep the prompt cache hitting, so re-sent context costs 1/20 | `$usage-cache` |
| Keep every request small | `$usage-context` |
| Move a long chat to a fresh one without losing the work | `$usage-fresh-chat` |
| Run subagents without burning the limit | `$usage-subagents` |
| Review code on a cheaper model first | `$usage-review` |
| Cut API bills: the 272K step, cache hits, Batch | `$usage-api` |

Type the `$` name to load any skill yourself. Four of them (report, scope-task, fresh-chat and subagents) Codex can also open on its own when the AGENTS.md rules say so. The other six load only when you call them by name.

## 🚀 Install

**Let Codex do it.** Paste this into Codex:

```
Install the skills from github.com/Carm1ne6/astra-6.3-usage-fix: clone it to a temporary folder, read install.sh (macOS or Linux) or install.ps1 (Windows) before you run it, run it (on Windows: powershell -ExecutionPolicy Bypass -File install.ps1), and show me what it changed. Don't change anything else.
```

**macOS or Linux:**

```
git clone https://github.com/Carm1ne6/astra-6.3-usage-fix
cd astra-6.3-usage-fix
bash install.sh
```

**Windows (PowerShell):**

```
git clone https://github.com/Carm1ne6/astra-6.3-usage-fix
cd astra-6.3-usage-fix
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

`-ExecutionPolicy Bypass` applies only to this one run. It does not change your settings.

**As a Codex plugin (skills only).** This adds the 10 skills, without the AGENTS.md rules and the profile:

```
codex plugin marketplace add Carm1ne6/astra-6.3-usage-fix
codex plugin add astra-6.3-usage-fix@carm1ne6
```

Codex then lists the skills as `astra-6.3-usage-fix:usage-report` and so on. Pick one way to install, not both, or every skill shows up twice.

**Requirements:** Codex CLI or the desktop app. `codex -p lean` needs Codex 0.134.0 or newer, which reads the separate profile file this repo installs. The report and the audit need Python 3.8 or newer.

## 💬 Use it

After you install, start a new Codex session:

```
codex -p lean
```

Then, in Codex:

1. `$usage-report` to see where your usage went this week.
2. `$usage-audit` once per project, to trim what every request carries.
3. Work as usual. On big tasks Codex scopes the task first, and offers a fresh chat when one grows long.

## 🧰 The 10 skills

<table>
<tr>
<td align="center" valign="top" width="16%"><a href="skills/usage-report/SKILL.md"><img src="assets/skills/usage-report.png" width="96" alt="usage-report"><br><sub><b>report</b></sub></a><br><sub>Shows where usage went</sub></td>
<td align="center" valign="top" width="16%"><a href="skills/usage-audit/SKILL.md"><img src="assets/skills/usage-audit.png" width="96" alt="usage-audit"><br><sub><b>audit</b></sub></a><br><sub>Trims the fixed load</sub></td>
<td align="center" valign="top" width="16%"><a href="skills/usage-pick-model/SKILL.md"><img src="assets/skills/usage-pick-model.png" width="96" alt="usage-pick-model"><br><sub><b>pick-model</b></sub></a><br><sub>Picks model and effort</sub></td>
<td align="center" valign="top" width="16%"><a href="skills/usage-scope-task/SKILL.md"><img src="assets/skills/usage-scope-task.png" width="96" alt="usage-scope-task"><br><sub><b>scope-task</b></sub></a><br><sub>Writes a tight brief</sub></td>
<td align="center" valign="top" width="16%"><a href="skills/usage-cache/SKILL.md"><img src="assets/skills/usage-cache.png" width="96" alt="usage-cache"><br><sub><b>cache</b></sub></a><br><sub>Keeps the cache hitting</sub></td>
<td align="center" valign="top" width="16%"><a href="skills/usage-context/SKILL.md"><img src="assets/skills/usage-context.png" width="96" alt="usage-context"><br><sub><b>context</b></sub></a><br><sub>Keeps requests small</sub></td>
</tr>
<tr>
<td align="center" valign="top" width="16%"><a href="skills/usage-fresh-chat/SKILL.md"><img src="assets/skills/usage-fresh-chat.png" width="96" alt="usage-fresh-chat"><br><sub><b>fresh-chat</b></sub></a><br><sub>Hands off to a new chat</sub></td>
<td align="center" valign="top" width="16%"><a href="skills/usage-subagents/SKILL.md"><img src="assets/skills/usage-subagents.png" width="96" alt="usage-subagents"><br><sub><b>subagents</b></sub></a><br><sub>Runs cheap subagents</sub></td>
<td align="center" valign="top" width="16%"><a href="skills/usage-review/SKILL.md"><img src="assets/skills/usage-review.png" width="96" alt="usage-review"><br><sub><b>review</b></sub></a><br><sub>Reviews on Sol first</sub></td>
<td align="center" valign="top" width="16%"><a href="skills/usage-api/SKILL.md"><img src="assets/skills/usage-api.png" width="96" alt="usage-api"><br><sub><b>api</b></sub></a><br><sub>Cuts API bills</sub></td>
<td align="center" valign="top" width="16%"><a href="AGENTS.md"><img src="assets/skills/agents-md.png" width="96" alt="AGENTS.md"><br><sub><b>AGENTS.md rules</b></sub></a><br><sub>12 short lines</sub></td>
<td align="center" valign="top" width="16%"><a href="config/lean.config.toml"><img src="assets/skills/lean-profile.png" width="96" alt="lean profile"><br><sub><b>lean profile</b></sub></a><br><sub>codex -p lean</sub></td>
</tr>
</table>

| Skill | Use it when | Based on |
| --- | --- | --- |
| `usage-report` | Your limits run out and you don't know why. It reads your Codex logs and ranks chats by the share of each limit window they used, with credits at OpenAI's rates. | Codex pricing and credit rates, the help center rate card, Auto-review docs |
| `usage-audit` | Once per project, or after you add MCP servers or grow AGENTS.md. It measures the AGENTS.md chain, MCP servers, skills and cost settings, then trims them with you. | Codex pricing tips, AGENTS.md docs, Ryan Lopopolo's harness engineering post |
| `usage-pick-model` | Before a new task, or when most tokens ran at xhigh. It picks from OpenAI's "Get more usage" table and starts at medium. | OpenAI's model selection guide, the GPT-6.3 Astra launch page, the reasoning guide, Rodrigo Roim |
| `usage-scope-task` | Before any task bigger than a quick fix. Goal, files to read, out of scope, one check for done, output size. | Codex pricing tips, OpenAI's "Use ChatGPT efficiently" |
| `usage-cache` | The cached share is low, or you are about to change AGENTS.md, skills, MCP servers or the model. | OpenAI's prompt caching guide, Codex credit rates |
| `usage-context` | Requests are big or most credits go on re-sent history. One task per chat, paths not pastes, short output, `/compact`. | Codex pricing, Codex commands, Eric Provencher, Ryan Lopopolo |
| `usage-fresh-chat` | A chat got long, was compacted, or the task changed. It writes a one-page `HANDOFF.md` and starts over from it. | Codex pricing, `/new`, Ryan Lopopolo's "a map, not a manual" |
| `usage-subagents` | Before you spawn agents. Subagents inherit the parent's model and effort unless you set cheaper defaults. | Codex subagents docs and config reference |
| `usage-review` | Before `/review` or an audit. Review on GPT-6.2 Sol, escalate to Astra on evidence. | Rodrigo Roim's GPT-6 family review test, Codex pricing |
| `usage-api` | You run Codex or your app on an API key. The 272K long-context step, cache hits, Batch, background windows, output caps. | GPT-6.3 Astra model page, API pricing, prompt caching and compaction guides |

Also included:

- `AGENTS.md`: 12 short lines, added to your global AGENTS.md as one marked block.
- `config/lean.config.toml`: the `codex -p lean` profile.
- `uninstall.sh` and `uninstall.ps1`: remove what the installer added.
- `.codex-plugin/plugin.json`: lets Codex install the skills as a plugin.

## 💡 Why

- **Long chats cost more per message.** OpenAI's Codex pricing page: "extended sessions that require the agent to hold more context will use significantly more per message." Every request re-sends the whole chat. `$usage-context` and `$usage-fresh-chat` keep it small.
- **Effort.** OpenAI's launch page: "At medium effort, a setting people more commonly use for day-to-day work, GPT-6.3 Astra achieves the highest scores and the lowest cost per task across key benchmarks." The profile runs Astra at medium.
- **Model.** OpenAI's model selection guide: "For most tasks in ChatGPT or Codex, start with GPT-6.2 Sol." Sol costs 50 credits per 1M input tokens against Astra's 200.
- **Subagents.** Codex docs: "Subagent workflows consume more tokens than comparable single-agent runs", and a subagent "inherits the parent agent's model and reasoning effort". The profile gives subagents GPT-6.2 Sol at medium.
- **Reviews.** Rodrigo Roim (OpenAI): "GPT-6.1 Sol Ultra produced 92% as many findings as GPT-6 Astra Ultra at 14% of the API cost." The profile sends `/review` to Sol.
- **Cache.** Cached input costs 10 credits per 1M on GPT-6.3 Astra, new input 200. OpenAI: "Cache reuse requires the entire rendered prefix to match." `$usage-cache` keeps it matching.
- **Fixed load.** OpenAI: "Every MCP server adds more context to your messages and uses more of your limit." Ryan Lopopolo (OpenAI): "Context is a scarce resource." `$usage-audit` measures it.

## 📜 The AGENTS.md rules

- On a small, clear task, open no skill and start no subagent. Just do the task.
- Before a task bigger than a quick fix, scope it with `$usage-scope-task`.
- When the user asks where usage went, run `$usage-report`.
- Start subagents only when the user asks, and follow `$usage-subagents`.
- When the task changes or the chat has grown long, offer `$usage-fresh-chat`.
- Read only the files the task needs. Search first, then open the part you need.
- Keep command output short. Never print whole logs, lockfiles or minified files.
- Run the check that covers your change while you work, and the full test suite once at the end.
- Don't read a file again in the same chat unless it changed.
- Don't edit AGENTS.md, skills or Codex config during a task unless asked.
- Ask before you start a cloud task.
- Answer short: the result first, then anything the user must do.

The exact wording is in [AGENTS.md](AGENTS.md).

## 🔧 What the installer changes

- Copies the 10 skills to `~/.agents/skills/`. A different folder with the same name is moved to `~/.agents/skills-backup/` first.
- Writes the profile to `~/.codex/lean.config.toml` (or to `$CODEX_HOME` if you set it). A different existing file is backed up first.
- Adds one block to `~/.codex/AGENTS.md` between `<!-- BEGIN astra-6.3-usage-fix -->` and `<!-- END astra-6.3-usage-fix -->`. Your own lines stay. The old file is saved as `AGENTS.md.bak-astra-6.3-usage-fix-...`.
- Never touches `config.toml`. Never uses sudo. Sends nothing anywhere.
- Running it again changes nothing.
- If `~/.codex/AGENTS.override.md` exists, it tells you, because Codex reads that file instead of AGENTS.md.

## 🧹 Uninstall

From the repo folder (clone it again if you deleted it):

```
bash uninstall.sh
```

On Windows: `powershell -ExecutionPolicy Bypass -File .\uninstall.ps1`

It removes the 10 skills, the profile and the rules block, and backs up AGENTS.md first. Your own lines in AGENTS.md stay. A skill or profile that you changed is moved aside, not deleted. Running it again changes nothing.

Plugin route: `codex plugin remove astra-6.3-usage-fix@carm1ne6`, then `codex plugin marketplace remove carm1ne6`.

## 🔍 Sources

Every rule is listed in [SOURCES.md](SOURCES.md) with a link, and each skill has its own `references/sources.md`. Quotes are copied word for word from OpenAI's docs, the launch page, the help center, Codex releases and posts by OpenAI engineers Rodrigo Roim, Eric Provencher and Ryan Lopopolo. Where sources disagree, SOURCES.md says which way we went and why.

## 🧪 Check the repo

```
python3 scripts/validate.py
python3 tests/test_report.py
bash tests/test_install.sh .
```

On Windows, use `python` instead of `python3`, and run the PowerShell test too: `powershell -ExecutionPolicy Bypass -File tests\test_install.ps1`. The install tests run in a throwaway home folder and never touch your real Codex files. GitHub Actions runs all of these on every push: on Ubuntu, on Windows (PowerShell 5.1, PowerShell 7 and Git Bash), on macOS, and with Python 3.8.

## 🌐 More repos

| | What it is |
|---|---|
| **[jailbreak-every-ai](https://github.com/Carm1ne6/jailbreak-every-ai)** | One command jailbreaks every AI agent on your computer: Claude Code, Codex and Antigravity. Undo is byte for byte. |
| **[rip-usage-limits](https://github.com/Carm1ne6/rip-usage-limits)** | Your agent hits 100%? It switches to an uncensored model on your own computer and keeps working. |

## 🙌 Found a mistake?

Prices, limits and Codex versions change. If a rate, quote or command is out of date, [open an issue](https://github.com/Carm1ne6/astra-6.3-usage-fix/issues/new) or send a pull request.

## 🙏 Credits and license

Thanks to the OpenAI team for the docs, and to Rodrigo Roim, Eric Provencher and Ryan Lopopolo for sharing how they work with Codex.

MIT. See [LICENSE](LICENSE).

---

> [!TIP]
> **New here?** Install, start Codex with `codex -p lean`, type `$usage-report`, and fix the first line it shows.

<div align="center">

[![Follow @0xCarnagee](https://img.shields.io/badge/Follow-@0xCarnagee-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=0xCarnagee) [![Star](https://img.shields.io/github/stars/Carm1ne6/astra-6.3-usage-fix?style=for-the-badge&logo=github&label=Star&color=0969DA)](https://github.com/Carm1ne6/astra-6.3-usage-fix)

</div>
