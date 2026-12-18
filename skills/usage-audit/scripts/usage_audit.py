#!/usr/bin/env python3
"""What does every Codex request carry before you type a word?

Measures the fixed load of your setup: the AGENTS.md chain Codex builds for a project folder,
your skills, your MCP servers, and the config settings that change how much each request costs.

Read-only: it reads files, changes nothing and sends nothing anywhere.
Python 3.8 or newer, no packages.

    python3 usage_audit.py                   # the current folder as the project
    python3 usage_audit.py --project ~/code/app
    python3 usage_audit.py --json
"""

import argparse
import json
import os
import re
import sys

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    tomllib = None

HIGH_EFFORTS = ("xhigh", "max", "ultra")
DEFAULT_DOC_MAX = 32 * 1024
BYTES_PER_TOKEN = 4  # rough rule for English text and code; good enough to compare, not to bill
AGENTS_LINES_MAP = 100  # Lopopolo: an AGENTS.md of "roughly 100 lines" that serves as a map


def parse_args(argv):
    p = argparse.ArgumentParser(description="Measure what every Codex request carries.")
    p.add_argument("--project", default=os.getcwd(), help="project folder to check (default: current folder)")
    p.add_argument("--codex-home",
                   default=os.environ.get("CODEX_HOME") or os.path.join(os.path.expanduser("~"), ".codex"),
                   help="Codex home folder (default $CODEX_HOME or ~/.codex)")
    p.add_argument("--json", action="store_true", help="print JSON instead of the report")
    return p.parse_args(argv)


def read_text(path):
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8", errors="replace")
    except OSError:
        return None


def mini_toml(text):
    """Small fallback for Python < 3.11: tables, and key = string / number / bool / [list of strings]."""
    data, cur = {}, None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^\[\s*([^\]]+?)\s*\]$", line)
        if m:
            cur = data
            for part in re.findall(r'"[^"]*"|[^.]+', m.group(1)):
                cur = cur.setdefault(part.strip().strip('"'), {})
            continue
        m = re.match(r'^("?[\w.-]+"?)\s*=\s*(.+?)\s*(#.*)?$', line)
        if not m:
            continue
        key, val = m.group(1).strip('"'), m.group(2).strip()
        if val.startswith('"') and val.endswith('"'):
            val = val[1:-1]
        elif val in ("true", "false"):
            val = val == "true"
        elif re.match(r"^-?\d+(_\d+)*$", val):
            val = int(val.replace("_", ""))
        elif val.startswith("["):
            val = re.findall(r'"([^"]*)"', val)
        target = data if cur is None else cur
        target[key] = val
    return data


def load_toml(path):
    text = read_text(path)
    if text is None:
        return None, None
    try:
        return (tomllib.loads(text) if tomllib else mini_toml(text)), None
    except Exception as e:  # a broken config is worth reporting, not crashing on
        return {}, str(e)


def git_root(start):
    cur = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def agents_chain(codex_home, project, cfg):
    """The files Codex would load, in its documented order: one global file, then one per folder
    from the project root down to the working folder, until project_doc_max_bytes is reached."""
    limit = cfg.get("project_doc_max_bytes") or DEFAULT_DOC_MAX
    fallbacks = cfg.get("project_doc_fallback_filenames") or []
    files = []
    for name in ("AGENTS.override.md", "AGENTS.md"):
        p = os.path.join(codex_home, name)
        t = read_text(p)
        if t and t.strip():
            files.append(("global", p, len(t.encode("utf-8")), len(t.splitlines())))
            break
    root = git_root(project)
    folders = []
    if root:
        rel = os.path.relpath(os.path.abspath(project), root)
        folders.append(root)
        if rel != ".":
            cur = root
            for part in rel.split(os.sep):
                cur = os.path.join(cur, part)
                folders.append(cur)
    else:
        folders.append(os.path.abspath(project))
    for d in folders:
        for name in ["AGENTS.override.md", "AGENTS.md"] + list(fallbacks):
            p = os.path.join(d, name)
            t = read_text(p)
            if t and t.strip():
                files.append(("project", p, len(t.encode("utf-8")), len(t.splitlines())))
                break
    total, loaded = 0, []
    for scope, p, size, lines in files:
        if scope == "project" and total >= limit:
            loaded.append((scope, p, size, lines, False))
            continue
        total += size
        loaded.append((scope, p, size, lines, True))
    return loaded, limit, root


def skills(codex_home, project, root):
    places = [os.path.join(os.path.expanduser("~"), ".agents", "skills"), os.path.join(codex_home, "skills")]
    cur = os.path.abspath(project)
    stop = root or cur
    while True:
        places.append(os.path.join(cur, ".agents", "skills"))
        if cur == stop or os.path.dirname(cur) == cur:
            break
        cur = os.path.dirname(cur)
    found, seen = [], set()
    for base in places:
        if not os.path.isdir(base) or os.path.abspath(base) in seen:
            continue
        seen.add(os.path.abspath(base))
        for name in sorted(os.listdir(base)):
            md = os.path.join(base, name, "SKILL.md")
            if os.path.isfile(md):
                found.append((base, name))
    return found


def mcp_servers(cfg):
    out = []
    for sid, s in (cfg.get("mcp_servers") or {}).items():
        if not isinstance(s, dict):
            continue
        out.append({
            "id": sid,
            "enabled": s.get("enabled", True) is not False,
            "enabled_tools": s.get("enabled_tools"),
            "disabled_tools": s.get("disabled_tools"),
        })
    return out


def tokens(n_bytes):
    return int(round(n_bytes / float(BYTES_PER_TOKEN)))


def audit(args):
    codex_home = args.codex_home
    cfg_path = os.path.join(codex_home, "config.toml")
    cfg, cfg_err = load_toml(cfg_path)
    cfg = cfg or {}
    chain, limit, root = agents_chain(codex_home, args.project, cfg)
    sk = skills(codex_home, args.project, root)
    mcp = mcp_servers(cfg)
    agents = cfg.get("agents") or {}
    profiles = sorted(f for f in os.listdir(codex_home) if f.endswith(".config.toml")) if os.path.isdir(codex_home) else []
    settings = {
        "model": cfg.get("model"),
        "model_reasoning_effort": cfg.get("model_reasoning_effort"),
        "service_tier": cfg.get("service_tier"),
        "web_search": cfg.get("web_search"),
        "review_model": cfg.get("review_model"),
        "agents.default_subagent_model": agents.get("default_subagent_model"),
        "agents.default_subagent_reasoning_effort": agents.get("default_subagent_reasoning_effort"),
        "agents.max_concurrent_threads_per_session": agents.get("max_concurrent_threads_per_session"),
        "model_auto_compact_token_limit": cfg.get("model_auto_compact_token_limit"),
        "tool_output_token_limit": cfg.get("tool_output_token_limit"),
    }
    loaded_bytes = sum(size for _, _, size, _, used in chain if used)
    loaded_lines = sum(lines for _, _, _, lines, used in chain if used)
    on = [m for m in mcp if m["enabled"]]

    tips = []
    if loaded_lines > AGENTS_LINES_MAP:
        tips.append("Your AGENTS.md chain is %d lines (about %d tokens) and rides along on every request. OpenAI "
                    "engineers keep it to roughly 100 lines as a map with pointers. Trim it with the steps in this skill."
                    % (loaded_lines, tokens(loaded_bytes)))
    if any(not used for *_, used in chain):
        tips.append("Some AGENTS.md files are past project_doc_max_bytes (%d bytes) and are not loaded at all." % limit)
    if on:
        tips.append("%d MCP server(s) are on: %s. OpenAI: every MCP server adds more context to your messages. Turn "
                    "off the ones this project doesn't use (enabled = false) or list only the tools you need "
                    "(enabled_tools)." % (len(on), ", ".join(m["id"] for m in on)))
    if str(settings["service_tier"]).lower() in ("fast", "priority"):
        tips.append("service_tier is fast: every GPT-6.3 Astra request costs 2x. Remove the line to go back to Standard.")
    if str(settings["model_reasoning_effort"]).lower() in HIGH_EFFORTS:
        tips.append("Default effort is %s. OpenAI's launch page: GPT-6.3 Astra at medium has the lowest cost per "
                    "task. Default to medium and raise it per task: $usage-pick-model" % settings["model_reasoning_effort"])
    if str(settings["web_search"]).lower() == "live":
        tips.append('web_search is "live". Retrieval affects usage; "cached" is Codex\'s default.')
    if not settings["agents.default_subagent_model"]:
        tips.append("No agents.default_subagent_model: subagents inherit this chat's model and effort. "
                    "See $usage-subagents.")
    if not settings["review_model"]:
        tips.append("No review_model: /review runs on the session model. See $usage-review.")
    if len(sk) > 40:
        tips.append("%d skills are installed. Codex 0.176+ lists only names and locations, but each still adds a "
                    "line to every request. Remove the ones you never call." % len(sk))
    return {
        "codex_home": codex_home, "config": cfg_path if os.path.isfile(cfg_path) else None, "config_error": cfg_err,
        "project": os.path.abspath(args.project), "project_root": root,
        "agents_md": [{"scope": s, "path": p, "bytes": b, "lines": n, "loaded": u} for s, p, b, n, u in chain],
        "agents_md_loaded_bytes": loaded_bytes, "agents_md_loaded_lines": loaded_lines,
        "agents_md_tokens_about": tokens(loaded_bytes), "project_doc_max_bytes": limit,
        "skills": [{"folder": b, "name": n} for b, n in sk],
        "mcp_servers": mcp, "settings": settings, "profiles": profiles, "fix_first": tips,
    }


def report(r):
    w = sys.stdout.write
    w("\nWHAT EVERY CODEX REQUEST CARRIES\nProject: %s\n" % r["project"])
    if r["config_error"]:
        w("Could not parse %s: %s\n" % (r["config"], r["config_error"]))
    w("\nAGENTS.md CHAIN (sent with every request)\n")
    if not r["agents_md"]:
        w("  none found\n")
    for f in r["agents_md"]:
        w("  %-7s %6d bytes %5d lines  %s%s\n" % (f["scope"], f["bytes"], f["lines"], f["path"],
                                                   "" if f["loaded"] else "  (past the size limit, not loaded)"))
    w("  total loaded: %d lines, about %d tokens (limit %d bytes)\n"
      % (r["agents_md_loaded_lines"], r["agents_md_tokens_about"], r["project_doc_max_bytes"]))
    w("\nMCP SERVERS\n")
    if not r["mcp_servers"]:
        w("  none in config.toml\n")
    for m in r["mcp_servers"]:
        extra = ""
        if m["enabled_tools"]:
            extra = "  only: " + ", ".join(m["enabled_tools"])
        elif m["disabled_tools"]:
            extra = "  minus: " + ", ".join(m["disabled_tools"])
        w("  %-3s %s%s\n" % ("on" if m["enabled"] else "off", m["id"], extra))
    w("\nSKILLS: %d installed\n" % len(r["skills"]))
    w("\nSETTINGS (config.toml)\n")
    for k, v in r["settings"].items():
        w("  %-42s %s\n" % (k, "(not set)" if v is None else v))
    if r["profiles"]:
        w("  profiles: %s\n" % ", ".join(r["profiles"]))
    w("\nWHAT TO FIX FIRST\n")
    if not r["fix_first"]:
        w("  Nothing stands out.\n")
    for i, t in enumerate(r["fix_first"], 1):
        w("  %d. %s\n" % (i, t))
    w("Read-only. Nothing left this computer. Token counts are estimates (about 4 bytes per token).\n\n")


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (ValueError, OSError):
            pass
    r = audit(args)
    if args.json:
        json.dump(r, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        report(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
