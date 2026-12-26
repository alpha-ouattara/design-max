# Systèmes Enterprise, Consoles Haute Densité & Dérivation Algorithmique (Standards Ant Design v6)

Guide spécialisé distillé à partir des spécifications et algorithmes d'[Ant Design v6](https://github.com/ant-design/ant-design) (licence MIT), harmonisé avec les **10 Lois Universelles de Design Max** (5 surfaces tonales OKLCH, WCAG AA strict, séparation *Spatial* / *Effects Springs*, `design-lock.json`).

**Quand charger ce guide :** back-offices B2B, consoles opérationnelles, ERP/CRM, tableaux de bord denses multi-colonnes, formulaires complexes, interfaces à fort volume de données ou projets utilisant la stack `antd` (`python scripts/search_catalog.py "<requête>" --stack antd`).

---

## 1. Les 4 Valeurs d'Arbitrage Enterprise

En cas d'hésitation sur un écran métier dense, trancher dans cet ordre :

1. **Natural** — Suivre les conventions établies des OS et logiciels métier ; ne jamais inventer un geste inédit pour une tâche répétitive.
2. **Certain** — L'utilisateur sait à tout instant dans quel état il est, quel effet a eu son action et quelle est la prochaine étape (hover, focus, loading, erreur, confirmation explicites).
3. **Meaningful** — Réserver l'emphase visuelle à l'action ; supprimer toute décoration qui ne transmet pas d'information.
4. **Growing** — Concevoir des motifs qui tiennent aussi bien sur un formulaire de 4 champs que sur une console multi-tenant de 200 écrans.

---

## 2. Dérivation Algorithmique des Tokens (Seed → Map → Alias)

Au lieu de choisir chaque taille, couleur ou rayon manuellement, dériver le système à partir d'un jeu minimal de **Seed Tokens** (compatibles avec les 3 tiers `--ref-*` → `--sys-*` → `--comp-*` de Design Max) :

### A. Modèle de Surface & Neutres Alpha
Ant Design utilise une **échelle à 3 couches** qu'il faut mapper sur les **5 paliers tonals OKLCH** de Design Max :

| Couche Ant Design | Rôle | Light (ref) | Dark (algorithme) | Correspondance Design Max |
| :--- | :--- | :--- | :--- | :--- |
| `colorBgLayout` | Fond de page / cadre global | `#F5F5F5` | `bgBase + 0%` | `--bg-canvas` / `--surface-low` |
| `colorBgContainer` | Cartes, tableaux, formulaires | `#FFFFFF` | `bgBase + 8%` | `--bg-surface` |
| `colorBgElevated` | Modales, popovers, dropdowns | `#FFFFFF` (+ ombre) | `bgBase + 12%` | `--surface-high` / `--surface-highest` |

- **Neutres Alpha pour le texte** : préférer des noirs/blancs alpha (`0.88` primaire, `0.65` secondaire, `0.45` tertiaire, `0.25` désactivé/placeholder) ou des paliers OKLCH afin que le texte se fonde proprement sur des alertes ou lignes teintées sans effet « gris sale ».
- **Garde-fou WCAG AA Design Max** : comme le signale explicitement `ant-design/DESIGN.md`, le bleu par défaut `#1677FF` avec texte blanc (`4.18:1`) ou sur fond sélectionné `#E6F4FF` passe sous le seuil WCAG AA `4.5:1` pour le petit texte. **Arbitrage obligatoire Design Max :** foncer `colorPrimary` (ex. `#0958D9` = `6.14:1` sur `#FFFFFF`, ou teinte marque équivalente) dès que le texte est `< 18px` bold / `< 24px` normal.
- **Couleurs prédéfinies (12 palettes catégorielles)** : `blue`, `purple`, `cyan`, `green`, `magenta`, `red`, `orange`, `yellow`, `volcano`, `geekblue`, `gold`, `lime` (`pink` déprécié) sont réservées aux **tags, graphiques et catégories**, jamais aux boutons primaires d'action.

### B. Formules Mathématiques de Dérivation (issues de `components/theme/themes/`)
- **Échelle typographique exponentielle (`genFontSizes`)** :
  - Base console dense = **`14px`** (ligne optimale ~75 caractères sur canvas `1440px` avec sidebar + table 8 colonnes + panneau détail).
  - Taille au rang $i \in [-1, 8]$ : $\text{size}(i) = \lfloor (\text{base} \cdot e^{i/5}) / 2 \rfloor \times 2$ (toujours paire).
  - Interlignage dérivé : $\text{lineHeight} = (\text{size} + 8) / \text{size}$ (ex. `14/22`, `16/24`, `20/28`, `24/32`, `30/38`, `38/46`).
  - **2 graisses uniquement en chrome produit** : `400` (corps, menus, onglets, contrôles) et `600` (`fontWeightStrong` : titres, en-têtes de tableau). L'état actif/sélectionné s'exprime par la couleur et le trait (`2px`), jamais par un passage en gras qui provoque du CLS.
- **Échelle spatiale & mode `compact` (`genSizeMapToken` / `genCompactSizeMapToken`)** :
  - Base `sizeUnit = 4px`, `sizeStep = 4` → `4 / 8 / 12 / 16 / 20 / 24 / 32 / 48px`.
  - Mode `compact` : `compactSizeStep = sizeStep - 2` → resserre toute l'échelle proportionnellement (`4 / 8 / 12 / 16 / 32 / 48px`) sans magie CSS.
  - Hauteurs de contrôle dérivées (`genControlHeight`) : `XS = 0.5×`, `SM = 0.75×`, `MD = 1.0×` (`32px` desktop dense, `40–44px` tactile), `LG = 1.25×`.
- **Rayons par classe de composant (`genRadius`)** :
  - Tags, badges, tooltips, popovers : `4px` (`borderRadiusSM`).
  - Contrôles (Button, Input, Select) : `6px` (`borderRadius`).
  - Surfaces (Card, Modal, Drawer, Notification) : `8px` (`borderRadiusLG`).
  - Tableaux & bords internes de contrôles segmentés : `0px`.
  - Pilule (`9999px`) : réservée aux avatars circulaires et pastilles de statut en console enterprise (ne pas mélanger un bouton `20px` dans une carte `8px` ; respecter la concentricité de la Loi 4).

---

## 3. Grille 24 Colonnes & Layouts de Console (`1440px`)

- **Grille de référence** : planche `1440px`, unité `4px` / rythme `8px`, **raster 24 colonnes** à gouttières fixes (`16px` ou `24px`) et colonnes fluides.
- **Deux schémas d'adaptation** :
  1. **Left-Right** *(consoles, back-offices)* : sidebar gauche fixe/repliable + zone de travail droite fluide.
  2. **Top-Bottom** *(portails, vues analytiques centrées)* : marges latérales minimales + contenu central fluide borné.
- **Listes & Filtres** :
  - Filtres simples → 1 colonne (barre de filtres au-dessus du tableau).
  - Filtres nombreux + grand écran → 2 colonnes (panneau de filtres latéral).
  - **Actions par lot** *(sélection multiple)* : barre contextuelle ancrée en **bas de page** (ne fait jamais sauter l'en-tête du tableau).

---

## 4. Seuils de Décision UX (Boutons, Formulaires, Listes, Paramètres)

### A. Boutons & Hiérarchie d'Action
- **Maximum 1 bouton `primary` par groupe de décision** ; reléguer les autres en `default` ou `text`.
- **Ordre** : suivre le flux conversationnel (action souhaitée → risque) ou le flux de navigation (retour à gauche, suite à droite).
- **Suppression à risque** : utiliser un bouton `danger`, et si l'action destructrice n'est pas recommandée, placer le focus primaire/sûr sur **Annuler**.
- **Labels** : toujours un **verbe d'action concret** (*Publier*, *Supprimer le rapport* — jamais *Oui/Non* ambigu). Bouton icône seule → `Tooltip` + `aria-label` obligatoires. Jamais 2 icônes dans un même bouton.

### B. Choix du Contrôle de Saisie
| Besoin | Contrôle recommandé | Règle stricte |
| :--- | :--- | :--- |
| 1 choix parmi **2 à 5** options | `Radio` / `Segmented` | Comparaison directe visible sans clic |
| 1 choix parmi **> 5** options | `Select` (avec recherche) | Tri logique, libellés complets |
| Activation à **effet immédiat** | `Switch` | **Jamais** couplé à un bouton *Enregistrer* |
| Option validée à la **soumission** | `Checkbox` | Couplé à un bouton de soumission |
| Valeur sur plage continue | `Slider` | Associer un `InputNumber` si valeur exacte requise |

### C. Mise en Page Formulaires, Listes Éditables & Paramètres
- **Flux par défaut** : **1 colonne verticale** (vitesse de complétion maximale, zéro ambiguïté de lecture). N'associer sur une même ligne que des champs courts liés (*groupement faible*). Interdire les grilles multi-colonnes arbitraires dans une même zone.
- **Listes éditables (selon le nombre de champs par entrée)** :
  - `≤ 3` champs → lignes dynamiques `+ / −` inline.
  - `2 à 5` champs → tableau éditable.
  - `6 à 8` champs → panneaux repliables (`Collapse`).
  - `> 8` champs → édition dans un **Drawer** latéral.
- **Pages Paramètres** :
  - Choisir **un seul modèle d'effet** par page (*Effet immédiat* **OU** *Effet à la soumission* si interdépendances — jamais les deux mélangés).
  - `< 7` paramètres → liste plate.
  - `7 à 15` paramètres → sections titrées.
  - `> 15` paramètres → onglets (`Tabs`).

---

## 5. Matrice d'Escalade du Feedback & États Complets

| Situation | Canal recommandé | Garde-fou |
| :--- | :--- | :--- |
| Confirmation légère (sauvegarde, copie) | **Message global (toast)** | Non bloquant, bref |
| Erreur critique sur l'écran en cours | **Alert inline** | Persistant, icône + fond teinté + texte normal contrasté |
| Erreur de saisie champ | **Validation inline** | Sous le champ concerné, effacée dès correction |
| Tâche de fond / décision asynchrone | **Notification** | Persistante ou centre de notifications avec action |
| Sécurité / action irréversible | **Modal de confirmation** | Nom explicite de l'objet + boutons verbes précis |
| Fin de processus lourd (multi-étapes) | **Page Résultat** | Titre `Objet + Action + Résultat`, **max 2 actions**, redirection auto 3–5s annoncée |

### Les 3 Types d'États Vides (*Empty States*)
1. **Nouvel utilisateur (onboarding)** : explication claire + guide succinct + **1 CTA primaire**.
2. **Complétion / file vidée volontairement** : message calme de réussite, **sans CTA intrusif**.
3. **Aucune donnée / filtre sans résultat** : cause explicite + action de réinitialisation ou création.

### Les 5 États d'Écran Obligatoires
Toujours couvrir au-delà du *happy path* : **Idéal**, **Partiel** (modules vides isolés), **Chargement** (Skeleton fidèle à la géométrie), **Erreur / Exception** (`403` permission, `404` introuvable, `500` serveur, échec réseau avec bouton *Réessayer*), et **Vide**.

---

## 6. Formatage, Lisibilité Tableaux, Masquage PII & Microcopy

### A. Tableaux & Données
- **Zéro zebra striping par défaut** : privilégier des filets fins (`1px`) et un survol subtil de ligne.
- **Nombres & montants** : alignés à **droite**, `font-variant-numeric: tabular-nums`, séparateurs de milliers, unités en minuscules (`123 220 kg`), abréviations `M` / `B` pour grands volumes.
- **Cellules vides** : afficher `--` ou `-` (jamais une cellule blanche ambiguë).
- **Métadonnées compactes** : temps, statut et barre d'actions sur **1 seule ligne** (`white-space: nowrap`).

### B. Horodatage Gradué (Relatif → Absolu)
| Ancienneté | Format affiché |
| :--- | :--- |
| `< 1 min` | À l'instant (`just now`) |
| `< 1 h` | Il y a N min |
| `< 24 h` | Il y a N h |
| `> 24 h` | `MM-DD HH:MM` (horodatage complet au survol/tooltip) |
| `> 1 an` | `YYYY-MM-DD HH:MM` |

### C. Masquage de Données Sensibles (*Data Redaction*)
- **Complet** *(montants confidentiels, clés API)* : `***` + bouton explicite *Afficher*.
- **Partiel** *(identification sans fuite visuelle)* :
  - Téléphone : 3 premiers + 4 derniers chiffres (`061****1402`).
  - Email : 3 premiers caractères + domaine (`alp***@domaine.com`).
  - Carte bancaire : 4 derniers chiffres (`**** **** **** 1208`) ou 6 premiers + 4 derniers.
  - Nom : première + dernière lettre (`A**e`).

### D. Hygiène Microcopy Enterprise
- **Casse de phrase** (*Sentence case*) pour titres, labels, menus et boutons — éviter le `TOUT EN MAJUSCULES`.
- **Chiffres arabes** plutôt que nombres en toutes lettres (`3 erreurs`, pas `trois erreurs`).
- **Omettre le point final** sur les éléments isolés : labels, titres, aides courtes sous champ, tooltips, cellules de tableau. (Conserver la ponctuation sur plusieurs phrases ou avant un lien.)
- **Cohérence pronominale** : ne jamais mélanger 1re et 2e personne (*« Modifier mes paramètres dans votre compte »*).
- **Ton objectif et non accusateur** : préférer *« Impossible d'enregistrer les modifications. Vérifiez votre connexion et réessayez. »* à *« Échec ! Vous avez saisi… »*. Réserver le `!` aux félicitations ou accueils.

---

## 7. Intégration Stack `antd` v6 + Design Max

Pour tout projet utilisant directement **Ant Design v6 (`antd@6`)** :
1. Interroger `python scripts/search_catalog.py "<sujet>" --stack antd -n 5` (54 règles vérifiées v6.7.x).
2. Envelopper la racine dans `<StyleProvider layer><ConfigProvider theme={...}><App>{children}</App></ConfigProvider></StyleProvider>` avec l'ordre CSS `@layer theme, base, antd, components, utilities;` (indispensable avec Tailwind CSS v4 et `zeroRuntime: true`).
3. Consommer les feedbacks via `const { message, modal, notification } = App.useApp()` (jamais les méthodes statiques) et synchroniser `token.motion: !prefersReducedMotion`.
4. Utiliser les API v6 natives : `variant`, `Space.Compact`, `items`, `styles`/`classNames` sémantiques, `size="medium"`, `orientation`, `destroyOnHidden`.
