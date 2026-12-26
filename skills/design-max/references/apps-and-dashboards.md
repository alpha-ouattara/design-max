# Applications, SaaS, Mobile UI & Dashboards

Guide spécialisé pour concevoir des interfaces produit haute densité, claires, rapides et tactiles (esprit Linear, Stripe, Raycast, Apple HIG).

---

## 1. Architecture d'Interface & Densité

Dans une application, le **chrome** (sidebar, topbar, bordures) doit s'effacer au profit des **données et actions** :

- **Ratio Chrome / Contenu** : Le chrome ne doit jamais dépasser 20–25% de l'écran desktop.
- **Navigation Desktop** :
  - Sidebar fixe ou repliable (`220–256px`), max 6–8 entrées primaires regroupées par logique métier (avec labels de groupe discrets `11px`).
  - Topbar frugale (`52–60px`) : fil d'Ariane ou titre de vue à gauche, recherche rapide (`⌘K`) et **1 action primaire** à droite.
- **Navigation Mobile** :
  - Bottom tab bar (3 à 5 destinations max) + cibles tactiles **≥ `44×44px`** (Apple HIG) / `48×48dp` (Material).
  - Respect des `safe-area-inset` (`env(safe-area-inset-bottom)`).
- **Système de densité** :
  - Utilise un espacement interne rigoureux : `16–20px` de padding dans les panneaux de dashboard, `12–16px` de gap entre cartes, hauteur de ligne de tableau `44–52px` (confortable, jamais tassé à `28px` sauf mode compact explicite).

---

## 2. Cartes KPI & Tableaux de Bord (Zero Fluff)

Une carte KPI sans contexte est inutile. Chaque indicateur clé doit contenir :
1. **Label clair** (`12–13px`, `text-secondary`, jamais de jargon opaque).
2. **Valeur principale** (`24–32px`, `font-weight: 600–700`, **`font-variant-numeric: tabular-nums`**).
3. **Contexte / Tendance** : delta chiffré + période de référence (ex : `+12,4% vs mois dernier`) avec badge sémantique subtil (vert/rouge désaturé) ou sparkline minimaliste.

### Règles de hiérarchie Dashboard
- **Bandeau supérieur** : 3 à 4 KPI critiques max sur une ligne (jamais 8 cartes KPI identiques empilées).
- **Zone principale (65–70%)** : 1 graphique décisionnel principal ou vue opérationnelle centrale.
- **Zone secondaire (30–35%)** : activité récente, alertes actionnables, répartition ou raccourcis.

---

## 3. Data Visualization Sans Chartjunk

- **Choix du graphique selon la question** :
  - Évolution dans le temps → **Courbe (line/area)** propre (max 3–4 séries).
  - Comparaison de catégories → **Barres horizontales** (étiquettes longues) ou verticales (étiquettes courtes).
  - Proportions (≤ 4 catégories) → **Barre empilée 100%** ou donut très fin avec valeur centrale. **Jamais de camembert 3D ni de donut à 8 parts.**
  - Corrélation / distribution → Scatter plot ou heatmap sobre.
- **Épuration radicale** :
  - Grille horizontale ultra-légère (`rgba(ink, 0.06)`), **aucune grille verticale** sauf exception temporelle.
  - Supprime les bordures de boîte autour du graphique.
  - Privilégie les **étiquettes directes** ou un tooltip net au survol plutôt qu'une légende complexe éloignée.
  - Palette data-viz harmonieuse et **daltonisme-friendly** (distinction par luminance + teinte, ex: bleu profond, teal, ambre, corail, ardoise).
  - Axe Y démarrant à `0` pour les graphiques en barres (ne jamais tronquer l'axe pour exagérer un écart).

---

## 4. Les 6 États Obligatoires de Tout Composant / Vue

Une app de niveau studio ne conçoit pas seulement le "happy path". Prévois systématiquement :

1. **Default** : repos calme, hiérarchie claire.
2. **Hover / Focus-Visible** : feedback immédiat (`120–160ms`), anneau de focus accessible (`2px solid var(--accent)`).
3. **Active / Selected** : indicateur non ambigu (fond `accent-subtle` + texte contrasté ou barre latérale `2–3px`).
4. **Loading** : **Skeleton screens** qui reflètent exactement la géométrie finale (jamais de spinner centré sur page blanche quand la structure est connue).
5. **Empty State** : jamais un tableau blanc vide ! Affiche un icône sobre, 1 titre clair, 1 phrase d'explication et **1 CTA d'action** (ex: *"Créer votre premier projet"*).
6. **Error State** : message humain expliquant quoi faire + bouton *Réessayer* ou lien de correction inline sous le champ fautif.

---

## 5. Formulaires, Tableaux & Micro-Interactions

- **Formulaires** :
  - Labels **toujours visibles au-dessus du champ** (jamais remplacés uniquement par un placeholder).
  - Largeur du champ proportionnelle au contenu attendu (un code postal ne fait pas 600px de large).
  - Validation inline au blur ou à la soumission, messages d'erreur précis sous le champ concerné.
  - Bouton primaire aligné logiquement, état `loading` pendant l'envoi pour éviter les doubles clics.
- **Tableaux de données** :
  - Texte aligné à gauche, **nombres et montants alignés à droite** (`tabular-nums`).
  - En-têtes discrets (`11–12px`, `font-weight: 500`, `text-secondary`, sticky si scrollable).
  - Hover léger sur les lignes, actions secondaires révélées proprement ou regroupées en menu `⋯`.
- **Feedback utilisateur** :
  - Toasts discrets (bas-droite ou haut-centre, durée 3–5s, bouton *Annuler* pour les actions destructives).
  - Modales réservées aux décisions critiques ou créations focalisées ; préférer les **drawers / slide-overs** pour éditer les détails d'un élément sans perdre le contexte de la liste.
