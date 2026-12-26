# Applications, SaaS, Mobile UI & Dashboards

Guide spécialisé pour concevoir des interfaces produit haute densité, claires, rapides et tactiles (esprit Linear, Stripe, Raycast, Apple HIG & Ant Design Enterprise).

> **Consoles B2B & back-offices complexes (formulaires multi-sections, algorithmes de tokens, grille 24 col, masquage PII, stack `antd`) :** complète ce guide avec [references/enterprise-ui-patterns.md](./enterprise-ui-patterns.md).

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

- **Formulaires & Contrôles de saisie** :
  - **1 colonne verticale par défaut** (seuls des champs courts étroitement liés partagent une ligne) ; labels **toujours visibles au-dessus du champ** (jamais remplacés par un placeholder redondant).
  - Largeur du champ proportionnelle au contenu attendu (un code postal ne fait pas 600px de large).
  - **Sémantique des sélecteurs** : `Radio` pour **2 à 5** options visibles, `Select` au-delà de **5** options ; `Switch` réservé aux changements à **effet immédiat** (jamais couplé à un bouton *Enregistrer*), `Checkbox` pour les formulaires soumis ; associer `InputNumber` à `Slider` si une valeur exacte est attendue.
  - **Seuils d'édition & paramètres** : listes éditables (`≤3` champs inline, `2–5` tableau éditable, `6–8` panneaux repliables, `>8` Drawer) ; paramètres (`<7` plat, `7–15` sections titrées, `>15` onglets, **1 seul mode** effet immédiat OU soumission par page).
  - Validation inline au blur ou à la soumission, messages d'erreur précis sous le champ concerné, effacés dès correction.
  - **Maximum 1 bouton `primary` par groupe de décision**, libellé par un verbe d'action concret, état `loading` pendant l'envoi pour éviter les doubles clics.
- **Tableaux de données & Formatage** :
  - Texte aligné à gauche, **nombres et montants alignés à droite** (`tabular-nums`, séparateurs de milliers, unités en minuscules).
  - En-têtes discrets (`11–12px` ou `14px/600` en console dense, sticky si scrollable), **pas de zebra striping bruyant par défaut** (survol léger de ligne + filets fins).
  - Cellules sans donnée affichées `--` ou `-` (jamais vides), colonnes date/statut/actions en `white-space: nowrap`, actions par lot ancrées en bas de page.
  - Horodatage gradué (`<1m` → `<1h` → `<24h` → `MM-DD HH:MM` → `YYYY-MM-DD HH:MM`) et **masquage PII** (`***` ou partiel + *Afficher*) sur données sensibles.
- **Escalade du Feedback utilisateur** :
  - **Toast / Message global** : confirmations légères non bloquantes (3–5s, bouton *Annuler* pour actions réversibles).
  - **Alert inline** : erreurs critiques sur place (persistant, ne disparaît jamais sur timer).
  - **Notification** : résultats de tâches de fond ou demandes d'action différées.
  - **Drawer / Slide-over** : édition de détails ou formulaires `>8` champs sans perdre le contexte de liste.
  - **Modale / Page Résultat** : réservées aux décisions destructives/critiques ou fins de flux lourds (**max 2 actions** sur page Résultat).
