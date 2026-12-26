# Catalogues d'Intelligence UI/UX & Recherche BM25 (`search_catalog.py`)

Design Max v2.4 intègre une base de connaissances locale **100 % hors ligne et sans dépendance Python** (adaptée des projets MIT *UI UX Pro Max* et *Ant Design v6*), interrogeable via [`scripts/search_catalog.py`](../scripts/search_catalog.py).

> **Règle d'arbitrage Design Max :** Les catalogues fournissent des **recommandations métier et techniques d'entrée** (secteurs, paires typographiques, graphiques, stacks, guidelines UX). Les **10 Lois Universelles de Design Max** (5 surfaces tonales OKLCH monotones, contrastes WCAG AA, interdiction du violet AI-Slop / `transition: all` / *Glass-on-Glass*, concentricité et `design-lock.json`) ont **toujours priorité**.

---

## 1. Contenu des Catalogues (`data/`)

| Catalogue | Fichier | Volume | Usage idéal |
| :--- | :--- | :--- | :--- |
| **Produits & Secteurs** | `data/products.csv` | 194 catégories | Identifier les conventions métier (Fintech, Santé, SaaS, Industriel, Luxe…) |
| **Règles de Raisonnement** | `data/ui-reasoning.csv` | 194 profils | Priorités de style, ambiance couleur/typo et **anti-patterns sectoriels** |
| **Palettes Sectorielles** | `data/colors.csv` | 194 palettes | Bases chromatiques à convertir en 5 paliers tonals OKLCH + `design-lock.json` |
| **Styles UI** | `data/styles.csv` | 90 styles (52 actifs) | Taxonomie complète (dont `Ant Design Enterprise`) + compatibilité RTL (`full`, `partial`, `caveats`) |
| **Paires Typographiques** | `data/typography.csv` | 74 paires | Duos Display/Body curatés avec imports Google Fonts & Tailwind |
| **Data Visualization** | `data/charts.csv` | 25 types de graphiques | Choix du graphe, seuils de volume, risques a11y, fallbacks clavier/tableau |
| **Guidelines UX** | `data/ux-guidelines.csv` | 156 règles | Erreurs formulaires, seuils enterprise, masquage PII, feedback gradué, microcopy, focus |
| **Landing Patterns** | `data/landing.csv` | 34 structures | Architecture de sections, placement CTA et logique de conversion |
| **Icônes Phosphor** | `data/icons.csv` | 105 mappings | Icônes recommandées + sémantique `aria-hidden` vs labels accessibles |
| **Motion Presets** | `data/motion.csv` | 20 presets | Exemples d'animation classés par intensité *(à adapter aux Spatial/Effects Springs)* |
| **Performance React / App** | `data/react-performance.csv` · `data/app-interface.csv` | 2 guides | Optimisation React/Next.js et règles mobile/natif (safe areas, touch targets) |
| **Stacks Techniques** | `data/stacks/*.csv` | **24 stacks** | Bonnes pratiques versionnées par framework (Web dont `antd` v6, Mobile, Desktop) |

### 24 Stacks supportées (`--stack`)
- **Web :** `react`, `nextjs`, `html-tailwind`, `shadcn`, `antd`, `vue`, `nuxtjs`, `nuxt-ui`, `svelte`, `astro`, `angular`, `laravel`, `threejs`
- **Mobile :** `swiftui`, `react-native`, `flutter`, `jetpack-compose`
- **Desktop :** `javafx`, `wpf`, `winui`, `avalonia`, `uno`, `uwp`, `pyside6-qss`

---

## 2. Quand et Comment Interroger `search_catalog.py`

### A. Nouveau projet / Refonte (Étape 1 du Parcours Studio Express)
Générez une recommandation sectorielle complète avant d'écrire votre **Fiche DA Express** et `design-lock.json` :

```powershell
# Recommandation complète (ASCII) avec réglages de densité / motion / variance (1-10)
python scripts/search_catalog.py "fintech treasury dashboard" --design-system --density 8 --motion 5 --variance 5 -p "Vespera"

# Format Markdown ou export tokens CSS / W3C DTCG
python scripts/search_catalog.py "beauty spa wellness" --design-system -f markdown -p "Serenity"
python scripts/search_catalog.py "fintech dashboard" --design-system --tokens css
python scripts/search_catalog.py "fintech dashboard" --design-system --tokens dtcg
```

**Curseurs de calibration (`--design-system`) :**
- `--density` : `1–3` aéré (marketing/éditorial), `4–6` standard, `7–10` dense (dashboard/app-shell, exclut les styles floutés lourds).
- `--variance` : `1–3` centré/minimal, `4–7` équilibré, `8–10` asymétrique/éditorial.
- `--motion` : `1–3` micro-interactions discrètes, `4–7` standard, `8–10` chorégraphie avancée.

### B. Requêtes ciblées par domaine (`--domain`)
Utilisez **une intention dominante** (2–5 mots-clés précis) par requête :

```powershell
# Choisir le bon graphique + fallback accessible
python scripts/search_catalog.py "trend comparison KPI analytics" --domain chart -n 4

# Vérifier une règle UX précise (erreurs, chips, focus, tableaux)
python scripts/search_catalog.py "error summary validation" --domain ux -n 4
python scripts/search_catalog.py "badge chip label wraps" --domain ux -n 3

# Paires typographiques et icônes sémantiques
python scripts/search_catalog.py "editorial luxury serif" --domain typography -n 4
python scripts/search_catalog.py "decorative icon aria hidden" --domain icons -n 4

# Interfaces RTL (Arabe, Hébreu, Persan, Ourdou)
python scripts/search_catalog.py "dashboard" --domain style --rtl=full
```

### C. Bonnes pratiques par stack (`--stack`)
```powershell
python scripts/search_catalog.py "form validation" --stack react -n 4
python scripts/search_catalog.py "tailwind layer zeroRuntime theme" --stack antd -n 4
python scripts/search_catalog.py "responsive layout card table" --stack html-tailwind -n 4
python scripts/search_catalog.py "accessibility navigation" --stack swiftui -n 4
```

---

## 3. Pont vers le Protocole Zéro-Régression

Après chaque consultation du catalogue :
1. **Filtrer** la palette proposée contre la **Liste Rouge Anti-AI-Slop** et la convertir en **5 surfaces tonales OKLCH monotones** dans `tokens.css` et `design-lock.json`.
2. **Valider** les contrastes et la hiérarchie avec `python scripts/audit_tokens.py design-lock.json`.
3. **Appliquer** la règle Motion `1 + 3` (*Spatial* vs *Effects Springs*, zéro `transition: all`) et auditer avec `python scripts/check_regression.py`.
