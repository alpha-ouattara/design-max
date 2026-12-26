<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./docs/assets/hero-light.svg">
  <img alt="Design Max v2.1 — Directeur Artistique 2026 & Principal Design Engineer pour agents IA" src="./docs/assets/hero-dark.svg" width="100%">
</picture>

<br/><br/>

![Version](https://img.shields.io/badge/version-2.4.0-0B0D11?style=flat-square&labelColor=181E2B&color=2563EB)
![License](https://img.shields.io/badge/license-MIT-0B0D11?style=flat-square&labelColor=181E2B&color=0F766E)
![Auditors](https://img.shields.io/badge/scripts_python-7_·_0_dépendance-0B0D11?style=flat-square&labelColor=181E2B&color=059669)
![Catalogs](https://img.shields.io/badge/catalogues-194_secteurs_·_24_stacks-0B0D11?style=flat-square&labelColor=181E2B&color=0D9488)
![Standards](https://img.shields.io/badge/standards-Apple_HIG_26_·_Material_3_OKLCH-0B0D11?style=flat-square&labelColor=181E2B&color=334155)
![Agents](https://img.shields.io/badge/agents-Antigravity_·_Claude_Code_·_Cursor_·_Codex-0B0D11?style=flat-square&labelColor=181E2B&color=1E293B)

<p>
  <a href="#pourquoi-design-max"><strong>Pourquoi Design Max</strong></a> ·
  <a href="#architecture-zéro-régression"><strong>Zéro-Régression</strong></a> ·
  <a href="#catalogues-dintelligence-uiux-bm25"><strong>Catalogues UI/UX</strong></a> ·
  <a href="#démo-incluse--vespera-treasury"><strong>Démo Live</strong></a> ·
  <a href="#les-3-gardiens-automatisés"><strong>3 Gardiens Python</strong></a> ·
  <a href="#motion-kit-règle-1--3"><strong>Motion Kit</strong></a> ·
  <a href="#installation"><strong>Installation</strong></a>
</p>

</div>

---

**Design Max** transforme un agent de code IA en **Directeur Artistique senior et Principal Design Engineer**.

Au lieu de générer des interfaces génériques qui se dégradent dès la deuxième itération, Design Max impose un **contrat de tokens immuable (`design-lock.json`)**, des standards optiques 2026 (**Apple HIG 26 Liquid Glass & Concentricité**, **Google Material 3 Expressive OKLCH & Spatial/Effects Springs**, **Ant Design v6 Enterprise**), un **moteur BM25 local de catalogues UI/UX** (194 profils sectoriels, 90 styles, 74 paires typographiques, 25 graphes, 156 guidelines UX, 24 stacks dont `antd`), un **Motion Kit clé en main**, **30 lois UX actionnables**, et **7 scripts Python sans aucune dépendance externe** qui bloquent toute livraison sous **90/100**.

---

## Pourquoi Design Max

| Sans skill *(AI Slop classique)* | Avec **Design Max v2.1** |
| :--- | :--- |
| Dégradé violet/indigo sur fond sombre par défaut | **7 archétypes esthétiques** + palette **60/30/10** en **5 paliers tonals OKLCH** |
| Couleurs `#hex` codées en dur dans chaque composant | **Tokens 3 niveaux** (`--ref-*` → `--sys-*` → `--comp-*`) verrouillés par `design-lock.json` |
| `transition: all` partout, animations robotiques ou excessives | **Règle Motion `1 + 3`** : *Spatial Springs* vs *Effects Springs* + `prefers-reduced-motion` |
| Chaque nouvelle demande casse les écrans précédents | **Protocole `Read-Before-Edit`** + snapshots `.design-baseline.json` + patch chirurgical |
| Slides PowerPoint surchargées avec zones qui se chevauchent | **Audit géométrique OpenXML** (`audit_pptx.py`) + transitions **Morph** natives (`!!hero`) |
| Validation subjective « ça a l'air bien » | **Gate des 3 Gardiens + inspection visuelle réelle** (seuil bloquant **≥ 90/100**) |

---

## Architecture Zéro-Régression

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/architecture-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./docs/assets/architecture-light.svg">
  <img alt="Pipeline Zéro-Régression Design Max : Read-Before-Edit, Tokens First, Routage Spécialisé, Gate 90/100" src="./docs/assets/architecture-dark.svg" width="100%">
</picture>
</div>

<br/>

Design Max s'adapte automatiquement à l'ampleur de la tâche grâce à **deux parcours** :

1. **Parcours Studio Express** *(nouveau site, app SaaS, refonte, pitch deck, rapport PDF)* :
   Établit une **Fiche DA Express**, verrouille les tokens 3-tiers dans `design-lock.json`, charge uniquement le guide du support visé (*Progressive Disclosure*), puis valide le livrable via les 3 Gardiens et une inspection visuelle réelle (`1440×900` + `390×844` ou PNG de chaque slide).
2. **Parcours Chirurgical** *(ajout d'une section, retouche UI, nouvelle slide, composant isolé)* :
   Lit d'abord `design-lock.json`, applique un **patch minimaliste** sans toucher aux zones saines, et prouve l'absence de dérive via `check_regression.py --verify`.

---

## Catalogues d'Intelligence UI/UX (BM25)

Design Max v2.4 embarque **12 catalogues curatés + 24 guides de stacks** dans [`skills/design-max/data/`](./skills/design-max/data/) (adaptés des projets MIT [`ui-ux-pro-max-skill`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) et [`ant-design`](https://github.com/ant-design/ant-design), voir [`THIRD_PARTY_NOTICES.md`](./skills/design-max/data/THIRD_PARTY_NOTICES.md)), interrogeables hors ligne via [`search_catalog.py`](./skills/design-max/scripts/search_catalog.py) :

- **194 profils produit & règles sectorielles** (`products.csv`, `ui-reasoning.csv`, `colors.csv`) — palettes, priorités de style et anti-patterns par industrie.
- **90 styles UI (52 actifs)** dont `Ant Design Enterprise` avec compatibilité RTL (`--rtl=full|partial|caveats`) + **74 paires typographiques** (`styles.csv`, `typography.csv`).
- **25 types de graphiques** avec risques a11y, seuils de volume et fallbacks clavier (`charts.csv`) + **156 guidelines UX** (dont 15 règles Enterprise : seuils formulaires/listes/paramètres, masquage PII, escalade feedback, microcopy) + **34 landing patterns** + **105 icônes Phosphor** + **20 presets motion**.
- **24 stacks techniques** (`data/stacks/*.csv`) : `react`, `nextjs`, `html-tailwind`, `shadcn`, `antd`, `vue`, `nuxtjs`, `nuxt-ui`, `svelte`, `astro`, `angular`, `laravel`, `threejs`, `swiftui`, `react-native`, `flutter`, `jetpack-compose`, `javafx`, `wpf`, `winui`, `avalonia`, `uno`, `uwp`, `pyside6-qss`.

```bash
# Générer une direction sectorielle avant de poser design-lock.json
python skills/design-max/scripts/search_catalog.py "SaaS treasury dashboard" --design-system --density 8 --motion 5 -p "Vespera"

# Requêtes ciblées par domaine ou stack
python skills/design-max/scripts/search_catalog.py "trend comparison KPI" --domain chart -n 4
python skills/design-max/scripts/search_catalog.py "sensitive data redaction" --domain ux -n 4
python skills/design-max/scripts/search_catalog.py "zeroRuntime tailwind layer" --stack antd -n 4
python skills/design-max/scripts/search_catalog.py "responsive layout card table" --stack html-tailwind -n 4
```

> Les résultats du catalogue servent d'accélérateur métier en étape 1 ; les **10 Lois de Design Max** et les **3 Gardiens Zéro-Régression** restent toujours arbitres finaux.

---

## Démo incluse — Vespera Treasury

Le dépôt inclut [`examples/vespera-dashboard/`](./examples/vespera-dashboard/) (**Vespera Treasury — Executive Financial Command Center**), un dashboard complet produit avec Design Max (*Obsidian Spatial + Swiss Precision*, barre flottante Liquid Glass avec fallback accessible, 78 CSS custom properties verrouillées, transition signature `depth` et 5 lois UX appliquées).

<div align="center">
  <a href="./examples/vespera-dashboard/index.html">
    <img src="./docs/assets/demo-vespera.png" alt="Vespera Treasury — Démo construite avec Design Max v2.1" width="100%">
  </a>
  <br/>
  <sub><em>Aperçu réel de <code>examples/vespera-dashboard/index.html</code> — Validé <strong>13/13 PASS</strong> (Tokens/WCAG) et <strong>6/6 PASS</strong> (Anti-Régression, 0 dérive sur 78 variables CSS).</em></sub>
</div>

<details>
<summary><strong>Voir la sortie réelle des Gardiens sur <code>examples/vespera-dashboard/</code></strong></summary>

```text
=== Design Max v2.0 Token & OKLCH Audit: design-lock.json ===
Colors resolved: 14

  PASS  Primary text on canvas (WCAG AA) (#F2F4F8 on #0A0B0E): 17.87:1 [min 4.5:1]
  PASS  Primary text on surface (WCAG AA) (#F2F4F8 on #13161D): 16.44:1 [min 4.5:1]
  PASS  Label on primary accent (WCAG AA) (#061B13 on #34D399): 9.31:1 [min 4.5:1]
  PASS  M3 Tonal Surface progression is monotonic: lowest -> low -> high -> highest
  PASS  Typographic hierarchy (display 42px / body 14px = 3.00x)
  PASS  Concentric radius scale is ordered: [0.0, 6.0, 10.0, 14.0, 20.0, 9999.0]

Summary: PASS: 13 | WARN: 0 | FAIL: 0 — Result: APPROVED

=== Design Max v2.0 Anti-Regression Check (6 file(s)) ===

  PASS  Liquid Glass includes `@media (prefers-reduced-transparency: reduce)` fallback.
  PASS  Motion respects `@media (prefers-reduced-motion: reduce)`.
  PASS  Zero `transition: all` (Spatial/Effects spring separation respected).
  PASS  Zero hardcoded hex color leaks outside token layer.
  PASS  `design-lock.json` fingerprint matches baseline (zero style drift).
  PASS  All 78 baseline CSS custom properties preserved.

Summary: PASS: 6 | WARN: 0 | FAIL: 0 — Result: APPROVED
```

</details>

---

## Les 3 Gardiens Automatisés

Tous les scripts dans [`skills/design-max/scripts/`](./skills/design-max/scripts/) tournent en **Python 3 pur (stdlib uniquement — zéro `pip install`)** et sont vérifiés automatiquement à chaque commit par [`.github/workflows/audit.yml`](./.github/workflows/audit.yml).

| Gardien | Script | Ce qu'il vérifie et bloque automatiquement |
| :--- | :--- | :--- |
| **1. Tokens & Contraste** | [`audit_tokens.py`](./skills/design-max/scripts/audit_tokens.py) | Parse `#HEX` + `oklch(L C H)`, ratios **WCAG 2.1 AA** (`≥ 4.5:1` texte, `≥ 3.0:1` UI), monotonicité des **5 surfaces tonales M3**, ratio Display/Body, détection de palettes *AI-Slop*. |
| **2. Anti-Régression Code** | [`check_regression.py`](./skills/design-max/scripts/check_regression.py) | Bloque `transition: all`, impose `prefers-reduced-transparency` avec `backdrop-filter` et `prefers-reduced-motion`, détecte fuites `#hex`, `Lorem ipsum`, `!important` et `z-index > 1000`, vérifie `.design-baseline.json`. |
| **3. Géométrie PowerPoint** | [`audit_pptx.py`](./skills/design-max/scripts/audit_pptx.py) | Inspecte le XML interne OpenXML : canvas 16:9, formes hors-cadre, **collisions AABB** entre boîtes de texte, micro-textes `< 9pt`, murs de texte (`> 75 / 110` mots), dérive de police. |
| **+ Transitions PPTX** | [`add_pptx_transitions.py`](./skills/design-max/scripts/add_pptx_transitions.py) | Injecte proprement des transitions PowerPoint natives (`fade`, `push`, **Morph `byObject`** sur les formes nommées `!!objet`). |

```bash
# 1. Valider les tokens (#hex et oklch()) et les 5 surfaces tonales
python skills/design-max/scripts/audit_tokens.py examples/vespera-dashboard/design-lock.json

# 2. Scanner le code Web/App et enregistrer (ou vérifier) la baseline
python skills/design-max/scripts/check_regression.py examples/vespera-dashboard \
  --lock examples/vespera-dashboard/design-lock.json \
  --verify examples/vespera-dashboard/.design-baseline.json

# 3. Auditer un deck PowerPoint et injecter des transitions Morph natives
python skills/design-max/scripts/audit_pptx.py presentation.pptx --lock design-lock.json
python skills/design-max/scripts/add_pptx_transitions.py presentation.pptx -o presentation-motion.pptx --default fade --morph 3,4 --push 6
```

---

## Motion Kit (Règle `1 + 3`)

> *« Si tout bouge, rien ne marque. »* — Chaque projet reçoit **1 transition signature** mémorable et **au plus 3 mouvements de soutien** discrets.

Le kit prêt à copier dans [`skills/design-max/assets/motion-kit/`](./skills/design-max/assets/motion-kit/) (`motion.css`, `motion.js`, `demo.html`) implémente **6 signatures** via View Transitions & CSS moderne, avec fallback `prefers-reduced-motion` intégré :

| Signature | Effet | Usage idéal | Classe / `data-vt` |
| :--- | :--- | :--- | :--- |
| **Métamorphose** | La carte devient la page de détail | Catalogue, portfolio, app | `view-transition-name` |
| **Iris** | La nouvelle vue s'ouvre depuis le point cliqué | Changement de thème, mode | `iris` |
| **Rideau** | Balayage oblique net entre deux univers | Éditorial, agence, événement | `curtain` |
| **Profondeur** | L'ancienne vue recule, la nouvelle s'élève | SaaS, dashboard, hiérarchie | `depth` |
| **Titre masqué** | Les lignes surgissent d'une fente | Hero, ouverture de chapitre | `.mk-lines` |
| **Fenêtre au défilement** | Le visuel s'élargit en plein cadre au scroll | Récit produit, étude de cas | `.mk-expand` |

```js
// Exemple d'utilisation du Motion Kit (motion.js)
DMotion.transition(() => render(nextView), { type: 'depth' });
DMotion.transition(() => toggleTheme(), { type: 'iris', event });
```

---

## 7 Archétypes Esthétiques & 10 Lois 2026

Design Max choisit **1 archétype dominant** ancré dans le secteur réel du projet (jamais un template recyclé) :

| # | Archétype | Domaines idéaux | Langage visuel |
| :-: | :--- | :--- | :--- |
| `01` | **Editorial Luxury** | Immobilier, mode, hospitalité, conseil prestige | Papier chaud `#F7F4EF` / encre `#0E0E10`, serif haute couture, filets `1px` |
| `02` | **Swiss Precision** | Fintech, data, ingénierie, B2B technique | Grille rigoureuse, blanc pur, `tabular-nums`, 1 accent franc |
| `03` | **Obsidian Spatial** | DevTools, cybersécurité, hardware, SaaS pro, IA | Charbon `#090A0D`, élévation par luminance, bordures hairline |
| `04` | **Warm Craft** | Food, bien-être, éducation, marques DTC | Crème `#FAF7F2`, terre cuite / sauge, rayons doux `12–20px` |
| `05` | **Executive Clarity** | Pitch decks, comités de direction, PowerPoint B2B | Albâtre `#FAFBFC`, bleu nuit / ardoise, graphiques annotés |
| `06` | **Bold Neo-Editorial** | Agences créatives, culture, média, événements | Typo monumentale, asymétrie assumée, blocs chromatiques francs |
| `07` | **Tactile Product** | Apps grand public, productivité, SaaS moderne | Surfaces tactiles `#FAFAFA`/`#FFFFFF`, ombres multicouches fines |

<details>
<summary><strong>Consulter les 10 Lois Universelles de Design Max (Édition 2026)</strong></summary>

<br/>

1. **Un seul point focal par vue** — hiérarchie lisible en moins de 1,5 seconde.
2. **Règle 60 / 30 / 10 & Élévation Tonale OKLCH** — 5 paliers perceptuels (`lowest` → `highest`), ≤ 10 % pour un accent héroïque unique.
3. **Séparation Optique Apple HIG 26** — *Liquid Glass* réservé aux contrôles flottants (jamais de *Glass-on-Glass* sur les cartes de contenu) + fallback `prefers-reduced-transparency`.
4. **Concentricité Géométrique** — $R_{\text{interne}} = \max(0, R_{\text{externe}} - \text{padding})$ et `corner-shape: squircle` progressif.
5. **Physique Motion Séparée (M3 Expressive)** — zéro `transition: all` ; *Spatial Springs* pour la géométrie, *Effects Springs* sans rebond pour opacité/couleurs.
6. **Contraste typographique & CLS = 0** — Display/Body ≥ 2.5×, `tabular-nums`, aucun décalage de largeur au survol.
7. **L'espace vide est un matériau actif** — 30–40 % de respiration minimum, loi de proximité stricte.
8. **Tokens à 3 niveaux** — `Reference` → `System` → `Component`, zéro valeur magique en dur.
9. **Contenu réel & États complets** — zéro *Lorem ipsum*, 6 états traités (`default`, `hover/focus`, `active`, `loading`, `empty`, `error`).
10. **Accessibilité non négociable** — WCAG AA (`≥ 4.5:1` / `≥ 3.0:1`), `:focus-visible` net, cibles tactiles `≥ 44×44px`.

</details>

<details>
<summary><strong>Table des 12 Guides de Référence (Progressive Disclosure)</strong></summary>

<br/>

| Guide | Rôle |
| :--- | :--- |
| [`apple-google-2026.md`](./skills/design-max/references/apple-google-2026.md) | Standards Apple HIG 26 (Liquid Glass, Concentricité) & Material 3 Expressive (OKLCH, Springs) |
| [`anti-regression-protocol.md`](./skills/design-max/references/anti-regression-protocol.md) | Protocole Zéro-Régression, `design-lock.json` et invariants CSS/DOM/PPTX |
| [`creative-direction.md`](./skills/design-max/references/creative-direction.md) | 7 archétypes esthétiques, règle 60/30/10, échelle typographique et Fiche DA |
| [`web-and-landing.md`](./skills/design-max/references/web-and-landing.md) | Sites web, landing pages, portfolios et vitrines |
| [`apps-and-dashboards.md`](./skills/design-max/references/apps-and-dashboards.md) | Applications web/mobile, SaaS, dashboards et data-viz |
| [`enterprise-ui-patterns.md`](./skills/design-max/references/enterprise-ui-patterns.md) | Consoles Enterprise haute densité, algorithmes de tokens, seuils UX et stack `antd` v6 |
| [`presentations-and-decks.md`](./skills/design-max/references/presentations-and-decks.md) | PowerPoint (`.pptx`), Google Slides et pitch decks |
| [`docs-and-marketing.md`](./skills/design-max/references/docs-and-marketing.md) | Rapports PDF exécutifs, one-pagers, emails HTML et visuels OG/Social |
| [`motion-transitions.md`](./skills/design-max/references/motion-transitions.md) | Règle `1 + 3`, 6 signatures de transitions, chorégraphie et Gate Motion |
| [`ux-laws.md`](./skills/design-max/references/ux-laws.md) | 30 lois UX (Hick, Fitts, Jakob, proximité), formulaires et audit d'ergonomie |
| [`figma.md`](./skills/design-max/references/figma.md) | Variables Figma, composants et passage propre au code |
| [`anti-patterns-and-audit.md`](./skills/design-max/references/anti-patterns-and-audit.md) | 16 péchés *Anti-AI-Slop* et grille d'évaluation `/100` (seuil 90/100) |
| [`design-catalogs.md`](./skills/design-max/references/design-catalogs.md) | Mode d'emploi des catalogues BM25 (`search_catalog.py`, 194 secteurs, 24 stacks dont `antd`) |
| [`design-tokens-starter.md`](./skills/design-max/references/design-tokens-starter.md) | Templates Tokens 3-Tiers OKLCH, CSS `@layer`, `design-lock.json` et PPTX |

</details>

---

## Motion design

Une transition signature par projet, conçue avant d'être codée, puis contrôlée image par image.

```bash
python skills/design-max/scripts/spring.py --duration 0.5 --bounce 0.2
python skills/design-max/scripts/capture_motion.py page.html --click "#bouton"   # Playwright + Pillow
```

La vitrine est dans `skills/design-max/assets/motion-kit/demo.html`.

## Installation

### Via Skills CLI *(Antigravity · Claude Code · Cursor · Codex)*

```bash
npx skills add alpha-ouattara/design-max
```

### Windows — Installation globale *(PowerShell)*

```powershell
git clone https://github.com/alpha-ouattara/design-max.git
cd design-max

# Installer le skill dans ~/.gemini/config/skills/design-max
.\scripts\install.ps1

# Installer le skill + activer la règle globale (déclenchement systématique & Zéro-Régression partout)
.\scripts\install.ps1 -WithGlobalRule
```

### macOS / Linux — Installation globale *(Bash)*

```bash
git clone https://github.com/alpha-ouattara/design-max.git
cd design-max
chmod +x scripts/install.sh

./scripts/install.sh --with-global-rule
```

### Installation par projet *(partagée en équipe via Git)*

Copiez [`skills/design-max`](./skills/design-max/) dans `.agents/skills/design-max` à la racine de votre projet : votre agent le découvre automatiquement.

---

## Structure du dépôt

```text
design-max/
├── .github/
│   └── workflows/
│       └── audit.yml                  # CI GitHub Actions (exécute les gardiens à chaque push/PR)
├── skills/
│   └── design-max/                    # Standard Agent Skills (compatible npx skills add)
│       ├── SKILL.md                   # Cœur v2.4 : Read-Before-Edit, 10 lois, Enterprise, Catalogues & Gate
│       ├── assets/motion-kit/         # motion.css, motion.js, demo.html
│       ├── data/                      # 12 catalogues UI/UX + 24 stacks CSV (MIT : UI UX Pro Max + Ant Design v6)
│       ├── references/                # 16 guides spécialisés (Progressive Disclosure)
│       └── scripts/                   # 7 scripts Python stdlib (0 dépendance)
│           ├── audit_tokens.py
│           ├── check_regression.py
│           ├── audit_pptx.py
│           ├── add_pptx_transitions.py
│           ├── search_catalog.py      # Moteur BM25 + générateur sectoriel
│           └── _catalog/              # Modules internes BM25 & raisonnement
├── examples/
│   └── vespera-dashboard/             # Démo complète « Vespera Treasury » auditée PASS
│       ├── index.html · styles.css · tokens.css · app.js · motion.css · motion.js
│       ├── design-lock.json           # Contrat de design immuable
│       └── .design-baseline.json      # Baseline anti-régression (78 tokens CSS)
├── docs/
│   └── assets/                        # Visuels SVG adaptatifs Dark/Light & capture démo
├── scripts/
│   ├── install.ps1                    # Installeur global Windows (+ règle GEMINI.md)
│   └── install.sh                     # Installeur global macOS / Linux
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE                            # Licence MIT
└── .gitignore
```

---

<div align="center">
  <sub>Conçu et audité selon les principes de <strong>Design Max v2.4</strong> · <a href="./CHANGELOG.md">Changelog</a> · <a href="./CONTRIBUTING.md">Contribuer</a> · <a href="./LICENSE">Licence MIT</a></sub>
</div>
