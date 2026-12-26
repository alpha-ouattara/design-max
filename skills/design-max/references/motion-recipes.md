# Recettes : kit et autres technologies

## Kit web (`assets/motion-kit/`)
Copier `motion.css` et `motion.js`, puis `const destroy = DMotion.mount();` (rappeler `mount` sur chaque vue rendue, après avoir appelé `destroy`).

| Besoin | Écriture |
| :--- | :--- |
| Changer de vue | `DMotion.transition(render, { type: 'slats' })` — `veil`, `depth`, `curtain`, `iris`, `slats`, `forward`, `back` |
| Carte → détail | `DMotion.morph(card, () => { render(); return hero; })` |
| Filtrer, trier | `DMotion.flip(list, render)` avec `data-key` stable (mettre à jour les nœuds, ne pas les recréer) |
| Titre | `data-mk-split="words"` ou `"chars"` (texte sans balises ; lettres : titres courts seulement) |
| Révélation | `data-mk-reveal` |
| Compteur | `<b data-mk-count="1284">1 284</b>` |
| Récit | `data-mk-scroll` + `var(--mk-progress)` |
| Pointeur | `.mk-magnetic`, `.mk-tilt`, `.mk-spot` |
| Tracé | `<path class="mk-draw" pathLength="1">` |
| Geste | `const f = DMotion.follow(x => el.style.translate = x + 'px')` |

Ne pas poser `.mk-magnetic`, `.mk-tilt` et `.mk-press` avec un autre `transform` sur le même élément : imbriquer.

## Autres technologies
Vérifier la version installée et sa documentation avant d'écrire une API.

| Cible | Élément partagé | Ressort | Mouvement réduit |
| :--- | :--- | :--- | :--- |
| React + Motion | `layoutId`, `AnimatePresence` | `transition={{ type: 'spring', bounce, duration }}` | `useReducedMotion()` |
| React natif | `<ViewTransition>` si la version le propose, sinon `startViewTransition` + `flushSync` | kit | kit |
| GSAP (déjà au projet) | `Flip` | `ease` | `gsap.matchMedia()` |
| SwiftUI | `matchedGeometryEffect` | `.spring(duration:bounce:)` | `accessibilityReduceMotion` |
| Jetpack Compose | `SharedTransitionLayout` | `spring()` | réglage système des animations |
| Flutter | `Hero` | `SpringSimulation` | `MediaQuery.disableAnimationsOf` |

`data/motion.csv` (catalogue tiers, orienté GSAP) donne des extraits. En cas de désaccord, les références `motion-*.md` priment ; ne pas ajouter GSAP pour un effet que le kit couvre.

## Vidéo
Pour un MP4 ou un GIF, le kit ne suffit pas : partir de la même partition, produire image par image, puis contrôler des images à 0, 25, 50, 75 et 100 %.
