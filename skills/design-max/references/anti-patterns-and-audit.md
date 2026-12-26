# Anti-Patterns ("Anti-AI-Slop") & Protocole d'Audit Design Max

Ce document sert de **garde-fou qualité** avant toute livraison. Un livrable Design Max doit non seulement être propre techniquement, mais paraître conçu par un directeur artistique humain exigeant.

---

## 1. Catalogue des 12 Péchés Capitaux "AI-Slop" (À Éradiquer)

| # | Symptôme "AI-Slop" | Pourquoi ça trahit un rendu amateur | Correction Design Max |
| :--- | :--- | :--- | :--- |
| 1 | **Le duo Violet/Bleu sur Slate** (`#6366f1` / `#8b5cf6` sur `#0f172a`) | Esthétique par défaut de 90% des templates IA | Choisis une palette ancrée dans le domaine réel (voir `creative-direction.md`) |
| 2 | **La soupe de cartes 3 colonnes** | Répéter `Titre centré + 3 cartes + icône dans rond pastel` partout tue la mémorisation | Alterne Bento asymétrique, Split 60/40, éditorial, listes structurées, visuels plein cadre |
| 3 | **Texte centré partout** | Rend les blocs longs pénibles à scanner et efface la grille | Alignement à gauche par défaut pour les paragraphes/cartes ; centrage réservé aux Hero monumentaux ou CTA courts |
| 4 | **Surcharge d'effets (Glow + Blur + Gradient + Shadow)** | Brouille la hiérarchie et alourdit l'interface | Choisis **une** stratégie de profondeur (hairline borders OU ombres douces multicouches) |
| 5 | **Typographie plate sans échelle** | Titres à peine plus grands que le corps → pas de point focal | Ratio Display/Body ≥ 2.5×, tracking négatif sur titres, graisses bien contrastées |
| 6 | **Couleurs sans contraste** | Texte gris clair sur fond gris/blanc illisible | Vérifier WCAG AA (`≥ 4.5:1` texte normal, `≥ 3:1` Display/UI) avec `audit_tokens.py` |
| 7 | **Badges & Emojis parasites** | "🚀 Boostez", "✨ Powered by AI" sur chaque carte | Remplace par des métadonnées sobres (`01`, label uppercase discret) ou une vraie preuve chiffrée |
| 8 | **Copie générique / Lorem ipsum** | Détruit immédiatement la crédibilité d'une démo | Rédige un contenu crédible, spécifique au métier, concis et réaliste |
| 9 | **Murs de texte en PowerPoint** | > 80 mots par slide, bullet points sans fin | 1 idée/slide, Action Title, ≤ 50 mots, 35%+ d'espace blanc, visuel ou donnée structurante |
| 10 | **Éléments qui débordent / se chevauchent** | Texte tronqué, cartes inégales, débordement mobile | Vérification visuelle obligatoire (desktop + mobile ou PNG de chaque slide) |
| 11 | **Dashboard sans contexte** | Gros chiffre nu sans delta, période, état vide ou état d'erreur | Ajouter `tabular-nums`, delta/période, skeletons, empty & error states |
| 12 | **Images cassées ou SVG primitifs** | Rectangles gris ou bonshommes vectoriels naïfs | Utiliser de vrais assets générés, photographies cadrées ou composants UI/graphiques vectoriels nets |
| 13 | **"Glass-on-Glass" & Vieux Glassmorphism** | Empiler des cartes floutées détruit le contraste et trahit un style 2020 | *Liquid Glass* réservé à 1 seule couche de navigation flottante + fallback `prefers-reduced-transparency` |
| 14 | **Coins imbriqués non concentriques** | Même `border-radius` sur le parent et l'enfant crée un pincement optique | Appliquer $R_{\text{interne}} = \max(0, R_{\text{externe}} - \text{padding})$ + `corner-shape: squircle` |
| 15 | **`transition: all` & Rebond d'opacité** | Anime accidentellement le layout et fait clignoter couleurs/alpha | Séparer **Spatial Springs** (`transform`/taille) et **Effects Springs** (`damping=1.0` sur couleur/opacité) |
| 16 | **Régression d'itération (Style Drift)** | Inventer des `#hex` en dur ou casser la V1 lors d'un ajout au tour 2 | Lire `design-lock.json` en premier + valider avec `check_regression.py --verify` |

---

## 2. Grille d'Auto-Notation Design Max (`/100`)

Évalue objectivement ton livrable avant de répondre à l'utilisateur. **Seuil minimum : `90 / 100`.**

### 1. Hiérarchie & Point Focal (`/20`)
- [ ] L'élément principal de chaque écran/slide saute aux yeux en < 1,5s (`+8`)
- [ ] Hiérarchie claire en 3 niveaux (Primaire → Secondaire → Tertiaire) (`+6`)
- [ ] Un seul CTA primaire ou conclusion dominante par vue (`+6`)

### 2. Typographie & Lisibilité (`/20`)
- [ ] Paire typographique intentionnelle, max 2 familles (+ mono si besoin) (`+5`)
- [ ] Échelle harmonieuse, tracking ajusté sur grands titres et kickers (`+5`)
- [ ] Interlignage confortable, largeur de ligne ≤ 72ch, `tabular-nums` sur données (`+5`)
- [ ] Zéro texte coupé, zéro débordement, zéro taille illisible (`+5`)

### 3. Couleur, Contraste & Retenue (`/15`)
- [ ] Règle 60/30/10 respectée, 1 seul accent héroïque dominant (`+5`)
- [ ] Contrastes WCAG AA validés (`≥ 4.5:1` texte, `≥ 3:1` titres/UI) (`+5`)
- [ ] Température chromatique cohérente (gris harmonisés avec le fond) (`+5`)

### 4. Composition, Grille & Rythme (`/20`)
- [ ] Alignement optique strict sur la grille, espacements cohérents (`4/8px` ou marges PPTX/PDF) (`+7`)
- [ ] ≥ 30–35% de respiration / espace négatif actif (`+6`)
- [ ] Rythme varié (pas de sections ou slides identiques consécutives) (`+7`)

### 5. Craft, Détails & États (`/15`)
- [ ] Tokens centralisés (zéro valeurs magiques dispersées) (`+5`)
- [ ] États interactifs/réels traités (`hover`, `focus-visible`, `empty`, `loading`, responsive mobile) (`+5`)
- [ ] Finition soignée : icônes cohérentes, bordures/ombres maîtrisées, médias nets (`+5`)

### 6. Adéquation au Domaine & Zéro AI-Slop (`/10`)
- [ ] La DA reflète authentiquement le secteur et la marque (pas interchangeable) (`+5`)
- [ ] Aucun des 12 péchés capitaux AI-Slop présent (`+5`)

---

## 3. Protocole de Vérification Visuelle Réelle

Ne te contente jamais de "lire le code" pour juger un design :

1. **Les 3 Gardiens automatiques (obligatoires)** :
   ```powershell
   python .agents/skills/design-max/scripts/audit_tokens.py design-lock.json
   python .agents/skills/design-max/scripts/check_regression.py ./src --lock design-lock.json
   python .agents/skills/design-max/scripts/audit_pptx.py presentation.pptx
   ```
2. **Web / App** :
   - Lance un aperçu local ou un script Playwright rapide pour capturer `desktop-1440.png` et `mobile-390.png` (full-page + above-the-fold).
   - Ouvre les captures avec `read_file` et inspecte : hero above-the-fold, contrastes, alignements, espaces blancs, débordement horizontal mobile.
3. **PowerPoint (.pptx) & PDF** :
   - Convertis chaque slide/page en image PNG.
   - Ouvre chaque PNG avec `read_file` et vérifie marges, lisibilité, alignements, graphiques et équilibre visuel.
4. **Boucle de polissage** : Si un seul défaut visuel est détecté, corrige-le et re-vérifie avant de livrer.
