# Protocole Zéro-Régression — Ingénierie & Verrouillage Design Max

La plus grande faiblesse des workflows IA sur le design est la **régression au fil des itérations** : un site, une application ou un PowerPoint superbe au tour 1 se dégrade au tour 3 (couleurs codées en dur, rayons incohérents, polices qui dérivent, sections cassées, textes qui débordent).

Ce protocole impose des **garde-fous déterministes** pour garantir que chaque modification élève le livrable sans jamais dégrader l'existant.

---

## 1. Le Contrat `design-lock.json` (Source de Vérité Immuable)

Pour tout projet (site, app, dashboard, deck PowerPoint, rapport PDF) qui comporte plusieurs fichiers ou qui sera amené à évoluer :

### Règle n°1 : Read-Before-Edit
Avant **toute** création de composant supplémentaire ou retouche d'un projet existant :
1. Cherche s'il existe un fichier `design-lock.json` à la racine du projet.
2. **S'il existe** : lis-le en premier. Tu as **interdiction stricte** d'inventer une nouvelle couleur, une nouvelle police, un nouveau rayon ou un nouveau breakpoint qui viole ce contrat, sauf si l'utilisateur demande explicitement un rebranding / changement de DA.
3. **S'il n'existe pas encore** (nouveau projet multi-fichiers ou refonte) : crée `design-lock.json` dès l'étape **Tokens First**.

### Schéma strict `design-lock.json`

Le schéma JSON officiel est publié dans [`schemas/design-lock.schema.json`](../schemas/design-lock.schema.json) avec un exemple complet prêt à copier dans [`schemas/design-lock.example.json`](../schemas/design-lock.example.json).

`audit_tokens.py` valide strictement ce schéma (clés obligatoires, types, formats `#HEX`/`oklch(...)`, rejet des clés inconnues avec suggestion d'alias). **Toute validation avec `0` contrôle exécuté renvoie `UNVERIFIED` (code 2), jamais `APPROVED`.**

```json
{
  "$schema": "./design-lock.schema.json",
  "schema_version": "2.5",
  "project": "Nom du Projet",
  "deliverable_type": "dashboard",
  "direction_chosen": "Direction A — Clarté Suisse",
  "archetype": "Obsidian Spatial",
  "colors": {
    "bg_canvas": "#0A0B0E",
    "surface_lowest": "#07080A",
    "surface_low": "#0F1116",
    "bg_surface": "#13161D",
    "surface_high": "#1A1E27",
    "surface_highest": "#222733",
    "text_primary": "#F2F4F8",
    "text_secondary": "#A6AEBC",
    "text_muted": "#848D9E",
    "accent_primary": "#34D399",
    "accent_on_primary": "#071912"
  },
  "typography": {
    "display": "Space Grotesk",
    "body": "Plus Jakarta Sans",
    "mono": "JetBrains Mono",
    "scale_px": {
      "display": 56,
      "h1": 38,
      "h2": 26,
      "h3": 19,
      "body": 16,
      "small": 13
    }
  },
  "geometry": {
    "spacing_base_px": 4,
    "radii_px": [0, 6, 12, 20, 9999],
    "corner_shape": "squircle",
    "concentric_nesting": true,
    "max_glass_layers_per_view": 1
  },
  "motion": {
    "scheme": "standard",
    "forbid_transition_all": true,
    "require_reduced_motion": true,
    "require_reduced_transparency": true
  }
}
```

---

## 2. Les 10 Invariants Techniques Anti-Régression

Lors de chaque génération ou édition, respecte ces **10 invariants non négociables** :

1. **Zéro valeur chromatique en dur hors tokens** : Aucun `#hex`, `rgb()`, `hsl()` ou `oklch()` dans les composants UI ou pages HTML/JSX/CSS — tout passe par `var(--sys-*)` ou les classes sémantiques du thème (ou le dictionnaire `THEME` central en Python/JS pour PowerPoint).
2. **Zéro `transition: all`** : Toujours lister explicitement les propriétés animées en séparant la courbe *Spatial* (`transform`, `width`, `border-radius`) de la courbe *Effects* (`opacity`, `background-color`, `color`, `border-color`).
3. **Zéro Layout Shift d'interaction (CLS = 0)** :
   - Ne jamais changer `font-weight`, `border-width` ou `padding` au `:hover` / `:active` si cela modifie la boîte géométrique (utiliser `box-shadow: inset 0 0 0 1px ...`, `outline`, ou l'axe variable `GRAD`).
   - Toujours fixer `width`/`height` ou `aspect-ratio` sur chaque `<img>`, `<video>`, `<canvas>` et conteneur skeleton.
4. **Échelle de `z-index` verrouillée** : Utilise exclusivement des paliers nommés (`--z-base: 1`, `--z-sticky: 20`, `--z-glass-nav: 40`, `--z-drawer: 60`, `--z-modal: 80`, `--z-toast: 100`). Jamais de `z-index: 99999` pour "forcer" un bug d'empilement.
5. **Zéro `!important` de panique** : Si une règle CSS ne s'applique pas, corrige la spécificité ou l'ordre `@layer` (`@layer reset, tokens, base, components, utilities;`), ne colle jamais de `!important` (sauf utilitaire `sr-only` / `@media print` / `prefers-reduced-motion`).
6. **Concentricité préservée** : Tout conteneur arrondi contenant un sous-bloc proche du bord utilise `R_inner = max(0px, R_outer - padding)`.
7. **Fallbacks Média Système obligatoires** :
   - Si `backdrop-filter` est utilisé → bloc `@media (prefers-reduced-transparency: reduce)` présent.
   - Si `@keyframes` ou `transition` sur `transform` est utilisé → bloc `@media (prefers-reduced-motion: reduce)` présent.
8. **Chirurgie Minimale (*Surgical Patching*)** : Lorsqu'on modifie une section, une route ou une slide existante :
   - Ne réécris **pas** les sections adjacentes qui fonctionnent.
   - Ne renomme **pas** les variables CSS existantes utilisées ailleurs.
   - Vérifie avec `git diff` (si dépôt Git) ou avec la baseline `check_regression.py --verify` qu'aucun token ou composant non ciblé n'a été altéré.
9. **Résilience aux contenus extrêmes (*Stress-Testing*)** :
   - Un titre traduit 40% plus long (français/allemand vs anglais) ne doit pas casser la carte (`min-width: 0` sur les enfants flex/grid, `overflow-wrap: break-word`, `line-clamp` propre si nécessaire).
   - Un tableau ou KPI avec `0`, `1 248 930,45 €` ou `-14,2%` reste aligné (`font-variant-numeric: tabular-nums`, `white-space: nowrap` sur les montants).
10. **Intégrité Géométrique PowerPoint (`.pptx`)** :
    - Aucune boîte de texte hors du canvas `13.333" × 7.5"`.
    - Aucune collision involontaire entre deux boîtes de texte sur la même slide.
    - Aucune police inférieure à `10pt` (hors notes techniques `9pt`), aucun mur de texte `> 75 mots`.

---

## 3. Pipeline Automatisé de Non-Régression (Les 3 Gardiens)

Exécute systématiquement les scripts du dossier `scripts/` d'après la nature du livrable :

### Gardien 1 — Tokens, OKLCH & Surfaces Tonales (`audit_tokens.py`)
```powershell
python .agents/skills/design-max/scripts/audit_tokens.py design-lock.json
# Fonctionne aussi sur tokens.css ou design-tokens.json (#hex et oklch() supportés)
```
- Valide tous les ratios WCAG 2.1 AA (`≥ 4.5:1` texte, `≥ 3.0:1` UI/accents).
- Valide la **monotonie perceptuelle** des 5 conteneurs de surface (`lowest` → `low` → `surface` → `high` → `highest`).
- Valide le ratio typographique Display/Body et bloque les clichés AI-Slop.

### Gardien 2 — Code Statique, CSS 2026 & Baseline Diff (`check_regression.py`)
```powershell
# 1. Enregistrer l'empreinte de référence une fois la V1 propre :
python .agents/skills/design-max/scripts/check_regression.py ./src --lock design-lock.json --save-baseline .design-baseline.json

# 2. Après chaque ajout ou modification, vérifier qu'aucune régression n'est apparue :
python .agents/skills/design-max/scripts/check_regression.py ./src --lock design-lock.json --verify .design-baseline.json
```
- Bloque les couleurs `#hex` codées en dur hors fichiers de tokens.
- Bloque `transition: all`, les `z-index` sauvages (`> 1000`), les `!important` abusifs et les restes de `Lorem ipsum` / `TODO`.
- Vérifie la présence de `prefers-reduced-motion` et `prefers-reduced-transparency` (si `backdrop-filter` détecté), et alerte en cas de surcharge de couches glass.
- Compare avec `.design-baseline.json` pour détecter toute suppression accidentelle de variable CSS `--*` ou dérive des tokens verrouillés.

### Gardien 3 — Rendu Réel Desktop & Mobile (`audit_render.py`, Playwright)
```powershell
python skills/design-max/scripts/audit_render.py index.html --out-dir ./audit-shots --json ./audit-shots/report.json
```
- Charge la page réelle dans Chromium sur `1440×900` et `390×844` et mesure : taille réelle des textes HTML **et SVG** (`getScreenCTM`), collisions de labels SVG, zones tactiles (`≥ 44×44px` mobile), débordements horizontaux (`scrollWidth <= innerWidth`) et contraste effectif WCAG AA.
- Enregistre les captures Desktop/Mobile destinées au **Juge visuel séparé** ([visual-judge.md](./visual-judge.md)).
- Renvoie **`UNVERIFIED` (code 2)** si Playwright est absent ou si `0` contrôle s'est exécuté.

### Gardien 4 — Géométrie & Typographie PowerPoint (`audit_pptx.py`)
```powershell
python .agents/skills/design-max/scripts/audit_pptx.py presentation.pptx --lock design-lock.json
```
- Inspecte directement le XML OpenXML interne du `.pptx` (zéro dépendance externe) :
  - Vérifie le format 16:9, détecte toute forme qui déborde des bords de la slide, détecte les **collisions géométriques (chevauchements)** entre zones de texte, signale les textes `< 10pt`, les slides surchargées (`> 75 mots`) et les dérives de polices.
- À compléter **toujours** par la conversion visuelle PNG + inspection image quand LibreOffice/Python rendu est disponible.

---

## 4. Matrice de Validation Multi-Contexte Avant Livraison

Pour tout livrable Web / Application important, vérifie mentalement et visuellement ces **6 contextes** :
1. **Desktop Large** (`1440 × 900`) — équilibre des gouttières, `max-width` respecté.
2. **Tablette / Split-screen** (`768 × 1024`) — grilles 3-4 colonnes repliées en 2 colonnes sans écrasement.
3. **Mobile Standard** (`390 × 844`) — zéro scroll horizontal, cibles tactiles `≥ 44px`, Hero lisible sans coupure.
4. **Thème Clair & Sombre** *(si bi-thème)* — hiérarchie tonale des 5 surfaces préservée, accents désaturés/ajustés en sombre.
5. **Accessibilité Système** — `prefers-reduced-motion` + `prefers-reduced-transparency` + navigation clavier `Tab` (`:focus-visible`).
6. **Contenu Réel Extrême** — chaînes vides (*Empty state*), chaînes longues, chargement (*Skeleton*) et erreur (*Error recovery*).
