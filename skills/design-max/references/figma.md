# Travailler avec Figma

À lire quand le livrable est dans Figma, part d'un fichier Figma ou doit y retourner.

> Figma évolue vite. Plusieurs fonctions récentes (Motion, code layers, plugins génératifs, shaders) ont été lancées en bêta après Config 2026. Vérifier leur disponibilité et le plan requis avant de les promettre.

## 1. Avant de créer
- Inspecter le fichier existant : bibliothèques, variables, composants, styles. Réutiliser avant de créer.
- Avec le serveur MCP Figma : lire le contexte du design et les variables, puis contrôler par capture d'écran.
- Sans accès à Figma : le dire, et livrer tokens + spécifications de composants.

## 2. Ordre de construction
1. **Variables primitives** (couleurs brutes, échelle d'espacement, rayons).
2. **Variables sémantiques** qui pointent vers les primitives (`bg/canvas`, `text/primary`, `accent/primary`), avec des **modes** (clair, sombre). Le nombre de modes dépend du plan.
3. **Styles** de texte et d'effets.
4. **Composants** en auto layout, avec propriétés et variantes pour les états (voir les 6 états de `apps-and-dashboards.md`).
5. **Écrans** assemblés à partir des instances.

## 3. Règles de qualité
- Auto layout partout où le contenu peut varier ; choisir explicitement *Hug*, *Fill* ou *Fixed*.
- Aucune valeur en dur quand une variable existe.
- Calques nommés par rôle, jamais `Frame 427`.
- Tester chaque composant avec un libellé long, une valeur vide et la largeur mobile.

## 4. Passage au code
- Mêmes noms de tokens dans Figma et dans le code ; décider lequel fait foi en cas d'écart.
- Code Connect, si disponible, relie les composants Figma à ceux du dépôt.
- Mouvement : définir durées et courbes comme des tokens, et prévoir `prefers-reduced-motion`.

## Sources à consulter pour les nouveautés
- Chaîne YouTube officielle : [playlist Config 2026](https://www.youtube.com/playlist?list=PLXDU_eVOJTx65_s_f3kbLB12X_LB_Qtp1)
- [Récapitulatif officiel Config 2026](https://www.figma.com/blog/config-2026-recap/)
