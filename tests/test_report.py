#!/usr/bin/env python3
"""Tests for usage_report.py and usage_audit.py on made-up Codex logs. Run: python3 tests/test_report.py"""
import io
import json
import os
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "usage-report" / "scripts"))
sys.path.insert(0, str(ROOT / "skills" / "usage-audit" / "scripts"))
import usage_audit  # noqa: E402
import usage_report  # noqa: E402

failures = []
R1, R2, W1 = 1_900_000_000, 1_900_020_000, 1_900_500_000  # resets_at values (epoch seconds)


def check(ok, label, detail=""):
    print(("PASS " if ok else "FAIL ") + label + ("" if ok or not detail else ": " + str(detail)))
    if not ok:
        failures.append(label)


def usage(inp, cached, out, reasoning=0):
    return {"input_tokens": inp, "cached_input_tokens": cached, "output_tokens": out,
            "reasoning_output_tokens": reasoning, "total_tokens": inp + out}


def limits(p_used, p_reset, w_used=None):
    rl = {"limit_id": "codex", "plan_type": "plus",
          "primary": {"used_percent": p_used, "window_minutes": 300, "resets_at": p_reset}}
    rl["secondary"] = ({"used_percent": w_used, "window_minutes": 10080, "resets_at": W1}
                       if w_used is not None else None)
    return rl


def tc(ts, total, last, rl=None):
    return {"timestamp": ts, "type": "event_msg",
            "payload": {"type": "token_count", "info": {"total_token_usage": total, "last_token_usage": last},
                        "rate_limits": rl}}


def write(folder, name, lines):
    p = folder / name
    p.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")


def make_logs(home):
    day = home / "sessions" / "2026" / "12" / "17"
    day.mkdir(parents=True)
    a1, a3 = usage(100_000, 80_000, 2_000, 1_000), usage(120_000, 110_000, 3_000)
    write(day, "rollout-a.jsonl", [
        {"timestamp": "2026-12-17T10:00:00Z", "type": "session_meta",
         "payload": {"id": "A", "cwd": "/w/app", "source": "cli", "originator": "codex_cli_rs"}},
        {"timestamp": "2026-12-17T10:00:01Z", "type": "turn_context", "payload": {"model": "gpt-6.3-astra", "effort": "xhigh"}},
        tc("2026-12-17T10:00:10Z", a1, a1, limits(10, R1, 5)),
        tc("2026-12-17T10:00:11Z", a1, a1, limits(10, R1, 5)),          # duplicate total: skipped
        tc("2026-12-17T10:05:00Z", usage(220_000, 190_000, 5_000, 1_000), a3, limits(30, R1 + 1, 7)),  # resets_at jitter
        tc("2026-12-17T10:07:00Z", usage(220_000, 190_000, 5_000, 1_000), a3, limits(38, R1)),       # stale, lower
        {"timestamp": "2026-12-17T10:09:00Z", "type": "compacted", "payload": {}},
        tc("2026-12-17T15:10:00Z", usage(220_000, 190_000, 5_000, 1_000), a3, limits(3, R2)),        # same total: skip tokens
    ])
    b = usage(50_000, 40_000, 1_000)
    write(day, "rollout-b.jsonl", [
        {"timestamp": "2026-12-17T10:06:00Z", "type": "session_meta",
         "payload": {"id": "B", "cwd": "/w/tool", "originator": "codex_exec"}},
        {"timestamp": "2026-12-17T10:06:01Z", "type": "turn_context", "payload": {"model": "gpt-6.2-sol", "effort": "medium"}},
        tc("2026-12-17T10:06:30Z", b, b, limits(40, R1)),
        tc("2026-12-17T10:08:00Z", usage(50_000, 40_000, 1_000), usage(0, 0, 0), limits(45, R1)),
    ])
    c = usage(20_000, 5_000, 200)
    write(day, "rollout-c.jsonl", [
        {"timestamp": "2026-12-17T10:01:00Z", "type": "session_meta",
         "payload": {"id": "C", "cwd": "/w/app", "source": {"subagent": {"other": "guardian"}}}},
        {"timestamp": "2026-12-17T10:01:01Z", "type": "turn_context", "payload": {"model": "codex-auto-review", "effort": "low"}},
        tc("2026-12-17T10:01:30Z", c, c),
    ])
    write(day, "rollout-d.jsonl", [  # an imported chat: no token data
        {"timestamp": "2026-12-17T09:00:00Z", "type": "session_meta", "payload": {"id": "D", "cwd": "/w/old"}},
        tc("2026-12-17T09:00:01Z", {"total_tokens": 9000}, {"total_tokens": 9000}),
    ])
    (day / "notes.txt").write_text("not a log", encoding="utf-8")
    (day / "rollout-broken.jsonl").write_text("{not json\n", encoding="utf-8")


def run_json(home):
    buf = io.StringIO()
    with redirect_stdout(buf):
        usage_report.main(["--all", "--json", "--codex-home", str(home)])
    return json.loads(buf.getvalue())


def test_report():
    with tempfile.TemporaryDirectory() as t:
        home = Path(t)
        make_logs(home)
        d = run_json(home)
        check(d["chats"] == 3, "three chats with token data", d["chats"])
        check(d["skipped_files"] == 2, "imported and broken logs are skipped", d["skipped_files"])
        by = {c["id"]: c for c in d["chats_ranked"]}
        a, b, c = by.get("A"), by.get("B"), by.get("C")
        check(a and a["tokens"]["input_tokens"] == 220_000, "duplicate token events are counted once", a and a["tokens"])
        check(a and abs(a["credits"] - 12.9) < 1e-6, "GPT-6.3 Astra credits match the rate card", a and a["credits"])
        check(b and abs(b["credits"] - 0.85) < 1e-6, "GPT-6.2 Sol credits match the rate card", b and b["credits"])
        check(c and c["credits"] == 0, "Auto-review costs 0 credits", c and c["credits"])
        check(a and a["kind"] == "chat" and b["kind"] == "exec" and c["kind"] == "auto-review", "chat kinds")
        a5 = (a or {}).get("limit_used_percent", {}).get("5-hour")
        b5 = (b or {}).get("limit_used_percent", {}).get("5-hour")
        check(a5 == 23.0, "5-hour share: rises in the same window plus the new window", a5)
        check(b5 == 15.0, "5-hour share: concurrent chat gets only its own rises", b5)
        check(a and a["compactions"] == 1, "compactions counted")
        check(abs(d["credits"]["total"] - 13.75) < 1e-6, "total credits", d["credits"])
        check(any("$usage-pick-model" in x for x in d["fix_first"]), "xhigh share is flagged")

        buf = io.StringIO()
        with redirect_stdout(buf):
            usage_report.main(["--all", "--codex-home", str(home)])
        txt = buf.getvalue()
        check("WHAT TO FIX FIRST" in txt and "%%" not in txt, "text report prints cleanly")
        check("5-hour window 3% used" in txt, "header shows the latest limits", txt.splitlines()[2:4])

        buf = io.StringIO()
        with redirect_stdout(buf):
            usage_report.main(["--codex-home", str(home / "nowhere")])
        check("No Codex session logs" in buf.getvalue(), "no logs: a clear message")


def test_cli_runs():
    with tempfile.TemporaryDirectory() as t:
        make_logs(Path(t))
        script = ROOT / "skills" / "usage-report" / "scripts" / "usage_report.py"
        r = subprocess.run([sys.executable, str(script), "--all", "--codex-home", t],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        check(r.returncode == 0 and b"CODEX USAGE" in r.stdout, "report runs as a script", r.stderr[-300:])


def test_audit():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        home, proj = t / "codex", t / "proj"
        (proj / ".git").mkdir(parents=True)
        (proj / "sub").mkdir()
        home.mkdir()
        (home / "AGENTS.md").write_text("global rule\n" * 150, encoding="utf-8")
        (proj / "AGENTS.md").write_text("root rule\n", encoding="utf-8")
        (proj / "sub" / "AGENTS.override.md").write_text("sub rule\n", encoding="utf-8")
        (proj / "sub" / "AGENTS.md").write_text("ignored\n", encoding="utf-8")
        (home / "config.toml").write_text(
            'model = "gpt-6.3-astra"\nmodel_reasoning_effort = "xhigh"\nservice_tier = "fast"\n'
            '[mcp_servers.docs]\ncommand = "x"\n[mcp_servers.old]\ncommand = "y"\nenabled = false\n',
            encoding="utf-8")
        r = usage_audit.audit(usage_audit.parse_args(["--project", str(proj / "sub"), "--codex-home", str(home)]))
        paths = [Path(f["path"]).name for f in r["agents_md"]]
        check(paths == ["AGENTS.md", "AGENTS.md", "AGENTS.override.md"], "AGENTS.md chain follows Codex's order", paths)
        check(r["agents_md_loaded_lines"] == 152, "chain line count", r["agents_md_loaded_lines"])
        tips = " ".join(r["fix_first"])
        check("1 MCP server(s) are on: docs" in tips, "only enabled MCP servers are flagged")
        check("2x" in tips and "xhigh" in tips, "Fast and xhigh are flagged")
        check("default_subagent_model" in tips and "review_model" in tips, "missing subagent and review models flagged")


if __name__ == "__main__":
    test_report()
    test_cli_runs()
    test_audit()
    print("\n%d failed" % len(failures) if failures else "\nall tests passed")
    sys.exit(1 if failures else 0)
