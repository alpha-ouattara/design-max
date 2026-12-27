---
name: design-max
description: >-
  Direction artistique, UI/UX, présentations et motion design avec contrôle du rendu réel
  (Playwright desktop + mobile), schéma strict design-lock.json, comparaison de directions
  avant construction et revue par Juge visuel séparé.
  Utiliser dès que l'utilisateur demande de créer, designer, styliser, maquetter, modifier
  ou refondre tout livrable visuel : site web, landing page, application, dashboard,
  PowerPoint (.pptx), rapport PDF, email HTML, animation/transition ou audit UX.
metadata:
  version: "2.5.0"
  scope: "web, apps, dashboards, enterprise, presentations, documents, marketing, render-audit, blind-judge"
---

# Design Max v2.5 — Peu de Règles Bloquantes, Toutes Vérifiables

Ce skill remplace les slogans subjectifs (*« calme »*, *« premium »*, auto-note `/100`) par **5 règles bloquantes vérifiables**, une **comparaison visuelle avant de coder**, un **audit du rendu réel** (ordinateur + mobile, y compris SVG) et une **séparation stricte entre l'Auteur et le Juge**.

---

## 1. Les 5 Règles Bloquantes (et comment les vérifier)

| # | Règle bloquante | Seuil mesurable | Vérification |
| :-: | :--- | :--- | :--- |
| **1** | **Lisibilité & contraste réels** | HTML ≥ `12px` (`<11px` bloquant), **SVG rendu ≥ `10px`** même sur mobile `390px`, contraste mesuré ≥ `4.5:1` (texte) / `3.0:1` (titres & UI). | `audit_render.py` + `audit_tokens.py` |
| **2** | **Zéro débordement & cibles tactiles** | `0px` de scroll horizontal (`1440px` & `390px`), `0` collision texte/SVG/PPTX, cibles interactives mobile ≥ `44×44px` (desktop ≥ `24×24px`). | `audit_render.py` / `audit_pptx.py` |
| **3** | **Contrat `design-lock.json` strict** | Conforme à [`schemas/design-lock.schema.json`](./schemas/design-lock.schema.json), `0` `#hex` non autorisé hors tokens, `0` dérive baseline en itération. | `audit_tokens.py` + `check_regression.py` |
| **4** | **Accessibilité système & motion propre** | `0` `transition: all`, `prefers-reduced-motion` requis si animation, `prefers-reduced-transparency` requis si `backdrop-filter`, `0` propriété layout animée. | `check_regression.py` + `capture_motion.py` |
| **5** | **Zéro validation à vide & Juge séparé** | `0` *Lorem ipsum* ; **`0` contrôle réussi = `UNVERIFIED`** (jamais `APPROVED`) ; verdict rendu par un **agent Juge** qui ne voit que les captures (top 3 défauts). | Tous scripts + [`visual-judge.md`](./references/visual-judge.md) |

---

## 2. Workflow en 4 Étapes

### Étape 1 — Comparer avant de construire *(nouveau projet ou refonte)*
- **Ne code pas tout de suite.** Génère **2 ou 3 directions réellement distinctes** (différentes sur au moins 2 axes : polarité clair/sombre, typographie, densité/structure) et produis un aperçu visible :
  ```powershell
  python scripts/preview_directions.py --spec directions.json --out directions-preview.html
  ```
- Montre l'aperçu (HTML ou capture) à l'utilisateur et **attends son choix** avant d'écrire `design-lock.json` et le code final.
- *Exceptions :* projet existant avec `design-lock.json` (lire le lock en premier — **Read-Before-Edit** — et patcher chirurgicalement), ou demande explicite de l'utilisateur de construire directement dans une direction imposée.

### Étape 2 — Verrouiller (`design-lock.json`)
- Écris `design-lock.json` selon le schéma strict [`schemas/design-lock.schema.json`](./schemas/design-lock.schema.json) (exemple prêt à copier : [`schemas/design-lock.example.json`](./schemas/design-lock.example.json)).
- Vérifie-le immédiatement :
  ```powershell
  python scripts/audit_tokens.py design-lock.json
  ```

### Étape 3 — Produire en s'appuyant sur des exemples visuels
- Ouvre la planche **Bon vs Mauvais** correspondante dans [`references/visual-references.md`](./references/visual-references.md) (Landing, Dashboard Mobile, Slide 16:9, Document PDF).
- Charge **au plus 1 guide métier** dans la table ci-dessous.
- *(Optionnel)* Interroge les catalogues BM25 pour sourcer un secteur, un graphique ou une stack :
  `python scripts/search_catalog.py "<secteur>" --design-system` (ou `--domain chart|ux` / `--stack <framework>`).

### Étape 4 — Auditer le rendu réel & Faire juger séparément
1. **Contrôles statiques (tokens + code ou PPTX) :**
   ```powershell
   python scripts/audit_tokens.py design-lock.json
   python scripts/check_regression.py <dossier> --lock design-lock.json --save-baseline .design-baseline.json
   # En itération : --verify .design-baseline.json
   # Si PowerPoint : python scripts/audit_pptx.py deck.pptx --lock design-lock.json
   ```
2. **Contrôle du rendu réel Desktop + Mobile (obligatoire Web / App) :**
   ```powershell
   python scripts/audit_render.py index.html --out-dir ./audit-shots --json ./audit-shots/report.json
   ```
   - Mesure la taille réelle des textes HTML **et SVG**, les collisions SVG, les zones tactiles (`44px` mobile), les débordements horizontaux et le contraste effectif.
   - Si Playwright est absent ou si `0` contrôle a tourné, le script renvoie **`UNVERIFIED` (code 2)** : dis-le honnêtement à l'utilisateur, ne prétends jamais que c'est validé.
3. **Motion (si animation/transition) :** `python scripts/capture_motion.py page.html ...` (voir [`motion-transitions.md`](./references/motion-transitions.md) §6).
4. **Revue par un Juge séparé (obligatoire avant livraison) :**
   - Lance un second agent en contexte vierge en suivant [`references/visual-judge.md`](./references/visual-judge.md).
   - Donne-lui **UNIQUEMENT** les captures (`desktop-1440x900.png`, `mobile-390x844.png`, ou PNG des slides) et le brief utilisateur — **jamais le code ni ton raisonnement**.
   - Il rend `PASS` ou `REVISE` et cite les **3 défauts principaux**. Corrige tout blocage puis refais vérifier (max 2 tours).

---

## 3. Guides de Référence (Ne charger que le strict nécessaire)

### Essentiels
| Besoin | Fichier |
| :--- | :--- |
| **Écrans de référence annotés (Bon vs Mauvais)** | [references/visual-references.md](./references/visual-references.md) |
| **Protocole & Prompt du Juge Visuel séparé** | [references/visual-judge.md](./references/visual-judge.md) |
| **Schéma strict `design-lock.json` + Exemple** | [schemas/design-lock.schema.json](./schemas/design-lock.schema.json) · [schemas/design-lock.example.json](./schemas/design-lock.example.json) |
| **Protocole Zéro-Régression & Baseline** | [references/anti-regression-protocol.md](./references/anti-regression-protocol.md) |

### Par support *(1 seul fichier à ouvrir selon la tâche)*
| Support | Fichier |
| :--- | :--- |
| **Landing pages & sites vitrines** | [references/web-and-landing.md](./references/web-and-landing.md) |
| **Apps, SaaS, dashboards & consoles Enterprise** | [references/apps-and-dashboards.md](./references/apps-and-dashboards.md) · [references/enterprise-ui-patterns.md](./references/enterprise-ui-patterns.md) |
| **PowerPoint (.pptx) & pitch decks** | [references/presentations-and-decks.md](./references/presentations-and-decks.md) |
| **Documents PDF, rapports & emails** | [references/docs-and-marketing.md](./references/docs-and-marketing.md) |
| **Animations & Motion Kit (`1 + 3`)** | [references/motion-transitions.md](./references/motion-transitions.md) · [references/motion-choreography.md](./references/motion-choreography.md) · [references/motion-recipes.md](./references/motion-recipes.md) |
| **Directions, Tokens CSS, UX, Figma, Catalogues** | [references/creative-direction.md](./references/creative-direction.md) · [references/design-tokens-starter.md](./references/design-tokens-starter.md) · [references/ux-laws.md](./references/ux-laws.md) · [references/figma.md](./references/figma.md) · [references/design-catalogs.md](./references/design-catalogs.md) |
