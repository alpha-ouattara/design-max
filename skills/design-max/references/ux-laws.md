# Lois UX appliquées

Les lois répertoriées sur [lawsofux.com](https://lawsofux.com/fr/) (Jon Yablonski), reformulées en décisions de conception et en contrôles. Ce sont des heuristiques : elles orientent un choix, elles ne le prouvent pas. Un test avec de vrais utilisateurs prime.

**Usage :** ne pas tout réciter. Choisir les 3 à 5 lois qui pèsent sur l'écran en cours, appliquer l'action, puis passer le contrôle.

## Sommaire
1. Décider et choisir
2. Mémoire et charge mentale
3. Percevoir et grouper
4. Agir et attendre
5. Habitudes et apprentissage
6. Motivation et souvenir
7. Arbitrages de conception
8. Audit express

## 1. Décider et choisir
| Loi | Action | Contrôle |
| :--- | :--- | :--- |
| Hick | Réduire et hiérarchiser les choix ; découper une décision complexe en étapes | Une option recommandée est-elle visible ? |
| Surcharge de choix | Filtres, tri, valeur par défaut, comparaison côte à côte | Peut-on décider sans tout lire ? |
| Effet Von Restorff (isolement) | Une seule exception visuelle : l'action ou la donnée clé | Deux éléments se disputent-ils l'attention ? |
| Attention sélective | Placer l'information dans le flux de la tâche ; éviter ce qui ressemble à une publicité | Une alerte importante peut-elle être ignorée comme une bannière ? |
| Biais cognitifs | Présenter prix, défauts et risques sans manipulation | Aucun faux compte à rebours, case précochée payante ou refus culpabilisant |

## 2. Mémoire et charge mentale
| Loi | Action | Contrôle |
| :--- | :--- | :--- |
| Charge cognitive | Retirer ce qui ne sert pas la tâche | Chaque élément a-t-il un rôle ? |
| Mémoire de travail | Montrer plutôt que faire retenir : récapitulatif, valeurs conservées | Faut-il mémoriser quelque chose d'un écran à l'autre ? |
| Miller | Organiser en groupes. Ne pas invoquer « 7 ± 2 » pour limiter arbitrairement un menu | Les longues listes sont-elles structurées ? |
| Chunking | Découper numéros, formulaires et contenus en blocs titrés | La page se comprend-elle au survol ? |

## 3. Percevoir et grouper
| Loi | Action | Contrôle |
| :--- | :--- | :--- |
| Proximité | Espace à l'intérieur d'un groupe inférieur à l'espace entre groupes | Chaque label est-il plus près de son champ que du voisin ? |
| Région commune | Fond ou bordure pour délimiter un groupe quand l'espace ne suffit pas | Pas de cartes imbriquées inutiles |
| Similarité | Même apparence pour même fonction | Un lien ressemble-t-il à du texte, ou l'inverse ? |
| Connexion uniforme | Ligne, rail ou conteneur pour relier étapes et éléments liés | L'ordre d'un parcours est-il visible ? |
| Prägnanz | Formes et structures les plus simples possible | L'icône se lit-elle à 16px ? |

## 4. Agir et attendre
| Loi | Action | Contrôle |
| :--- | :--- | :--- |
| Fitts | Cibles grandes, proches du contexte ; actions destructives à l'écart | Cibles tactiles ≥ 44px sur mobile ? |
| Seuil de Doherty | Retour en moins de 400ms : état pressé, mise à jour optimiste réversible, skeleton | Chaque clic produit-il un signe immédiat ? |
| Flow | Ne pas interrompre ; sauvegarde automatique, raccourcis, annulation | Une modale coupe-t-elle une tâche en cours ? |

## 5. Habitudes et apprentissage
| Loi | Action | Contrôle |
| :--- | :--- | :--- |
| Jakob | Reprendre les conventions (logo vers l'accueil, panier en haut à droite) ; innover sur la signature, pas sur la navigation | Faut-il apprendre un geste inédit pour la tâche principale ? |
| Modèle mental | Employer les mots et la logique du métier | L'arborescence suit-elle l'utilisateur ou l'organigramme ? |
| Paradoxe de l'utilisateur actif | Aide contextuelle et états vides utiles plutôt qu'un tutoriel obligatoire | Peut-on commencer sans lire ? |

## 6. Motivation et souvenir
| Loi | Action | Contrôle |
| :--- | :--- | :--- |
| Gradient d'objectif | Progression visible et honnête | Sait-on ce qui reste à faire ? |
| Zeigarnik | Brouillons et reprise là où on s'est arrêté, sans notifications culpabilisantes | La tâche inachevée est-elle retrouvable ? |
| Pic-fin | Soigner le moment fort, la confirmation et la récupération d'erreur | Que voit-on à la toute fin ? |
| Position sérielle | Éléments importants au début et à la fin des listes et barres | Qu'y a-t-il au milieu ? |
| Effet esthétique-utilisabilité | Soigner le visuel, sans le laisser masquer des défauts | Le parcours a-t-il été testé indépendamment de son apparence ? |

## 7. Arbitrages de conception
| Loi | Action | Contrôle |
| :--- | :--- | :--- |
| Tesler | La complexité irréductible est portée par le système : préremplissage, détection | Demande-t-on une donnée déjà connue ? |
| Postel | Accepter espaces et formats variés ; restituer un format propre | Un numéro avec espaces est-il refusé ? |
| Occam | À résultat égal, la solution avec le moins d'éléments | Que peut-on retirer sans perte ? |
| Pareto | Concentrer le soin sur les quelques tâches les plus fréquentes | La tâche n°1 est-elle la plus rapide ? |
| Parkinson | Raccourcir le temps perçu et réel : autofill, moins d'étapes | La tâche dure-t-elle plus que nécessaire ? |

## 8. Audit express (parcours critique)
Pour chaque étape du parcours principal, noter : **constat → loi concernée → gravité (bloquant / gênant / mineur) → correction**. Ne citer une loi que si elle explique un problème observé.
