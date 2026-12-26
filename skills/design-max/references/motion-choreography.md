# Chorégraphie : concevoir le mouvement avant de le coder

## Sommaire
1. Le motif moteur
2. La partition
3. Ressorts
4. Douze gestes de métier
5. Récit au défilement
6. Geste et interruption
7. Langage par archétype

## 1. Le motif moteur
Un projet mémorable répète **une seule idée physique**, tirée du sujet, à toutes les échelles.

| Sujet | Motif | Signature | Soutien |
| :--- | :--- | :--- | :--- |
| Cabinet d'architecture | des plans coulissent | Lames | titres qui surgissent de fentes |
| Banque privée | la lumière révèle | Iris | halo au pointeur, compteurs |
| Messagerie | la matière rebondit | Métamorphose | ressort `bouncy` au toucher |
| Média | la page se tourne | Rideau | glissement avant / retour |
| Logistique | les choses circulent | Avant / retour | tracé SVG, réorganisation FLIP |

Écrire la phrase : « Ici, tout **[verbe]** parce que **[fait du sujet]**. » Si la phrase marche pour n'importe quel projet, chercher encore.

## 2. La partition
Avant le code, écrire la partition de la signature :

| Temps (ms) | Acteur | Propriété | Courbe |
| ---: | :--- | :--- | :--- |
| 0 | bouton | scale 0.97 | snap |
| 80 | ancienne vue | translate, opacity | sortie |
| 160 | élément partagé | position, taille | emphase |
| 420 | titre | translate par mot | décélération |
| 600 | actions | opacity | effets |

Règles : un seul acteur principal à la fois ; chevaucher les temps (60–80 %) au lieu de les enchaîner ; l'action redevient possible avant la fin du décor.

## 3. Ressorts
Générer, ne pas inventer les points : `python scripts/spring.py --duration 0.5 --bounce 0.2 --name hero`. Toujours employer la durée imprimée avec sa courbe.

| Jeton | Rebond | Usage |
| :--- | :--- | :--- |
| `snap` | 0 | toggles, menus, pro / finance |
| `soft` | 0.12 | cartes, réorganisation, révélations |
| `bouncy` | 0.32 | moments joyeux, rares |

Aucun rebond sur `opacity` et les couleurs. Une courbe CSS ne conserve pas la vitesse : pour un geste, utiliser `DMotion.follow`.

## 4. Douze gestes de métier
1. **Anticipation** : légère compression avant un départ ample.
2. **Masquer plutôt que fondre** : un texte sort d'une fente, il ne se dissout pas.
3. **Continuité** : ce qui reste à l'écran ne disparaît jamais pour réapparaître.
4. **Origine** : un élément naît de ce qui l'a provoqué (menu depuis son bouton).
5. **Asymétrie** : sortie courte, entrée longue.
6. **Décalage décroissant** : resserrer les délais en fin de série.
7. **Profondeur** : l'arrière-plan bouge moins que le premier plan.
8. **Masse** : grand objet, plus lent ; petit objet, plus vif.
9. **Silence** : 100ms d'immobilité avant le moment fort.
10. **Un seul rebond** : sur l'élément héros, jamais sur la série.
11. **Réversibilité** : fermer rejoue l'ouverture à l'envers, vers la même place.
12. **Repos** : aucune boucle décorative. Tout mouvement automatique de plus de 5s doit pouvoir être mis en pause.

## 5. Récit au défilement
`data-mk-scroll` expose `--mk-progress` (0 → 1). Section haute + contenu `position: sticky` :

```css
.scene { height: 300vh; }
.scene > .stage { position: sticky; top: 0; height: 100vh; overflow: clip; }
.stage .word { opacity: clamp(.15, calc(var(--mk-progress) * 4 - var(--i)), 1); }
```

- Trois temps au plus : installer, transformer, conclure.
- Jamais de détournement de la molette : le défilement reste celui du système.
- Sur mobile ou écran bas, vérifier que rien ne dépasse de la scène collante.
- En mouvement réduit, afficher l'état final, sans hauteur vide inutile.

## 6. Geste et interruption
- Pendant le geste, suivre le doigt (`jump`) ; au relâchement, rejoindre la cible avec la vitesse du doigt (`jump(x, vitesse)` puis `set(cible)`).
- Toute animation peut être interrompue : ne jamais désactiver les clics en attendant la fin.
- Le geste a toujours un équivalent au clic et au clavier.

## 7. Langage par archétype
Choisir selon l'archétype de `creative-direction.md`, puis ajuster au sujet :

| Tempérament | Signature | Ressort | Durées |
| :--- | :--- | :--- | :--- |
| Calme, luxe | Iris, Fenêtre au défilement | snap | longues, peu nombreuses |
| Éditorial | Rideau, Titre masqué | snap | contrastées |
| Productivité | Métamorphose, FLIP | snap / soft | courtes (< 450ms) |
| Grand public | Métamorphose | soft / bouncy | moyennes |
| Technique | Avant / retour, Tracé | snap | courtes |
| Expérimental | Lames | soft | amples |
| Marque forte, événement | Voile | snap | brèves |
