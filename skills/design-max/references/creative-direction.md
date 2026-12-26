# Direction Artistique Adaptative — Creative Direction System

Ce guide permet de bâtir en 2 minutes une direction artistique sur-mesure, ancrée dans le secteur, l'audience et la personnalité réelle du projet — jamais un template recyclé.

---

## 1. Matrice des 7 Archétypes Esthétiques

Sélectionne **1 archétype dominant** (et éventuellement 1 nuance secondaire à 20%) selon le sujet du projet :

| Archétype | Domaines idéaux | Surfaces & Couleurs | Typographie recommandée | Formes & Détails |
| :--- | :--- | :--- | :--- | :--- |
| **1. Editorial Luxury** | Immobilier, mode, hospitalité, vin, conseil prestige, architecture | Papier chaud `#F7F4EF` ou encre `#0E0E10`, bronze/bordeaux/forêt en accent unique | **Display** : Cormorant Garamond, Playfair Display, Instrument Serif<br>**Body** : Plus Jakarta Sans, DM Sans | Filets `1px`, rayons `0–2px`, photos plein bord, marges XXL, numérotation éditoriale (`01 / 04`) |
| **2. Swiss Precision** | Fintech, data, ingénierie, industrie, B2B technique, rapports analytiques | Blanc pur `#FFFFFF` / gris froid `#F4F5F7`, encre `#111318`, 1 accent primaire franc (vermilion `#E03A24`, cobalt `#1D4ED8`) | **Display & Body** : Neue Haas / Helvetica Neue / Inter Tight / Manrope<br>**Mono** : JetBrains Mono, IBM Plex Mono | Grille visible ou rigoureuse, bordures nettes, `tabular-nums`, rayons `2–6px`, asymétrie mathématique |
| **3. Obsidian Spatial** | DevTools, cybersécurité, hardware, SaaS pro, audio, IA sérieuse | Charbon profond `#090A0D`, surfaces `#111318` & `#181B22`, bordures `rgba(255,255,255,0.08)`, 1 accent lumineux précis (émeraude, ambre, glace) | **Display** : Geist, Satoshi, Space Grotesk<br>**Body** : Geist, Plus Jakarta Sans<br>**Mono** : JetBrains Mono | Profondeur par luminance + hairline borders, lueur radiale très subtile (≤8% opacité), rayons `8–12px` |
| **4. Warm Craft** | Food, bien-être, artisanat, éducation, marques DTC, santé moderne | Crème `#FAF7F2`, sable `#EFE9DF`, terre cuite `#C85A32` ou sauge `#3D5A45`, encre chaude `#1F1C18` | **Display** : Fraunces, Newsreader, Recoleta<br>**Body** : Outfit, DM Sans, Source Sans 3 | Rayons doux `12–20px`, textures papier subtiles, illustrations organiques, contraste doux mais lisible |
| **5. Executive Clarity** | Pitch decks, comités de direction, M&A, stratégie, PowerPoint B2B | Albâtre `#FAFBFC` / blanc `#FFFFFF`, bleu nuit `#0F223D` ou ardoise `#1E293B`, 1 accent confiance (teal `#0D7A72`, or mat `#B8860B`, bleu `#1E56A0`) | **Web** : Manrope + Source Serif 4<br>**PPTX safe** : Aptos / Segoe UI / Georgia / Calibri Light structuré | Hiérarchie ultra-lisible, graphiques annotés, zéro effet gadget, callouts nets à bordure gauche |
| **6. Bold Neo-Editorial** | Agences créatives, studios, culture, événements, média, startups audacieuses | Contraste fort noir/blanc + blocs chromatiques francs (jaune acide, bleu Klein, orange international) | **Display** : Syne, Clash Display, Bricolage Grotesque<br>**Body** : Switzer, DM Sans | Typographie monumentale (`clamp(3rem, 8vw, 7.5rem)`), layouts asymétriques, marquages typographiques forts |
| **7. Tactile Product** | Apps grand public, productivité, SaaS moderne (esprit Stripe / Linear / Apple) | Blanc cassé `#FAFAFA`, cartes `#FFFFFF` à bordure hairline + ombre douce multicouche, 1 accent vif et propre | **Display & Body** : Geist, SF Pro / Plus Jakarta Sans<br>**Mono** : JetBrains Mono | Rayons `10–16px`, surfaces tactiles, micro-interactions physiques, captures UI nettes |

---

## 2. Architecture Chromatique (Règle 60 / 30 / 10)

Ne choisis jamais des couleurs au hasard. Construis toujours une **palette fonctionnelle à 8 rôles** :

1. **`bg-canvas`** (60%) : Fond principal. Préfère les neutres légèrement teintés (ex: `#F8F7F4` chaud, `#F6F8FA` froid, `#0B0D11` sombre) au `#FFFFFF` aveuglant ou `#000000` mort.
2. **`bg-surface`** (25%) : Cartes, panneaux, barres latérales. En light mode : plus clair ou légèrement plus dense que le canvas. En dark mode : **+4% à +8% de luminance** par niveau d'élévation.
3. **`bg-surface-elevated`** (5%) : Popovers, éléments actifs, hover states.
4. **`border-subtle`** : `rgba(ink, 0.08–0.12)` en light, `rgba(white, 0.08–0.12)` en dark.
5. **`text-primary`** : Jamais de noir pur sur blanc pur (préférer `#111318` ou `#1C1917`, contraste ~15:1 confortable) ni de blanc pur sur noir pur (préférer `#F3F4F6` ou `#EDEDEA`).
6. **`text-secondary`** : Pour descriptions et sous-titres. **Doit rester ≥ 4.5:1** sur `bg-canvas` et `bg-surface`.
7. **`text-muted`** : Pour métadonnées, horodatages, légendes (≥ 4.5:1 pour texte normal, ou ≥ 3:1 si grande taille/UI).
8. **`accent-primary`** (≤ 10%) : **Une seule couleur héroïque** + sa variante `accent-hover` et `accent-subtle` (teinte à 8–12% d'opacité pour les fonds de badges/highlights).
   - **Couleurs sémantiques** (`success`, `warning`, `danger`, `info`) : légèrement désaturées pour s'harmoniser avec la température de la palette principale.

### Règles d'or couleur
- **Mode sombre réussi** : désature les accents de 10–15% et augmente légèrement leur luminosité pour éviter la vibration optique sur fond sombre.
- **Harmonie de température** : si ton fond est chaud (crème/ivoire), tes gris doivent être chauds (stone/taupe), jamais gris-bleu froid.

---

## 3. Système Typographique

### Échelle modulaire recommandée (Ratio `1.25` Major Third ou `1.333` Perfect Fourth)

| Rôle | Web (CSS fluide) | App / Dashboard | Slides 16:9 (pt) | Interlignage | Tracking |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Display / Hero** | `clamp(2.75rem, 6vw, 5.25rem)` | `28–36px` | `38–52pt` | `1.02–1.10` | `-0.03em` |
| **H1 / Titre de page** | `clamp(2rem, 4vw, 3.25rem)` | `22–26px` | `26–32pt` | `1.10–1.18` | `-0.025em` |
| **H2 / Section** | `clamp(1.5rem, 2.5vw, 2.125rem)` | `18–20px` | `18–22pt` | `1.20–1.25` | `-0.015em` |
| **H3 / Carte** | `1.125rem–1.35rem` | `15–16px` | `14–16pt` | `1.30` | `-0.01em` |
| **Body / Corps** | `1rem–1.125rem` (`16–18px`) | `14px` | `13–15pt` | `1.55–1.65` | `0` |
| **Small / Meta** | `0.875rem` (`14px`) | `12–13px` | `11–12pt` | `1.45` | `0` |
| **Eyebrow / Kicker** | `0.75rem` (`12px`) uppercase | `11px` uppercase | `10–11pt` uppercase | `1.2` | `+0.08em` |

### Règles typographiques strictes
- **Maximum 2 familles** (+ 1 monospace uniquement pour code, chiffres financiers ou identifiants techniques).
- **Largeur de lecture (`measure`)** : `max-width: 65ch` pour tout paragraphe de texte courant.
- **Orphelins évités** : utilise `text-wrap: balance` sur les titres et `text-wrap: pretty` sur les paragraphes en CSS.
- **Chiffres alignés** : `font-variant-numeric: tabular-nums` sur tous les KPI, tableaux, prix, compteurs et graphiques.

---

## 4. Rythme, Espacement & Profondeur

### Échelle spatiale (base `4px` / `8px`)
Utilise uniquement ces crans : `4, 8, 12, 16, 24, 32, 48, 64, 96, 128px`.
- **Proximité** : l'espace entre un titre et son paragraphe (`8–12px`) doit être nettement plus petit que l'espace entre deux blocs distincts (`32–48px`) ou deux sections (`96–144px`).
- **Padding de carte** : `20–32px` (jamais étriqué à `8–12px`).

### Stratégie de profondeur (choisir UNE approche par projet)
- **A. Hairline / Architectural** : `border: 1px solid var(--border-subtle)`, pas d'ombre (ou ombre micro au hover). Idéal *Swiss Precision*, *Obsidian Spatial*, *Editorial Luxury*.
- **B. Soft Layered Shadows** : ombres multicouches réalistes teintées par l'encre du thème (jamais `0 10px 30px rgba(0,0,0,0.25)` baveux) :
  ```css
  box-shadow:
    0 1px 2px rgba(15, 23, 42, 0.04),
    0 8px 24px -4px rgba(15, 23, 42, 0.06);
  ```
  Idéal *Tactile Product*, *Warm Craft*.

---

## 5. Gabarit de Fiche DA Express (à produire en début de gros projet)

```markdown
### Direction Artistique — [Nom du Projet]
- **Archétype** : [ex. Obsidian Spatial + nuance Swiss Precision]
- **Intention** : [1 phrase sur l'émotion et le positionnement visuel]
- **Palette** : Canvas `#...` · Surface `#...` · Encre `#...` · Secondaire `#...` · Accent `#...`
- **Typographie** : Display `[Police]` · Body `[Police]` · Mono `[Police si besoin]`
- **Formes & Profondeur** : Rayons `[ex. 8px]`, bordures hairline `1px`, grille `[12 col / 16:9]`
- **Signature visuelle** : [1 détail distinctif unique au projet]
```
