#!/usr/bin/env bash
# One-line installer for macOS / Linux.
#   Vietnamese:  curl -fsSL https://raw.githubusercontent.com/luonglb/seo-geo-audit/main/install.sh | bash
#   English:     curl -fsSL https://raw.githubusercontent.com/luonglb/seo-geo-audit/main/install.sh | SEO_LANG=en bash
# Installs for Claude Code (~/.claude/skills) and, if Codex is present, Codex (~/.codex/skills).
# Run again to update. Writes only inside those skill folders and ~/.seo-geo-audit/repo.
set -euo pipefail
LANG_SEL="${SEO_LANG:-vi}"
REPO="${SEO_REPO:-https://github.com/luonglb/seo-geo-audit.git}"
CACHE="$HOME/.seo-geo-audit/repo"

command -v git >/dev/null || { echo "git is required"; exit 1; }
PY=""
for c in python3 python; do "$c" -c "import sys" >/dev/null 2>&1 && { PY="$c"; break; }; done
[ -z "$PY" ] && echo "Python 3 is required for the audit scripts (macOS: brew install python)"

if [ -d "$CACHE/.git" ] && git -C "$CACHE" pull --quiet --ff-only; then :
else
  # First install, or the cache cannot fast-forward (history rewritten upstream): fetch a fresh copy.
  rm -rf "$CACHE"; mkdir -p "$(dirname "$CACHE")"; git clone --quiet --depth 1 "$REPO" "$CACHE"
fi

if [ "$LANG_SEL" = "en" ]; then SRC="$CACHE/en"; NAME="seo-geo-audit-en"; else SRC="$CACHE"; NAME="seo-geo-audit"; fi
ROOTS=("$HOME/.claude/skills")
[ -d "$HOME/.codex" ] && ROOTS+=("$HOME/.codex/skills")

for root in "${ROOTS[@]}"; do
  dst="$root/$NAME"
  mkdir -p "$dst/scripts"
  for f in SKILL.md checklist.md reference.md data-sources.md; do cp "$SRC/$f" "$dst/$f"; done
  cp "$SRC"/scripts/*.py "$dst/scripts/"
  echo "OK  $dst"
done

if [ -n "$PY" ]; then
  if "$PY" -c "import sys; sys.exit(sys.version_info < (3, 9))"; then echo "OK  Python ($PY)"
  else echo "Python 3.9+ is required for the audit scripts ($PY is older)"; fi
fi
if [ "$LANG_SEL" = "en" ]; then echo; echo "Done. Open Claude Code or Codex and say: run an SEO GEO audit for https://your-site.com"
else echo; echo "Xong. Mở Claude Code hoặc Codex và nói: audit SEO GEO cho https://web-cua-ban.com"; fi
