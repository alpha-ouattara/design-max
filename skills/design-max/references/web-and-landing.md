# Sites Web & Landing Pages — Craft Studio

Guide spécialisé pour concevoir des sites vitrines, landing pages SaaS, portfolios, pages produit et sites éditoriaux (HTML/CSS, React, Next.js, Tailwind, Astro, Vue).

---

## 1. Anatomie d'un Above-the-Fold (Hero) Inoubliable

Le premier écran (`1440×900` desktop, `390×844` mobile) décide 80% de la perception de qualité :

1. **Navigation frugale** :
   - Hauteur `64–76px`, max **4 à 5 liens** de navigation + 1 CTA clair.
   - Zéro barre de recherche inutile, zéro double header surchargé.
   - Option sticky discrète avec léger `backdrop-filter: blur(12px)` et bordure `1px` qui n'apparaît qu'au scroll.
2. **Hiérarchie du Hero** :
   - **Kicker / Eyebrow** optionnel, sobre et factuel (pas de pilule néon cliché).
   - **Headline H1** : 4 à 10 mots maximum, bénéfice ou promesse franche, typographie expressive avec `text-wrap: balance`.
   - **Sous-titre** : 1 à 2 lignes max (`max-width: 54ch`), concret, zéro jargon creux.
   - **Action** : **1 CTA primaire** à fort contraste + éventuellement 1 lien/bouton secondaire discret (jamais 3 boutons concurrents).
   - **Preuve ou Visuel Héroïque** : un visuel fort, une maquette produit interactive/réaliste, une photographie éditoriale ou une composition typographique/Bento — jamais un espace vide maladroit ni une illustration vectorielle générique "personnage plat violet".
3. **Budget vertical** : Le H1, le sous-titre, le CTA principal et le début du visuel clé doivent être visibles **sans scroller** sur un laptop standard (`1366×768` / `1440×900`).

---

## 2. Cadence & Variété des Sections (Anti-Monotonie)

**Règle d'or :** Ne jamais enchaîner deux sections ayant la même structure géométrique. Alterne les rythmes :

| Séquence type (Landing Page) | Layout recommandé | Rôle narratif |
| :--- | :--- | :--- |
| **1. Hero** | Asymétrique 60/40 ou Editorial centré monumental + visuel plein cadre | Promesse immédiate + preuve visuelle |
| **2. Preuve sociale** | Bandeau sobre (logos monochromes à 55% opacité OU 3 métriques clés en ligne) | Crédibilité sans bruit |
| **3. Problème / Tension** | Split éditorial 5/7 ou grande citation / manifeste sur fond contrasté | Créer l'enjeu |
| **4. Solution / Produit** | **Bento Grid asymétrique** (1 grande carte 2×2 + 2 moyennes + 1 large) ou Feature Showcase interactif (tabs/steps) | Montrer la valeur concrètement |
| **5. Deep-Dive / Workflow** | Alternance 2 colonnes sticky (texte qui défile + visuel fixe) ou frise horizontale numérotée (`01`, `02`, `03`) | Expliquer comment ça marche |
| **6. Preuve / Étude de cas** | Carte témoignage éditoriale unique (photo réelle + résultat chiffré) ou comparatif Avant/Après | Lever les objections |
| **7. Offre / Pricing** *(si applicable)* | 2 ou 3 colonnes max, 1 seule offre mise en avant sobrement, grille de fonctionnalités lisible | Convertir |
| **8. CTA Final** | Bloc à fort contraste (inversion light/dark intentionnelle), message court, 1 action nette | Clôturer avec autorité |
| **9. Footer** | Structuré, aéré (3–4 colonnes + signature typographique ou marque en grand discret) | Finition haut de gamme |

### Règles de cadence
- **Espacement inter-sections** : `96px–144px` sur desktop, `64px–80px` sur mobile.
- **Inversion de polarité** : Utiliser 1 à 2 sections sombres dans un site clair (ou inversement) crée un rythme éditorial naturel et évite l'effet "longue feuille blanche".
- **Conteneur maîtrisé** : `max-width: 1200px` à `1320px` (ou `1440px` pour layouts éditoriaux), gouttières latérales `clamp(1.25rem, 4vw, 3rem)`.

---

## 3. Visuels, Médias & Détails de Craft

- **Photographie & Visuels** :
  - Respecte des ratios d'aspect cohérents (`16/10`, `4/3`, `4/5`, `1/1`) avec `object-fit: cover`.
  - Évite les bordures blanches accidentelles autour des captures : intègre les screenshots UI dans un cadre propre (légère bordure `1px` interne + fond de surface subtil).
  - Si des images sont nécessaires et absentes, génère des visuels cohérents avec la DA ou conçois des maquettes UI HTML/SVG haute fidélité (ex: mini-dashboard interactif réel dans le Hero plutôt qu'une fausse image floue).
- **Iconographie** :
  - Une seule bibliothèque cohérente (ex: Lucide, Phosphor, Tabler) avec épaisseur de trait uniforme (`stroke-width: 1.5` ou `1.75`).
  - N'enferme pas systématiquement chaque icône dans un carré/cercle pastel. Une icône nue bien dimensionnée (`20–24px`) ou un repère numérique (`01`) est souvent plus élégant.
- **Micro-détails qui font "studio"** :
  - Transitions fluides sur les états interactifs (`180–250ms cubic-bezier(0.2, 0, 0, 1)`).
  - `focus-visible` stylé avec la couleur d'accent (`outline: 2px solid var(--accent); outline-offset: 2px`).
  - Sélection texte personnalisée (`::selection`) harmonisée avec l'accent.
  - Mouvements de soutien (hors transition signature, voir `motion-transitions.md`) : scroll reveal subtil (translation `16–24px` + opacité, jamais de zoom excessif ni de rebond gadget) et respect strict de `@media (prefers-reduced-motion: reduce)`.

---

## 4. Responsive & Performance

- **Mobile-first réel (`390px`)** :
  - Aucun débordement horizontal (`overflow-x: clip` uniquement en sécurité, mais corriger la vraie cause).
  - Grilles Bento/multi-colonnes qui se replient proprement en 1 colonne avec ordre logique.
  - Menu mobile propre (drawer ou overlay minimaliste avec cibles tactiles ≥ `44×44px`).
  - Typographie Hero fluide (`clamp`) pour qu'un mot long ne casse jamais la mise en page sur mobile.
- **Polices Web** :
  - Charger les Google Fonts / fontes locales avec `display=swap` et un fallback métriquement proche.
  - Ne charger que les graisses réellement utilisées (ex: `400, 500, 600, 700`).
- **Sémantique HTML** : Un seul `<h1>`, hiérarchie `h2/h3` respectée, balises `<header>`, `<main>`, `<section>`, `<footer>`, `alt` descriptifs.
