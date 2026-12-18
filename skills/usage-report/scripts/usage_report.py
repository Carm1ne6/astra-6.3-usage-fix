#!/usr/bin/env python3
"""Where did my Codex usage go?

Reads the session logs Codex keeps on this computer ($CODEX_HOME/sessions, by default
~/.codex/sessions) and shows which chats, models and reasoning efforts used the most of your
plan's usage limits, what they cost at OpenAI's Codex credit rates, and what to fix first.

Read-only: it opens the log files, changes nothing and sends nothing anywhere.
Python 3.8 or newer, no packages.

    python3 usage_report.py              # last 7 days
    python3 usage_report.py --days 30
    python3 usage_report.py --all --top 20
    python3 usage_report.py --json       # machine-readable
"""

import argparse
import datetime as dt
import glob
import json
import os
import sys

FIELDS = ("input_tokens", "cached_input_tokens", "cache_write_input_tokens",
          "output_tokens", "reasoning_output_tokens")

# Codex credits per 1M tokens at Standard speed: (input, cached input, output).
# From https://learn.chatgpt.com/docs/pricing, checked 2026-12-18. Fast costs 2x for these
# models, but the logs don't say which chats ran on Fast, so the report uses Standard rates.
RATES = {
    "gpt-6.3-astra": (200, 10, 1000),
    "gpt-6.2-astra": (200, 10, 1000),
    "gpt-6-astra": (250, 25, 1250),
    "gpt-6.2-sol": (50, 2.5, 250),
    "gpt-6.1-sol": (50, 2.5, 250),
    "gpt-6-sol": (50, 5, 250),
    "gpt-6.1-terra": (25, 1.25, 125),
    "gpt-6-luna": (2.5, 0.25, 12.5),
    "gpt-5.6-sol": (125, 12.5, 750),
    "gpt-5.6-terra": (50, 5, 300),
    "gpt-5.6-luna": (5, 0.5, 30),
}
# "ChatGPT plans exclude eligible Auto-review checks from Codex usage limits."
FREE_MODELS = ("codex-auto-review",)
HIGH_EFFORTS = ("xhigh", "max", "ultra")
BIG_TURN = 150_000        # input tokens in one request that we call a big context (our threshold)
API_PRICE_STEP = 272_000  # API only: above this GPT-6.3 Astra bills the whole request at long-context rates
WINDOWS = {300: "5-hour", 10080: "weekly"}
SAME_WINDOW_SECONDS = 1800  # two resets_at closer than this are the same window


def parse_args(argv):
    p = argparse.ArgumentParser(description="Show where your Codex tokens and usage limits went.")
    p.add_argument("--days", type=int, default=7, help="look back this many days (default 7)")
    p.add_argument("--all", action="store_true", help="read every log, ignore --days")
    p.add_argument("--top", type=int, default=10, help="how many chats to list (default 10)")
    p.add_argument("--codex-home",
                   default=os.environ.get("CODEX_HOME") or os.path.join(os.path.expanduser("~"), ".codex"),
                   help="Codex home folder (default $CODEX_HOME or ~/.codex)")
    p.add_argument("--json", action="store_true", help="print JSON instead of the report")
    return p.parse_args(argv)


def ts(s):
    if not isinstance(s, str) or not s:
        return None
    try:
        t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def zero():
    return {k: 0 for k in FIELDS}


def add(a, b):
    for k in FIELDS:
        try:
            a[k] += int((b or {}).get(k) or 0)
        except (TypeError, ValueError):
            pass


def size(t):
    return t["input_tokens"] + t["output_tokens"]


def rate_for(model):
    m = (model or "").lower()
    if m in RATES:
        return RATES[m]
    for slug in sorted(RATES, key=len, reverse=True):  # "gpt-6.3-astra-2026-12-01" and the like
        if m.startswith(slug):
            return RATES[slug]
    return None


def credits(model, t):
    """(re-sent context, new input, output) credits for one bucket of tokens."""
    if (model or "") in FREE_MODELS:
        return (0.0, 0.0, 0.0)
    r = rate_for(model)
    if not r:
        return None
    cached = t["cached_input_tokens"]
    fresh = max(0, t["input_tokens"] - cached)
    return (cached * r[1] / 1e6, fresh * r[0] / 1e6, t["output_tokens"] * r[2] / 1e6)


def read_session(path):
    """One rollout file -> totals, tokens per model/effort, limit snapshots and flags.
    Returns None for files with no token usage (imported histories, empty starts)."""
    s = {"file": path, "id": None, "start": None, "end": None, "cwd": "", "kind": "chat",
         "tokens": zero(), "by_me": {}, "turns": 0, "big_turns": 0, "over_step": 0,
         "max_input": 0, "compactions": 0, "models": set(), "efforts": set(),
         "limits": [], "plan": None, "limit_used": {}}
    model, effort = "unknown", "default"
    prev_total = None
    try:
        fh = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return None
    with fh:
        for line in fh:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if not isinstance(d, dict):
                continue
            t = d.get("type")
            p = d.get("payload") if isinstance(d.get("payload"), dict) else {}
            when = ts(d.get("timestamp"))
            if when:
                s["start"] = s["start"] or when
                s["end"] = when
            if t == "session_meta":
                s["id"] = p.get("id") or p.get("session_id")
                s["cwd"] = p.get("cwd") or ""
                src = p.get("source")
                if isinstance(src, dict) and "subagent" in src:
                    sub = src.get("subagent")
                    other = sub.get("other") if isinstance(sub, dict) else None
                    s["kind"] = "auto-review" if other == "guardian" else "subagent"
                elif p.get("originator") == "codex_exec":
                    s["kind"] = "exec"
                if p.get("parent_thread_id") and s["kind"] in ("chat", "exec"):
                    s["kind"] = "subagent"
            elif t == "turn_context":
                model = p.get("model") or model
                effort = p.get("effort") or p.get("reasoning_effort") or "default"
                s["models"].add(model)
                s["efforts"].add(effort)
            elif t == "compacted":
                s["compactions"] += 1
            elif t == "event_msg" and p.get("type") == "token_count":
                info = p.get("info") or {}
                total = info.get("total_token_usage")
                if total is not None and total != prev_total:
                    prev_total = total
                    last = info.get("last_token_usage") or {}
                    if any(last.get(k) for k in FIELDS):
                        add(s["tokens"], last)
                        add(s["by_me"].setdefault((model, effort), zero()), last)
                        inp = int(last.get("input_tokens") or 0)
                        s["turns"] += 1
                        s["max_input"] = max(s["max_input"], inp)
                        s["big_turns"] += inp > BIG_TURN
                        s["over_step"] += inp > API_PRICE_STEP
                rl = p.get("rate_limits")
                if isinstance(rl, dict) and when:
                    s["plan"] = rl.get("plan_type") or s["plan"]
                    for key in ("primary", "secondary"):
                        w = rl.get(key)
                        if isinstance(w, dict) and w.get("used_percent") is not None:
                            s["limits"].append((when, w.get("window_minutes"), w.get("resets_at"),
                                                float(w["used_percent"]), rl))
    if not s["turns"]:
        return None
    return s


def attribute_limits(sessions):
    """Codex reports the account-wide window after each request. Walk every snapshot from every
    chat in time order and give each rise to the chat whose request saw it, so chats that ran at
    the same time don't count the same rise twice. A new window only sets a new baseline."""
    events = []
    for i, s in enumerate(sessions):
        for (when, mins, reset, used, _rl) in s["limits"]:
            events.append((when, i, mins, reset, used))
    events.sort(key=lambda e: (e[0], e[1]))
    last = {}
    for when, i, mins, reset, used in events:
        try:
            reset = int(reset)
        except (TypeError, ValueError):
            continue
        old = last.get(mins)
        u = sessions[i]["limit_used"]
        if old is None:
            last[mins] = (reset, used)  # first sight: what was used before the logs isn't ours to place
        elif abs(reset - old[0]) <= SAME_WINDOW_SECONDS:  # resets_at jitters by a few seconds
            if used > old[1]:
                u[mins] = u.get(mins, 0.0) + used - old[1]
                last[mins] = (old[0], used)
        elif reset > old[0]:  # a new window began; what it shows so far came from this request
            u[mins] = u.get(mins, 0.0) + used
            last[mins] = (reset, used)
    latest = None
    for s in sessions:
        for (when, mins, reset, used, rl) in s["limits"]:
            if latest is None or when > latest[0]:
                latest = (when, rl)
    return latest


def collect(args):
    root = os.path.join(args.codex_home, "sessions")
    files = sorted(glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True))
    cutoff = None if args.all else dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=args.days)
    sessions, skipped = [], 0
    for f in files:
        s = read_session(f)
        if s is None:
            skipped += 1
            continue
        if cutoff and (s["end"] is None or s["end"] < cutoff):
            continue
        sessions.append(s)
    latest = attribute_limits(sessions)
    for s in sessions:
        s["credits"] = [0.0, 0.0, 0.0]
        s["unpriced"] = 0
        for (m, e), v in s["by_me"].items():
            c = credits(m, v)
            if c is None:
                s["unpriced"] += size(v)
            else:
                for j in range(3):
                    s["credits"][j] += c[j]
    return root, files, sessions, skipped, latest


def summarize(sessions):
    tot = zero()
    by_me, by_kind = {}, {}
    cr = [0.0, 0.0, 0.0]
    for s in sessions:
        add(tot, s["tokens"])
        for k, v in s["by_me"].items():
            add(by_me.setdefault(k, zero()), v)
        add(by_kind.setdefault(s["kind"], zero()), s["tokens"])
        for j in range(3):
            cr[j] += s["credits"][j]
    return tot, by_me, by_kind, cr


def human(n):
    n = float(n)
    for unit, sz in (("B", 1e9), ("M", 1e6), ("k", 1e3)):
        if abs(n) >= sz:
            return ("%.1f" % (n / sz)).rstrip("0").rstrip(".") + unit
    return ("%.0f" % n) if n >= 10 or n == 0 else ("%.1f" % n)


def pct(a, b):
    return 100.0 * a / b if b else 0.0


def local(t):
    return t.astimezone() if t else None


def findings(sessions, tot, by_me, by_kind, cr):
    """Biggest problems first. Thresholds are ours; the advice behind each line is in SOURCES.md."""
    out = []
    all_tok = size(tot)
    all_cr = sum(cr)
    if not all_tok:
        return out
    hi = sum(size(v) for (m, e), v in by_me.items() if e in HIGH_EFFORTS)
    if pct(hi, all_tok) >= 30:
        out.append((pct(hi, all_tok),
                    "%.0f%% of your tokens ran at xhigh or above. OpenAI's launch page says GPT-6.3 Astra at medium "
                    "gets the lowest cost per task. Start at medium, go up only when a task fails: $usage-pick-model"
                    % pct(hi, all_tok)))
    if all_cr and pct(cr[0], all_cr) >= 35:
        out.append((pct(cr[0], all_cr),
                    "%.0f%% of your credits went on re-sending chat history (cached input). Cached tokens are cheap, "
                    "but every request re-sends the whole chat. Start new chats from a short handoff: $usage-context"
                    % pct(cr[0], all_cr)))
    cache = pct(tot["cached_input_tokens"], tot["input_tokens"])
    if tot["input_tokens"] and cache < 70:
        out.append((100 - cache,
                    "Only %.0f%% of your input was cached. Cached input costs 1/20 of new input. Keep AGENTS.md, MCP "
                    "servers and the model fixed while a chat runs: $usage-cache" % cache))
    big = sum(s["big_turns"] for s in sessions)
    turns = sum(s["turns"] for s in sessions)
    if big and pct(big, turns) >= 10:
        out.append((pct(big, turns),
                    "%d of %d requests carried more than %s tokens of context. Trim what goes into the chat and "
                    "compact sooner: $usage-context" % (big, turns, human(BIG_TURN))))
    sub = sum(size(v) for k, v in by_kind.items() if k == "subagent")
    if pct(sub, all_tok) >= 20:
        out.append((pct(sub, all_tok),
                    "%.0f%% of your tokens went to subagents. OpenAI says subagent workflows use more tokens than one "
                    "agent. Give them a cheaper model: $usage-subagents" % pct(sub, all_tok)))
    comp = [s for s in sessions if s["compactions"]]
    if comp:
        out.append((8 + len(comp),
                    "%d chat(s) ran long enough to be compacted. Move long work to a fresh chat with a short "
                    "handoff: $usage-fresh-chat" % len(comp)))
    over = sum(s["over_step"] for s in sessions)
    if over:
        out.append((5 + min(over, 20),
                    "%d request(s) went past %s input tokens. If you use an API key, GPT-6.3 Astra bills the whole "
                    "request at the higher long-context rate past that point: $usage-api" % (over, human(API_PRICE_STEP))))
    out.sort(key=lambda x: -x[0])
    return [t for _, t in out]


def share(v):
    if v is None:
        return "-"
    return ("%.0f" % v) if v < 100 else ("%.1fx" % (v / 100.0))


def limit_line(rl):
    bits = []
    for key in ("primary", "secondary"):
        x = rl.get(key)
        if isinstance(x, dict) and x.get("used_percent") is not None:
            reset = ""
            if x.get("resets_at"):
                try:
                    reset = ", resets %s" % dt.datetime.fromtimestamp(int(x["resets_at"])).strftime("%a %b %d %H:%M")
                except (OverflowError, OSError, ValueError):
                    pass
            name = WINDOWS.get(x.get("window_minutes"), "%s-min" % x.get("window_minutes"))
            bits.append("%s window %.0f%% used%s" % (name, float(x["used_percent"]), reset))
    return "; ".join(bits)


def report(args, root, files, sessions, skipped, latest):
    w = sys.stdout.write
    if not files:
        w("No Codex session logs in %s\nUse Codex once, or pass --codex-home.\n" % root)
        return
    if not sessions:
        w("No Codex chats with token data in the last %d days. Try --days 30 or --all.\n" % args.days)
        return
    tot, by_me, by_kind, cr = summarize(sessions)
    first = min(s["start"] for s in sessions if s["start"])
    last = max(s["end"] for s in sessions if s["end"])
    span = "all logs" if args.all else "last %d days" % args.days
    w("\nCODEX USAGE, %s: %d chats, %s to %s\n" % (span, len(sessions), local(first).strftime("%b %d"),
                                                 local(last).strftime("%b %d")))
    if latest:
        w("Plan: %s. After your last request (%s): %s\n" % (latest[1].get("plan_type") or "?",
                                                           local(latest[0]).strftime("%b %d %H:%M"),
                                                           limit_line(latest[1]) or "no limit data"))

    all_cr = sum(cr)
    w("\nWHERE THE CREDITS WENT (OpenAI's Codex rate card, Standard speed)\n")
    w("  %-34s %10s  %3.0f%%\n" % ("re-sent chat history (cached input)", human(cr[0]), pct(cr[0], all_cr)))
    w("  %-34s %10s  %3.0f%%\n" % ("new input", human(cr[1]), pct(cr[1], all_cr)))
    w("  %-34s %10s  %3.0f%%   (reasoning is %.0f%% of output tokens)\n"
      % ("output", human(cr[2]), pct(cr[2], all_cr), pct(tot["reasoning_output_tokens"], tot["output_tokens"])))
    w("  %-34s %10s\n" % ("total credits", human(all_cr)))
    w("  tokens: %s input (%.0f%% cached), %s output\n"
      % (human(tot["input_tokens"]), pct(tot["cached_input_tokens"], tot["input_tokens"]), human(tot["output_tokens"])))

    w("\nBY MODEL AND EFFORT\n")
    rows = []
    for (m, e), v in by_me.items():
        c = credits(m, v)
        rows.append((sum(c) if c else -1, m, e, v))
    for c, m, e, v in sorted(rows, key=lambda r: (-r[0], -size(r[3]))):
        note = "  not counted (Auto-review)" if m in FREE_MODELS else ("  no rate known" if c < 0 else "")
        w("  %-20s %-8s %8s tokens %9s credits %4.0f%%%s\n"
          % (m, e, human(size(v)), human(max(c, 0)), pct(max(c, 0), all_cr), note))

    ranked = sorted(sessions, key=lambda s: (s["limit_used"].get(300, 0.0), s["limit_used"].get(10080, 0.0),
                                             sum(s["credits"])), reverse=True)[: args.top]
    w("\nTOP CHATS (by 5-hour limit used, then weekly, then credits)\n")
    w("  %-12s %-20s %-22s %8s %8s %6s %5s %6s %4s\n"
      % ("started", "folder", "model / effort", "tokens", "credits", "cached", "5h%", "week%", "comp"))
    for s in ranked:
        folder = os.path.basename(s["cwd"].rstrip("\\/")) or "?"
        tag = "" if s["kind"] == "chat" else " [%s]" % s["kind"]
        me = "%s %s" % (",".join(sorted(m for m in s["models"] if m)) or "?", "/".join(sorted(s["efforts"])) or "?")
        u = s["limit_used"]
        w("  %-12s %-20s %-22s %8s %8s %5.0f%% %5s %6s %4d\n" % (
            local(s["start"]).strftime("%b %d %H:%M") if s["start"] else "?",
            (folder + tag)[:20], me[:22], human(size(s["tokens"])), human(sum(s["credits"])),
            pct(s["tokens"]["cached_input_tokens"], s["tokens"]["input_tokens"]),
            share(u.get(300)), share(u.get(10080)),
            s["compactions"]))
    w("  5h% and week% = how much of each limit window this chat's requests used. 2.5x means two and a half\n"
      "  whole windows over the chat's life. Close, not exact: usage on other devices, in ChatGPT or in\n"
      "  cloud tasks moves the same windows.\n")

    tips = findings(sessions, tot, by_me, by_kind, cr)
    w("\nWHAT TO FIX FIRST\n")
    if not tips:
        w("  Nothing stands out. Your usage already follows the playbook.\n")
    for i, t in enumerate(tips, 1):
        w("  %d. %s\n" % (i, t))
    if skipped:
        w("\n(%d log files had no token data, for example imported or empty chats, and were skipped.)\n" % skipped)
    w("Read-only. Nothing left this computer.\n\n")


def as_json(args, root, files, sessions, skipped, latest):
    tot, by_me, by_kind, cr = summarize(sessions)
    out = {
        "codex_home": args.codex_home, "log_files": len(files), "skipped_files": skipped,
        "chats": len(sessions), "days": None if args.all else args.days,
        "tokens": tot,
        "credits": {"resent_history": round(cr[0], 2), "new_input": round(cr[1], 2),
                    "output": round(cr[2], 2), "total": round(sum(cr), 2)},
        "by_model_effort": [dict(model=m, effort=e, **v) for (m, e), v in
                            sorted(by_me.items(), key=lambda kv: -size(kv[1]))],
        "by_kind": by_kind,
        "latest_limits": latest[1] if latest else None,
        "chats_ranked": [{
            "id": s["id"], "start": s["start"].isoformat() if s["start"] else None, "cwd": s["cwd"],
            "kind": s["kind"], "models": sorted(m for m in s["models"] if m), "efforts": sorted(s["efforts"]),
            "tokens": s["tokens"], "credits": round(sum(s["credits"]), 2),
            "limit_used_percent": {WINDOWS.get(k, str(k)): round(v, 1) for k, v in s["limit_used"].items()},
            "compactions": s["compactions"], "max_input_tokens": s["max_input"], "turns": s["turns"],
        } for s in sorted(sessions, key=lambda s: -sum(s["credits"]))[: args.top]],
        "fix_first": findings(sessions, tot, by_me, by_kind, cr),
    }
    json.dump(out, sys.stdout, indent=2, default=str)
    sys.stdout.write("\n")


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (ValueError, OSError):
            pass
    root, files, sessions, skipped, latest = collect(args)
    (as_json if args.json else report)(args, root, files, sessions, skipped, latest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
