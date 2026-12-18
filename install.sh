#!/usr/bin/env bash
# Installs the usage skills, the "lean" Codex profile and one block of AGENTS.md rules.
# Running it twice changes nothing. Anything of yours that differs is backed up first.
# Your config.toml is never touched.
set -euo pipefail

src="$(cd "$(dirname "$0")" && pwd)"
tag="astra-6.3-usage-fix"
skills_dir="${HOME}/.agents/skills"
backup_dir="${HOME}/.agents/skills-backup"
codex_home="${CODEX_HOME:-${HOME}/.codex}"
stamp="$(date +%Y%m%d-%H%M%S)-$$"
begin="<!-- BEGIN ${tag} -->"
end="<!-- END ${tag} -->"

mkdir -p "$skills_dir" "$codex_home"

echo "Skills -> $skills_dir"
for dir in "$src"/skills/*/; do
  dir="${dir%/}"
  name="$(basename "$dir")"
  dest="$skills_dir/$name"
  if [ -d "$dest" ] && diff -r "$dir" "$dest" >/dev/null 2>&1; then
    echo "  = $name (up to date)"
    continue
  fi
  if [ -e "$dest" ]; then
    # Kept outside the skills folder, so Codex never sees two skills with one name.
    mkdir -p "$backup_dir/$stamp"
    mv "$dest" "$backup_dir/$stamp/$name"
    echo "  moved your old $name to $backup_dir/$stamp/$name"
  fi
  cp -R "$dir" "$dest"
  echo "  + $name"
done

profile="$codex_home/lean.config.toml"
echo "Profile -> $profile"
if [ -f "$profile" ] && cmp -s "$src/config/lean.config.toml" "$profile"; then
  echo "  = up to date"
else
  if [ -e "$profile" ]; then
    cp "$profile" "$profile.bak-$tag-$stamp"
    echo "  backed up your old profile -> $profile.bak-$tag-$stamp"
  fi
  cat "$src/config/lean.config.toml" > "$profile"
  echo "  + lean.config.toml"
fi

agents="$codex_home/AGENTS.md"
echo "AGENTS.md rules -> $agents"
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
if [ -f "$agents" ]; then
  # Keep every line outside our old block, drop trailing blank lines, then one blank line.
  # BINMODE=3 keeps CRLF files as they are in Git Bash's gawk; other awks ignore it.
  awk -v BINMODE=3 -v b="$begin" -v e="$end" '
    { l = $0; sub(/\r$/, "", l) }
    l == b { if (n > 0) { t = keep[n]; sub(/\r$/, "", t); if (t ~ /^[ \t]*$/) n-- } skip = 1; next }
    l == e { skip = 0; next }
    !skip { keep[++n] = $0 }
    END {
      while (n > 0) { t = keep[n]; sub(/\r$/, "", t); if (t ~ /^[ \t]*$/) n--; else break }
      for (i = 1; i <= n; i++) print keep[i]
      if (n > 0) print ""
    }' "$agents" > "$tmp"
fi
{ echo "$begin"; cat "$src/AGENTS.md"; echo "$end"; } >> "$tmp"
if [ -f "$agents" ] && cmp -s "$tmp" "$agents"; then
  echo "  = up to date"
else
  if [ -f "$agents" ]; then
    cp "$agents" "$agents.bak-$tag-$stamp"
    echo "  backed up your AGENTS.md -> $agents.bak-$tag-$stamp"
  fi
  # Write through, so a symlinked AGENTS.md stays a symlink.
  cat "$tmp" > "$agents"
  echo "  rules block written (your own lines stay)"
fi

if [ -f "$codex_home/AGENTS.override.md" ]; then
  echo
  echo "Note: $codex_home/AGENTS.override.md exists. Codex reads it instead of AGENTS.md,"
  echo "so the rules block is not used until you move your rules out of it."
fi

echo
echo "Done. Start Codex with:  codex -p lean"
echo "First step, in Codex:   \$usage-report"
