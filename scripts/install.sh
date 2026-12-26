#!/usr/bin/env bash
# Installe le skill Design Max v2.4 globalement dans ~/.gemini/config/skills/design-max
# Usage :
#   ./scripts/install.sh
#   ./scripts/install.sh --with-global-rule

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SOURCE_SKILL="$REPO_ROOT/skills/design-max"
TARGET_ROOT="$HOME/.gemini/config"
TARGET_SKILL="$TARGET_ROOT/skills/design-max"
WITH_GLOBAL_RULE=false

for arg in "$@"; do
  if [[ "$arg" == "--with-global-rule" ]]; then
    WITH_GLOBAL_RULE=true
  fi
done

if [[ ! -d "$SOURCE_SKILL" ]]; then
  echo "[ERREUR] Skill introuvable dans $SOURCE_SKILL" >&2
  exit 1
fi

mkdir -p "$TARGET_ROOT/skills"
rm -rf "$TARGET_SKILL"
cp -R "$SOURCE_SKILL" "$TARGET_SKILL"
echo "[OK] Skill Design Max v2.4 installé dans : $TARGET_SKILL"

if [[ "$WITH_GLOBAL_RULE" == true ]]; then
  RULE_FILE="$TARGET_ROOT/GEMINI.md"
  MARKER_START="<!-- design-max-global-rule -->"
  MARKER_END="<!-- /design-max-global-rule -->"

  read -r -d '' RULE_BLOCK <<'EOF' || true
<!-- design-max-global-rule -->
## Design Max v2.4 (Direction Artistique 2026, Catalogues UI/UX, Motion Signature, Lois UX & Zéro-Régression)
Pour toute demande impliquant de créer, designer, maquetter, modifier ou refondre un livrable visuel (site web, landing page, application, dashboard, composant UI, présentation PowerPoint `.pptx`, pitch deck, rapport PDF, email HTML ou visuel marketing), ainsi que pour toute animation/transition, audit UX ou travail Figma :
1. Lis et applique SYSTÉMATIQUEMENT le skill `design-max` (et interroge `scripts/search_catalog.py` pour sourcer profils sectoriels, graphiques, guidelines UX et règles stack).
2. Sur un projet existant, lis `design-lock.json` EN PREMIER (Read-Before-Edit) pour interdire toute dérive de palette, typographie ou géométrie, et valide le livrable avec les scripts d'audit (`audit_tokens.py`, `check_regression.py`, `audit_pptx.py`) et le Gate Motion (`motion-transitions.md` §6).
<!-- /design-max-global-rule -->
EOF

  if [[ -f "$RULE_FILE" ]] && grep -q "$MARKER_START" "$RULE_FILE"; then
    python3 - "$RULE_FILE" "$MARKER_START" "$MARKER_END" "$RULE_BLOCK" <<'PY'
import re, sys
path, start, end, block = sys.argv[1:5]
with open(path, "r", encoding="utf-8") as f:
    text = f.read()
updated = re.sub(re.escape(start) + r".*?" + re.escape(end), block, text, flags=re.S)
with open(path, "w", encoding="utf-8") as f:
    f.write(updated)
PY
    echo "[OK] Règle globale Design Max v2.4 mise à jour dans : $RULE_FILE"
  else
    printf "\n%s\n" "$RULE_BLOCK" >> "$RULE_FILE"
    echo "[OK] Règle globale Design Max v2.4 ajoutée à : $RULE_FILE"
  fi
else
  echo "[INFO] Pour activer aussi la règle globale : ./scripts/install.sh --with-global-rule"
fi
