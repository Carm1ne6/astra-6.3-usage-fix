#!/usr/bin/env bash
# Runs install.sh and uninstall.sh in a throwaway home folder. Your real files are never touched.
# Usage: bash tests/test_install.sh [path-to-repo]
set -uo pipefail

repo="$(cd "${1:-$(dirname "$0")/..}" && pwd)"
tag="astra-6.3-usage-fix"
fails=0
check() { if eval "$2"; then echo "PASS $1"; else echo "FAIL $1"; fails=$((fails + 1)); fi; }

t="$(mktemp -d)"
trap 'rm -rf "$t"' EXIT
export HOME="$t/home"
export CODEX_HOME="$HOME/.codex"
mkdir -p "$CODEX_HOME"
printf 'my own rule\n' > "$CODEX_HOME/AGENTS.md"
n_skills="$(ls -d "$repo"/skills/*/ | wc -l | tr -d ' ')"

snap() { (cd "$HOME" && find . -type f | LC_ALL=C sort | while IFS= read -r f; do cksum "$f"; done); }
baks() { find "$HOME" -name "*.bak-$tag-*" | wc -l | tr -d ' '; }

bash "$repo/install.sh" > "$t/run1.txt" 2>&1 || { echo "FAIL install.sh exited non-zero"; cat "$t/run1.txt"; exit 1; }
check "all skills installed" '[ "$(ls "$HOME/.agents/skills" | wc -l | tr -d " ")" = "$n_skills" ]'
check "skill files copied byte for byte" 'diff -r "$repo/skills/usage-report" "$HOME/.agents/skills/usage-report" >/dev/null'
check "profile installed" 'cmp -s "$repo/config/lean.config.toml" "$CODEX_HOME/lean.config.toml"'
check "your AGENTS.md line kept" 'grep -qx "my own rule" "$CODEX_HOME/AGENTS.md"'
check "exactly one rules block" '[ "$(grep -c "BEGIN $tag" "$CODEX_HOME/AGENTS.md")" = 1 ]'
check "rules sit inside the block" 'grep -q "Read only the files the task needs" "$CODEX_HOME/AGENTS.md"'
check "AGENTS.md backed up once" '[ "$(baks)" = 1 ]'
check "config.toml not created" '[ ! -e "$CODEX_HOME/config.toml" ]'

before="$(snap)"
bash "$repo/install.sh" > "$t/run2.txt" 2>&1
check "second install changes nothing" '[ "$before" = "$(snap)" ]'
check "second install says up to date" 'grep -q "= usage-report (up to date)" "$t/run2.txt"'

echo "my edit" >> "$HOME/.agents/skills/usage-cache/SKILL.md"
bash "$repo/install.sh" > "$t/run3.txt" 2>&1
check "a changed skill is replaced" 'diff -r "$repo/skills/usage-cache" "$HOME/.agents/skills/usage-cache" >/dev/null'
check "your changed copy is kept in skills-backup" 'grep -rqx "my edit" "$HOME/.agents/skills-backup"'

printf 'extra rule\n' >> "$CODEX_HOME/AGENTS.md"
bash "$repo/install.sh" > "$t/run4.txt" 2>&1
check "block is replaced, not added twice" '[ "$(grep -c "BEGIN $tag" "$CODEX_HOME/AGENTS.md")" = 1 ]'
check "lines added after the block are kept" 'grep -qx "extra rule" "$CODEX_HOME/AGENTS.md"'

bash "$repo/uninstall.sh" > "$t/un1.txt" 2>&1 || { echo "FAIL uninstall.sh exited non-zero"; cat "$t/un1.txt"; }
check "skills removed" '[ -z "$(ls "$HOME/.agents/skills" 2>/dev/null)" ]'
check "profile removed" '[ ! -e "$CODEX_HOME/lean.config.toml" ]'
check "rules block removed" '! grep -q "$tag" "$CODEX_HOME/AGENTS.md"'
check "your AGENTS.md lines remain" '[ "$(cat "$CODEX_HOME/AGENTS.md")" = "$(printf "my own rule\nextra rule")" ]'
before="$(snap)"
bash "$repo/uninstall.sh" > "$t/un2.txt" 2>&1
check "second uninstall changes nothing" '[ "$before" = "$(snap)" ]'

# Fresh home with no AGENTS.md: uninstall leaves no empty file behind, and a changed profile is kept.
rm -rf "$HOME"; mkdir -p "$CODEX_HOME"
bash "$repo/install.sh" > /dev/null 2>&1
echo '# mine' >> "$CODEX_HOME/lean.config.toml"
bash "$repo/uninstall.sh" > /dev/null 2>&1
check "AGENTS.md that held only our block is removed" '[ ! -e "$CODEX_HOME/AGENTS.md" ]'
check "a changed profile is moved aside, not deleted" 'ls "$CODEX_HOME" | grep -q "lean.config.toml.bak-$tag-"'

echo
if [ "$fails" -eq 0 ]; then echo "all install tests passed"; else echo "$fails failed"; exit 1; fi
