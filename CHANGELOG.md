# Changelog

Toutes les évolutions notables de **Design Max** sont documentées dans ce fichier (format [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/)).

## [2.1.0] — 2026

### Ajouté
- **Architecture de dépôt conventionnelle** (`skills/design-max/`, `examples/vespera-dashboard/`, `docs/assets/`, `scripts/`, `.github/workflows/audit.yml`), compatible `npx skills add alpha-ouattara/design-max`.
- **Motion Kit (`assets/motion-kit/`)** : 6 signatures de transitions (`Métamorphose`, `Iris`, `Rideau`, `Profondeur`, `Titre masqué`, `Fenêtre au défilement`) + règle `1 + 3` (`motion-transitions.md`).
- **Guide Lois UX (`references/ux-laws.md`)** : 30 lois UX actionnables avec contrôles dédiés.
- **Guide Figma (`references/figma.md`)** : variables, composants et passage propre au code.
- **Script `add_pptx_transitions.py`** : injection OpenXML native de transitions `fade`, `push` et `morph` (`!!objet`) dans tout `.pptx`.
- **Installeur multi-OS** : `scripts/install.ps1` (Windows) et `scripts/install.sh` (macOS / Linux) avec option règle globale.
- **CI GitHub Actions (`audit.yml`)** : validation automatique des 3 Gardiens sur `examples/vespera-dashboard` à chaque push/PR.

## [2.0.0] — 2026

### Ajouté
- **Cœur Design Max v2.0** : standards **Apple HIG 26** (*Liquid Glass*, concentricité, `squircle`) & **Google Material 3 Expressive** (5 paliers tonals OKLCH, *Spatial* vs *Effects Springs*).
- **Protocole Zéro-Régression** : `Read-Before-Edit`, contrat `design-lock.json` et baseline `.design-baseline.json`.
- **3 Gardiens Python stdlib (0 dépendance)** : `audit_tokens.py`, `check_regression.py` et `audit_pptx.py`.
- **Démo complète `Vespera Treasury`** (`examples/vespera-dashboard/`) auditée `PASS`.
