# Changelog

Toutes les évolutions notables de **Design Max** sont documentées dans ce fichier (format [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/)).

## [2.3.0] — 2026-12-26

### Motion design
- `motion.js` : transitions `veil`, `slats`, `forward`, `back` ; élément partagé (`morph`), FLIP, texte découpé, compteurs, ressort interruptible, récit au défilement, effets de pointeur.
- `motion.css` : ressorts physiques `linear()` avec repli, tracé SVG, mouvement réduit.
- Nouveaux scripts : `spring.py` (ressorts) et `capture_motion.py` (planche d'images clés ; Playwright et Pillow facultatifs).
- Nouveaux guides : `motion-choreography.md`, `motion-recipes.md`.
- Nouvelle vitrine `assets/motion-kit/demo.html`.

## [2.2.0] — 2026

### Ajouté
- **Catalogues d'intelligence UI/UX (`skills/design-max/data/`)** adaptés de [`nextlevelbuilder/ui-ux-pro-max-skill`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) (licence MIT, voir `data/THIRD_PARTY_NOTICES.md`) :
  - 12 catalogues curatés : 194 profils produit (`products.csv`), 194 règles de raisonnement sectorielles (`ui-reasoning.csv`), 194 palettes (`colors.csv`), 80 styles UI avec niveaux RTL (`styles.csv`), 74 paires typographiques (`typography.csv`), 25 types de graphiques accessibles (`charts.csv`), 141 guidelines UX (`ux-guidelines.csv`), 34 landing patterns (`landing.csv`), 105 icônes Phosphor (`icons.csv`), 20 presets motion (`motion.csv`), performance React (`react-performance.csv`) et règles mobile/app (`app-interface.csv`).
  - 23 catalogues spécifiques par stack (`data/stacks/*.csv`) : Web (`react`, `nextjs`, `html-tailwind`, `shadcn`, `vue`, `nuxtjs`, `nuxt-ui`, `svelte`, `astro`, `angular`, `laravel`, `threejs`), Mobile (`swiftui`, `react-native`, `flutter`, `jetpack-compose`) et Desktop (`javafx`, `wpf`, `winui`, `avalonia`, `uno`, `uwp`, `pyside6-qss`).
- **Moteur BM25 local 0-dépendance (`scripts/search_catalog.py` + `scripts/_catalog/`)** : requêtes par domaine (`--domain`), par stack (`--stack`), compatibilité RTL (`--rtl`), générateur de design system (`--design-system` avec curseurs `--density`/`--motion`/`--variance` et export `--tokens css|dtcg`) avec correctif Windows pour la persistance atomique.
- **Guide dédié (`references/design-catalogs.md`)** et intégration dans `SKILL.md` (Parcours Studio Express + Table de Routage) avec règle d'arbitrage explicite en faveur des 10 Lois de Design Max.
- **CI GitHub Actions (`audit.yml`)** étendue pour vérifier la compilation et l'exécution de `search_catalog.py`.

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
