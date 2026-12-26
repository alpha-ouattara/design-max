# Motion & Transitions signature

Objectif : **un moment dont on se souvient**, entouré d'un mouvement discret. Si tout bouge, rien ne marque.

**Lire ensuite, dans cet ordre :** [motion-choreography.md](./motion-choreography.md) (motif moteur et partition, avant de coder), puis [motion-recipes.md](./motion-recipes.md) (au moment de coder).

## 1. La règle 1 + 3
- **1 transition signature** par projet : ample, liée au sujet, placée sur le moment qui compte (changement de vue, ouverture d'un détail, passage de chapitre).
- **3 mouvements de soutien** au plus : entrée échelonnée, retour au toucher, révélation au défilement.

Inscrire dans la Fiche DA : `Motion : [signature] sur [moment], parce que [lien avec le sujet]`.

## 2. Choisir la signature
| Signature | Effet | Convient à | `data-vt` / classe |
| :--- | :--- | :--- | :--- |
| **Métamorphose** (élément partagé) | La carte devient la page de détail | Catalogue, portfolio, app | `view-transition-name` |
| **Iris** | La nouvelle vue s'ouvre depuis le point cliqué | Changement de thème, mode, univers | `iris` |
| **Rideau** | La nouvelle vue balaie l'ancienne en biais | Éditorial, agence, événement | `curtain` |
| **Profondeur** | L'ancienne recule, la nouvelle monte | SaaS, dashboard, navigation hiérarchique | `depth` |
| **Titre masqué** | Les lignes surgissent d'une fente | Hero, ouverture de chapitre | `.mk-lines` |
| **Fenêtre au défilement** | Le visuel s'élargit jusqu'au plein cadre | Récit produit, étude de cas | `.mk-expand` |
| **Lames** | La vue se découvre par bandes obliques | Architecture, mode, expérimental | `slats` |
| **Voile** | Un aplat d'accent couvre puis découvre | Changement de chapitre, marque forte (tous navigateurs) | `veil` + `--mk-veil` |
| **Avant / retour** | Glissement selon le sens de navigation | Parcours en étapes, mobile | `forward`, `back` |

Code : [`assets/motion-kit/`](../assets/motion-kit/) (`motion.css`, `motion.js`, `demo.html`). Copier le CSS et le JS dans le projet, ne pas réécrire de mémoire.

```js
DMotion.transition(() => render(nextView), { type: 'curtain' });
DMotion.transition(() => toggleTheme(), { type: 'iris', event });
```

**Contraste de passage.** Iris, Rideau et Lames ne se voient que si l'ancienne et la nouvelle vue diffèrent nettement (fond, image, couleur). Sinon, changer le fond du chapitre ou prendre le Voile. Toujours le vérifier sur la planche.

## 3. Chorégraphie
| Moment | Durée | Courbe |
| :--- | :--- | :--- |
| Retour au toucher | 100–160ms | effets |
| Sortie | 200–300ms | accélération |
| Entrée | 350–500ms | décélération |
| Signature | 600–900ms | emphase |

- La sortie est plus rapide que l'entrée.
- Décalage d'entrée : 50–70ms entre éléments, 6 éléments au plus, total sous 400ms.
- Ordre : ce qui porte le sens d'abord, le décor ensuite.
- Une direction cohérente : avancer va vers la gauche ou le haut, revenir fait l'inverse.
- Animer `transform`, `opacity`, `clip-path`. Jamais `width`, `top`, `margin`.
- Une signature longue ne doit pas ralentir une action répétée : la réserver aux passages rares.

## 4. PowerPoint
| Transition | Usage |
| :--- | :--- |
| **Morph** | Signature : un même objet change de taille ou de place d'une slide à l'autre |
| **Fade** | Toutes les autres slides |
| **Push** | Changement de chapitre |

Pour le Morph, donner le **même nom commençant par `!!`** à l'objet sur les deux slides (`shape.name = "!!hero"`), puis :

```bash
python scripts/add_pptx_transitions.py deck.pptx -o deck-motion.pptx --default fade --morph 3,4 --push 6
```

Les numéros désignent la slide **d'arrivée**. LibreOffice et les exports PNG/PDF ne montrent pas le Morph : le faire vérifier dans PowerPoint.

## 5. PDF, emails, images
Pas d'animation fiable. Traduire l'intention par le rythme des pages ou un changement d'échelle.

## 6. Vérification (bloquant)
Exécuter puis **regarder la planche** :

```bash
python scripts/capture_motion.py page.html --click "[data-go=curtain]" --out motion.png
```

Pour le Voile ou toute séquence en plusieurs temps, ajouter `--timed 900`. L'outil ne mesure ni la fluidité ni la beauté. S'il est indisponible, dire que le motion n'a pas été vérifié.

- [ ] La signature est identifiable et justifiée en une phrase.
- [ ] Captures à 0 %, 50 % et 100 % de la transition : rien ne saute, rien n'est coupé.
- [ ] `prefers-reduced-motion` : contenu immédiat et complet.
- [ ] Contenu lisible sans JavaScript et sans View Transitions.
- [ ] Deux clics rapides ne laissent pas l'interface dans un état intermédiaire.
- [ ] Fluide sur un mobile modeste (ou dire que ce n'est pas testé).
