#!/usr/bin/env python3
"""Check the repo: skills, AGENTS.md, the profile, the plugin files and the docs.
Run from anywhere: python3 scripts/validate.py"""
import json
import re
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python < 3.11
    tomllib = None

ROOT = Path(__file__).resolve().parent.parent
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TAG = "astra-6.3-usage-fix"
failures = []


def check(ok, label, detail=""):
    print(("PASS " if ok else "FAIL ") + label + ("" if ok or not detail else ": " + detail))
    if not ok:
        failures.append(label)


def frontmatter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", text, re.S)
    if not m:
        return None, text
    fm = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if kv:
            fm[kv.group(1)] = kv.group(2).strip().strip("\"'")
    return fm, m.group(2)


def check_skill(md):
    folder = md.parent.name
    tag = "skills/" + folder
    fm, body = frontmatter(md.read_text(encoding="utf-8"))
    check(fm is not None, tag + " has frontmatter")
    if fm is None:
        return
    name, desc = fm.get("name", ""), fm.get("description", "")
    check(name == folder, tag + " name equals folder", repr(name))
    check(bool(KEBAB.match(name)) and len(name) <= 64, tag + " name is kebab-case, 64 chars max", repr(name))
    check(name.startswith("usage-"), tag + " name starts with usage-", repr(name))
    check(0 < len(desc) < 300 and "<" not in desc and ">" not in desc,
          tag + " description 1-299 chars, no angle brackets", "len=%d" % len(desc))
    n = len(body.splitlines())
    check(0 < n < 150, tag + " body under 150 lines", "lines=%d" % n)
    yml = md.parent / "agents" / "openai.yaml"
    check(yml.is_file(), tag + " has agents/openai.yaml")
    if yml.is_file():
        y = yml.read_text(encoding="utf-8")
        for key in ("display_name", "short_description", "allow_implicit_invocation"):
            check(re.search(r"^\s+%s:\s*\S" % key, y, re.M) is not None, tag + " openai.yaml has " + key)
    check((md.parent / "references" / "sources.md").is_file(), tag + " has references/sources.md")
    for script in re.findall(r"`(scripts/[\w./-]+\.py)`", body):
        check((md.parent / script).is_file(), tag + " script exists: " + script)


def main():
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    check(len(skills) > 0, "skills found")
    names = {s.parent.name for s in skills}
    for s in skills:
        check_skill(s)

    agents = ROOT / "AGENTS.md"
    check(agents.is_file(), "AGENTS.md exists")
    if agents.is_file():
        data = agents.read_bytes()
        check(len(data) < 4096, "AGENTS.md under 4 KB (it rides on every request)", "size=%d" % len(data))
        check(data.endswith(b"\n"), "AGENTS.md ends with a newline")
        check(b"BEGIN " + TAG.encode() not in data, "AGENTS.md has no marker lines of its own")

    toml = ROOT / "config" / "lean.config.toml"
    check(toml.is_file(), "config/lean.config.toml exists")
    if toml.is_file():
        if tomllib is None:
            print("SKIP profile parse check (needs Python 3.11+)")
        else:
            try:
                cfg = tomllib.loads(toml.read_text(encoding="utf-8"))
                check(cfg.get("model") == "gpt-6.3-astra", "profile model is gpt-6.3-astra", repr(cfg.get("model")))
                check(cfg.get("model_reasoning_effort") == "medium", "profile effort is medium")
                check("service_tier" not in cfg, "profile leaves Fast off")
                ag = cfg.get("agents", {})
                check(bool(ag.get("default_subagent_model")), "profile sets a subagent model")
            except Exception as e:  # noqa: BLE001
                check(False, "config/lean.config.toml parses", str(e))

    try:
        pj = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        mj = json.loads((ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
        entries = [p for p in mj.get("plugins", []) if p.get("name") == pj.get("name")]
        check(pj.get("skills") == "./skills/", "plugin.json points at ./skills/")
        check(len(entries) == 1, "marketplace.json lists the plugin once")
        check(bool(entries) and entries[0].get("source", {}).get("path") == "./", "marketplace source is the repo root")
    except Exception as e:  # noqa: BLE001
        check(False, "plugin.json and marketplace.json parse", str(e))

    dash, missing = [], set()
    for f in list(ROOT.rglob("*.md")) + list(ROOT.rglob("*.py")) + list(ROOT.rglob("*.toml")):
        if ".git" in f.parts:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if "\u2014" in text:
            dash.append(str(f.relative_to(ROOT)))
        for ref in re.findall(r"\$(usage-[a-z0-9-]*[a-z0-9])", text):
            if ref not in names:
                missing.add("%s in %s" % (ref, f.relative_to(ROOT)))
    check(not dash, "no em dash anywhere", ", ".join(dash))
    check(not missing, "every $usage-... skill named in the files exists", ", ".join(sorted(missing)))

    readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").is_file() else ""
    for n in sorted(names):
        check("`%s`" % n in readme or "$%s" % n in readme, "README names " + n)

    print("\n%d failed" % len(failures) if failures else "\nall checks passed")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
