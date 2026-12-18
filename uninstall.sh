#!/usr/bin/env bash
# Removes what install.sh added: the usage skills, the "lean" profile and the AGENTS.md rules block.
# A skill or profile you changed is moved aside, not deleted. Your own AGENTS.md lines stay.
# Running it twice changes nothing.
set -euo pipefail

src="$(cd "$(dirname "$0")" && pwd)"
tag="astra-6.3-usage-fix"
skills_dir="${HOME}/.agents/skills"
backup_dir="${HOME}/.agents/skills-backup"
codex_home="${CODEX_HOME:-${HOME}/.codex}"
stamp="$(date +%Y%m%d-%H%M%S)-$$"
begin="<!-- BEGIN ${tag} -->"
end="<!-- END ${tag} -->"

echo "Skills <- $skills_dir"
for dir in "$src"/skills/*/; do
  dir="${dir%/}"
  name="$(basename "$dir")"
  dest="$skills_dir/$name"
  [ -e "$dest" ] || continue
  if [ -d "$dest" ] && diff -r "$dir" "$dest" >/dev/null 2>&1; then
    rm -rf "$dest"
    echo "  - $name"
  else
    mkdir -p "$backup_dir/$stamp"
    mv "$dest" "$backup_dir/$stamp/$name"
    echo "  you changed $name, moved it to $backup_dir/$stamp/$name"
  fi
done

profile="$codex_home/lean.config.toml"
if [ -e "$profile" ]; then
  if cmp -s "$src/config/lean.config.toml" "$profile"; then
    rm -f "$profile"
    echo "Profile: removed $profile"
  else
    mv "$profile" "$profile.bak-$tag-$stamp"
    echo "Profile: you changed it, moved to $profile.bak-$tag-$stamp"
  fi
fi

agents="$codex_home/AGENTS.md"
if [ -f "$agents" ] && grep -qF "$begin" "$agents"; then
  tmp="$(mktemp)"
  trap 'rm -f "$tmp"' EXIT
  awk -v BINMODE=3 -v b="$begin" -v e="$end" '
    { l = $0; sub(/\r$/, "", l) }
    l == b { if (n > 0) { t = keep[n]; sub(/\r$/, "", t); if (t ~ /^[ \t]*$/) n-- } skip = 1; next }
    l == e { skip = 0; next }
    !skip { keep[++n] = $0 }
    END {
      while (n > 0) { t = keep[n]; sub(/\r$/, "", t); if (t ~ /^[ \t]*$/) n--; else break }
      for (i = 1; i <= n; i++) print keep[i]
    }' "$agents" > "$tmp"
  cp "$agents" "$agents.bak-$tag-$stamp"
  if [ -s "$tmp" ]; then
    cat "$tmp" > "$agents"
    echo "AGENTS.md: rules block removed, your lines stay (backup: $agents.bak-$tag-$stamp)"
  else
    rm -f "$agents"
    echo "AGENTS.md: it held only our block, removed (backup: $agents.bak-$tag-$stamp)"
  fi
fi

echo "Done."
