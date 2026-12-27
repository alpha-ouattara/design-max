# Changelog

Toutes les évolutions notables de **Design Max** sont documentées dans ce fichier (format [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/)).

## [2.5.0] — 2026-12-26

### Rigueur du rendu réel, Zéro validation à vide, Comparaison & Juge séparé
- **Audit du rendu réel (`scripts/audit_render.py`, Playwright Desktop + Mobile)** : mesure sur `1440×900` et `390×844` la taille réelle des textes HTML **et SVG** (`getScreenCTM` + bbox), détecte les collisions de labels SVG, les zones tactiles `< 44×44px` sur mobile (`< 24px` desktop), les débordements horizontaux et le contraste WCAG AA effectif ; enregistre les captures pour le Juge.
- **Zéro validation à vide + Schéma strict `design-lock.json`** :
  - Nouveau schéma officiel [`schemas/design-lock.schema.json`](./skills/design-max/schemas/design-lock.schema.json) + exemple canonique [`schemas/design-lock.example.json`](./skills/design-max/schemas/design-lock.example.json).
  - `audit_tokens.py` valide strictement le schéma (avec suggestions d'alias en cas de faute de clé) et renvoie **`UNVERIFIED` (code 2)** si `0` contrôle a réussi (jamais `APPROVED`). Même règle appliquée à `check_regression.py`, `audit_pptx.py` et `audit_render.py`.
- **Comparer avant de construire (`scripts/preview_directions.py`)** : génère un aperçu HTML autonome (`directions-preview.html`) comparant 2 ou 3 directions distinctes côte à côte et en largeur mobile `390px` pour laisser l'utilisateur choisir avant de coder.
- **Montrer au lieu de décrire (`references/visual-references.md` + 4 planches PNG annotées)** : écrans Bon vs Mauvais mesurables par type de livrable (Landing Page, Dashboard/Graphique Mobile, Slide 16:9, Rapport PDF).
- **Séparation Auteur / Juge (`references/visual-judge.md`)** : supprime l'auto-note `/100` biaisée de l'auteur au profit d'un second agent qui ne voit que les captures, cite les 3 défauts principaux et rend `PASS` ou `REVISE`.
- **Banc d'évaluation aveugle du plug-in (`evals/prompts.json`, `evals/blind_ab.py`, `evals/README.md`)** : 10 demandes types + tirage aléatoire A/B + page de vote anonyme + dépouillement statistique (sign test binomial).
- **Allègement de `SKILL.md`** : 10 lois diluées remplacées par **5 règles bloquantes et mécaniquement vérifiables** et un workflow en 4 étapes.
- **Tests automatisés (`tests/test_design_max.py`)** exécutés en CI GitHub Actions.

## [2.4.0] — 2026-12-26

### Intelligence Enterprise & Ant Design v6
- **Nouvelle stack `antd` (`data/stacks/antd.csv`, 24e stack supportée)** : 54 règles vérifiées sur **Ant Design v6.7.5** (licence MIT, voir `data/THIRD_PARTY_NOTICES.md`) — architecture Seed/Map/Alias, algorithmes `darkAlgorithm`/`compactAlgorithm`, garde-fou WCAG AA sur `#1677FF`, modèle de surfaces 3 couches, props sémantiques `styles`/`classNames`, compatibilité `@layer antd` + Tailwind CSS v4 + `zeroRuntime`, SSR Next.js App/Pages Router, `App.useApp()` vs méthodes statiques, migrations v6 (`variant`, `Space.Compact`, `items`, `size="medium"`, `orientation`, `destroyOnHidden`, `mask`) et `@ant-design/cli`.
- **Nouveau style `Ant Design Enterprise` (`data/styles.csv` #91)** : système console/back-office haute densité (`ant-design-enterprise`, `rtl_level: full`).
- **+15 guidelines UX Enterprise universelles (`data/ux-guidelines.csv` #142–156)** : bouton primaire unique, `Switch` immédiat vs `Checkbox` soumis, seuil `Radio` (2–5) vs `Select` (>5), seuils d'édition de collections (`≤3` / `2–5` / `6–8` / `>8`), groupement Paramètres (`<7` / `7–15` / `>15`), hiérarchie de surfaces 3 couches, texte neutre alpha, formatage/cellule vide `--`, horodatage gradué, masquage PII, matrice d'escalade du feedback, 3 types d'états vides, sobriété page Résultat, hygiène microcopy et lisibilité tableaux sans zebra striping.
- **Nouveau guide `references/enterprise-ui-patterns.md`** + enrichissement de `references/apps-and-dashboards.md` et `references/design-tokens-starter.md` (mode densité `[data-density="compact"]`, formules de dérivation `genFontSizes`/`genRadius`/`genSizeMapToken` et ordre `@layer` compatible `antd`/Tailwind v4).
- **CI (`audit.yml`)** : smoke tests BM25 étendus à `--stack antd`, `--domain style` et `--domain ux`.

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
