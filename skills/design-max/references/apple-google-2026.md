# Standards 2026 : Apple Liquid Glass (HIG 26) & Google Material 3 Expressive

Ce guide condense les avancées majeures d'**Apple (iOS 26 / macOS Tahoe 26 / visionOS 26 — Liquid Glass)** et de **Google (Material 3 Expressive)** pour produire des interfaces contemporaines, tactiles et durables — sans jamais tomber dans le "glassmorphism" amateur de 2020 ni dans l'excès décoratif.

---

## 1. Apple 2026 — Liquid Glass, Optique & Concentricité

### A. Séparation Stricte : Plan Fonctionnel vs Plan Contenu
La règle n°1 d'Apple HIG 26 est la **séparation des plans** :
- **Plan Fonctionnel (au-dessus)** : *Liquid Glass* est **exclusivement réservé aux contrôles flottants et à la navigation** (barres d'onglets, navbars sticky, toolbars flottantes, palettes de commandes `⌘K`, popovers, contrôles de lecture) sous lesquels le contenu défile.
- **Plan Contenu (en-dessous)** : Les listes, grilles Bento, cartes de données, articles et tableaux restent sur des **surfaces opaques ou tonales** nettes.
- **Interdit absolu ("Glass-on-Glass")** : Ne jamais superposer deux couches translucides l'une sur l'autre (ex: une carte en verre dans un panneau en verre). Cela additionne les flous, détruit le contraste et crée de la fatigue visuelle. **Maximum 1 plan de verre actif par région.**

### B. Physique Optique Web (vs Vieux Glassmorphism Amateur)
Oublie le cliché `background: rgba(255,255,255,0.2); box-shadow: 0 8px 32px black; border: 1px solid white`.
Un vrai matériau **Liquid Glass** en CSS repose sur 4 propriétés optiques sobres :
1. **Réfraction & Saturation** : `backdrop-filter: blur(20px) saturate(180%);`
2. **Neutralité chromatique** : La surface de verre est neutre (`oklch(0.98 0.005 H / 0.68)` en clair, `oklch(0.18 0.01 H / 0.64)` en sombre). C'est le contenu en dessous qui colore subtilement le verre. Seul le bouton d'action primaire reçoit une teinte franche (*Tinted Glass*).
3. **Reflet spéculaire directionnel (*Specular Highlight*)** : Un liseré lumineux interne ultra-fin simulant la lumière rasante sur l'arête supérieure, sans grosse ombre portée :
   ```css
   .liquid-glass-bar {
     background: var(--sys-glass-surface);
     backdrop-filter: blur(20px) saturate(180%);
     -webkit-backdrop-filter: blur(20px) saturate(180%);
     border: 1px solid var(--sys-glass-border);
     box-shadow:
       inset 0 1px 0 0 var(--sys-glass-specular),
       0 8px 24px -6px oklch(0 0 0 / 0.14);
   }
   ```
4. **Dégradation Accessible Obligatoire** :
   Tout composant *Liquid Glass* **doit** basculer en surface opaque haute lisibilité lorsque l'utilisateur active *Réduire la transparence* ou *Contraste élevé* :
   ```css
   @media (prefers-reduced-transparency: reduce) {
     .liquid-glass-bar {
       background: var(--sys-surface-container-high);
       backdrop-filter: none;
       -webkit-backdrop-filter: none;
     }
   }
   ```

### C. Concentricité Mathématique & Courbure Continue (`squircle`)
1. **Loi des rayons concentriques** : Lorsqu'un élément arrondi est imbriqué dans un conteneur arrondi avec un padding $P$, ils ne doivent **jamais** avoir le même `border-radius` (ce qui pince visuellement les coins). Applique systématiquement :
   $$R_{\text{interne}} = \max(0,\; R_{\text{externe}} - P)$$
   *Exemple* : Carte parent `border-radius: 20px` + `padding: 8px` → Image ou bouton enfant `border-radius: 12px`. En CSS, calcule-le dynamiquement :
   ```css
   .card {
     --card-radius: 20px;
     --card-pad: 8px;
     border-radius: var(--card-radius);
     padding: var(--card-pad);
   }
   .card-media {
     border-radius: max(0px, calc(var(--card-radius) - var(--card-pad)));
   }
   ```
2. **Courbure continue (*Superellipse / Squircle*)** : Élimine la cassure optique entre la ligne droite et l'arc de cercle grâce à l'amélioration progressive CSS 2026 :
   ```css
   .squircle-surface {
     border-radius: var(--radius-lg);
     corner-shape: squircle; /* Ignoré proprement par les anciens moteurs, natif sur les récents */
   }
   ```

---

## 2. Google 2026 — Material 3 Expressive (M3E)

### A. Ontologie de Tokens à 3 Niveaux (Architecture Anti-Casse)
Ne mélange jamais valeurs brutes et composants. Structure les tokens en 3 couches :
1. **Reference (`--ref-*`)** : Palette perceptuelle brute en **OKLCH**, échelle spatiale de base (`4px`, `8px`...).
2. **System (`--sys-*`)** : Rôles sémantiques (`--sys-surface-container`, `--sys-on-surface`, `--sys-primary`, `--sys-spring-spatial`). Le Light/Dark mode ne réassigne **que** la couche `--sys-*`.
3. **Component (`--comp-*`)** : Tokens locaux d'un composant pointant vers `--sys-*` (ex: `--comp-card-bg: var(--sys-surface-container-low)`).

### B. Élévation Tonale en 5 Paliers OKLCH (Zéro Ombre Sale)
Inspiré du système HCT de Google transposé en **OKLCH** natif navigateur : la profondeur d'une interface (notamment SaaS, apps et dark mode) se lit par **paliers de luminosité perceptuelle ($L$)** avec une micro-chroma constante ($C \approx 0.006 - 0.016$) calée sur la teinte ($H$) de la marque :

| Rôle Surface | Usage | Light Mode ($L$ indicatif) | Dark Mode ($L$ indicatif) |
| :--- | :--- | :---: | :---: |
| `surface-container-lowest` | Fond encastré, zone de code/canvas arrière | `0.995` | `0.11` |
| `surface-container-low` | Cartes secondaires au repos | `0.970` | `0.15` |
| `surface-container` | Surface standard (sidebar, cartes par défaut) | `0.950` | `0.18` |
| `surface-container-high` | Cartes mises en avant, hover, drawers | `0.930` | `0.22` |
| `surface-container-highest` | Popovers opaques, éléments sélectionnés, chips | `0.905` | `0.26` |

> **Pourquoi OKLCH ?** Contrairement au HSL où un jaune à 50% paraît éblouissant et un bleu à 50% sombre, un même $L$ en OKLCH produit exactement la **même luminosité perçue** quelle que soit la teinte, garantissant la stabilité des contrastes WCAG lors d'un changement de thème.

### C. Physique des Ressorts : Séparer *Spatial* et *Effects* (CRITIQUE)
C'est l'une des règles d'ingénierie les plus importantes de Material 3 Expressive :
- **Interdiction absolue de `transition: all`** !
- **1. Spatial Springs** *(position, `transform`, dimensions, `border-radius`)* : Ressorts vivants pouvant avoir un léger overshoot contrôlé (*Standard* `damping: 0.9` sobre ; *Expressive* `damping: 0.75–0.8` tactile), compilés en CSS `linear()` :
  ```css
  /* Standard Spatial (~350ms, sobre, précision Apple/Linear) */
  --sys-ease-spatial-standard: cubic-bezier(0.2, 0, 0, 1);
  /* Expressive Spatial (~450ms, ressort physique M3E avec léger rebond naturel) */
  --sys-ease-spatial-expressive: linear(
    0, 0.03 3.6%, 0.134 8.2%, 0.283 13.5%, 0.463 19.3%,
    0.771 29.5%, 1.05 41.3%, 1.13 49%, 1.04 61%, 0.99 74%, 1 100%
  );
  ```
- **2. Effects Springs** *(opacité, `background-color`, `color`, `border-color`, `box-shadow`)* : **Amortissement critique (`damping = 1.0`, ZÉRO overshoot)**, plus rapide (`150–220ms`), car une couleur ou une opacité qui rebondit crée un artefact visuel :
  ```css
  --sys-ease-effects: cubic-bezier(0.2, 0, 0, 1);
  --sys-duration-effects: 160ms;
  ```
- **Exemple d'application propre** :
  ```css
  .interactive-card {
    transition:
      transform var(--sys-duration-spatial, 350ms) var(--sys-ease-spatial-standard),
      border-radius var(--sys-duration-spatial, 350ms) var(--sys-ease-spatial-standard),
      background-color var(--sys-duration-effects, 160ms) var(--sys-ease-effects),
      border-color var(--sys-duration-effects, 160ms) var(--sys-ease-effects);
  }
  ```

### D. Shape Morphing & Typographie Variable Anti-Reflow
- **Shape Morphing d'état** : Donner une réponse tactile en modifiant le rayon au clic ou à la sélection (ex: un bouton ou onglet pill `999px` qui se tend à `12px` lorsqu'il est pressé ou actif, ou une carte `16px` → `24px` à l'expansion).
- **Axes Variables & Anti-CLS (`GRAD`)** : Sur une police variable supportant l'axe `GRAD` (ex: *Roboto Flex*, *Inter* / équivalent optique via `text-stroke` nul ou largeur réservée), varier le grade au survol/sélection épaissit optiquement le texte **sans changer la chasse horizontale des lettres**, éliminant tout décalage de mise en page (*Cumulative Layout Shift = 0*). Si la police n'a pas `GRAD`, ne change **jamais** `font-weight` au hover sur un élément inline non dimensionné !

---

## 3. Quand choisir Apple Optical vs Google Expressive ?

Ne mélange pas aveuglément tous les effets dans un même écran. Choisis le curseur juste dans ta Fiche DA :

| Dimension | Pôle **Apple 26 (Optical Calm)** | Pôle **Google M3E (Tactile Expressive)** |
| :--- | :--- | :--- |
| **Idéal pour** | Luxe, productivité pro, finance, macOS/iOS feel, decks exécutifs | Apps consumer, marques créatives, mobile-first, média, éducation, onboarding |
| **Navigation** | Barre flottante *Liquid Glass* neutre + reflet spéculaire `1px` | Navigation rail / pill bar tonale `surface-container-high` + indicateur morphing |
| **Formes** | Squircles concentriques constants (`R_out - pad`) | Contraste géométrique maîtrisé + *shape-morph* sur l'élément actif |
| **Motion** | *Standard Spatial* (amorti doux, zéro rebond superflu) | *Expressive Spatial* (ressort physique `damping ~0.8` sur les moments héros) |
| **Point commun obligatoire** | **5 paliers de surfaces OKLCH + Séparation Spatial/Effects + Fallbacks Accessibilité 100%** |
