# Présentations, PowerPoint (.pptx) & Pitch Decks

Guide spécialisé pour produire des présentations de niveau cabinet de conseil top-tier (McKinsey / BCG / Sequoia / Apple Keynote) — lisibles en 3 secondes, sans murs de texte ni débordements.

---

## 1. Architecture Narrative Avant le Design

Avant de dessiner la première slide, structure le deck selon un fil narratif clair :
- **Deck exécutif / Stratégie** : **Pyramide de Minto / SCQA** (Situation → Complication → Question → Réponse / Recommandation d'abord, puis preuves).
- **Pitch Deck (Startup / Produit)** : Accroche → Problème → Solution → Produit / Démo → Marché & Traction → Modèle économique → Avantage / Équipe → Ask.

### Règle de l'Action Title (CRITIQUE)
- **Mauvais titre (étiquette)** : *"Analyse du marché"* ou *"Résultats Q3"*
- **Bon titre (Action Title)** : *"Le marché européen croît de 34% par an, porté par les PME"*
- Si quelqu'un ne lit que les titres de tes slides en 60 secondes, il doit comprendre **100% de l'histoire**.

---

## 2. Géométrie, Marges & Typographie (Format 16:9)

- **Canvas strict** : `13.333" × 7.5"` (16:9 Widescreen — `LAYOUT_WIDE` en `pptxgenjs` (et non `LAYOUT_16x9`, qui mesure `10" × 5.625"`) ou `Inches(13.333)` × `Inches(7.5)` en `python-pptx`).
- **Marges de sécurité** :
  - Gauche / Droite : `0.65"` à `0.75"` (zone utile : `11.8"` à `12.0"` de large).
  - Haut : `0.45"` (kicker/catégorie) → Titre jusqu'à `1.35"`.
  - Bas : `0.45"` réservé au pied de page discret (source + numéro de slide).
  - **Zone de contenu utile** : `y = 1.55"` à `y = 6.75"` (`height ≈ 5.2"`).
- **Espace blanc obligatoire** : Minimum **35% de la surface** reste libre. Ne remplis jamais chaque centimètre carré.

### Échelle typographique PowerPoint (lisible au fond d'une salle)
| Élément | Taille | Graisse | Notes |
| :--- | :--- | :--- | :--- |
| **Titre Cover** | `40–52pt` | Bold / Semibold | Max 2 lignes |
| **Big Stat / Hero Number** | `48–72pt` | Bold | Accompagné d'un label clair `13–14pt` |
| **Action Title de slide** | `24–28pt` | Bold / Semibold | Max 2 lignes, jamais coupé |
| **Kicker / Section Tag** | `10–11pt` | Semibold uppercase | Couleur d'accent, tracking léger |
| **Sous-titre / Lead** | `15–17pt` | Regular / Medium | `text-secondary` |
| **Corps / Cartes** | `13–15pt` | Regular | **Jamais < 12pt** pour du contenu principal |
| **Tableau (cellules)** | `11–13pt` | Regular / Bold total | Padding généreux dans chaque cellule |
| **Source / Footer** | `9–10pt` | Regular | `text-muted` |

### Polices sûres cross-platform (Windows / macOS / LibreOffice)
Si la présentation doit s'ouvrir partout sans saut de police :
- **Moderne / Exécutif** : `Segoe UI` (ou `Calibri` / `Aptos` bien hiérarchisé) ou `Helvetica Neue` / `Arial` avec contrastes de graisse et tracking propres.
- **Éditorial / Prestige** : `Georgia` (Display/Titres) + `Segoe UI` ou `Calibri` (Corps).
- **Technique / Data** : `Aptos` / `Segoe UI` + `Consolas` pour chiffres/codes.
*(Si le deck est rendu en PDF/images ou si les polices personnalisées sont installées localement, les paires de `creative-direction.md` peuvent être utilisées.)*

---

## 3. Catalogue de 10 Layouts Variés (Zéro Répétition)

**Règle d'or :** Ne jamais dépasser **2 slides consécutives** avec le même layout, et **maximum 40 à 60 mots** par slide de contenu (zéro paragraphe dense).

1. **Cover Éditoriale** : Fond sombre ou crème signature, bloc asymétrique, titre monumental, sous-titre, date/auteur sobre, 1 accent géométrique ou visuel fort (zéro clipart).
2. **Section Divider** : Fond contrasté (inversion clair/sombre), numéro géant (`01`), titre de partie, 1 ligne de résumé. Crée une respiration entre chapitres.
3. **Big Stat Hero (1–3 KPIs)** : 1 chiffre monumental à gauche (`64pt`) + contexte à droite, ou 3 blocs KPI alignés avec séparateurs verticaux `1px` et sous-textes concis.
4. **Split 60 / 40 (Visuel + Message)** : Visuel / schéma / capture à gauche (ou droite), 3 points structurés max avec sous-titres gras de l'autre côté.
5. **Bento / 3 Colonnes Structurées** : 3 cartes propres (fond `bg-surface`, bordure subtile ou barre supérieure accent `3px`), icône ou numéro `01/02/03`, titre court + 2 lignes max par carte.
6. **Comparatif Avant / Après (ou Option A vs B)** : 2 colonnes équilibrées, colonne recommandée subtilement mise en valeur par l'accent (jamais du rouge criard vs vert fluo).
7. **Timeline / Feuille de route horizontale** : Ligne de progression horizontale avec 3 à 5 jalons alternés ou alignés (Trimestre + livrable clé).
8. **Tableau Exécutif Épuré** : En-tête sobre, lignes séparées par des filets fins horizontaux uniquement (zéro quadrillage Excel), nombres alignés à droite, ligne ou colonne clé subtilement surlignée.
9. **Graphique Annoté + Callout** : Graphique natif propre (65% gauche) + **1 encadré "Key Takeaway"** (35% droite) qui explique la conclusion business en 2 phrases.
10. **Closing / Next Steps** : 3 actions concrètes avec responsable & échéance, ou slide finale épurée (message de clôture + coordonnées).

---

## 4. Règles Techniques de Génération (`pptxgenjs` / `python-pptx`)

- **Préfère les éléments natifs éditables** : formes vectorielles propres, vrais graphiques natifs (`addChart` / `add_chart`) ou SVG/PNG haute résolution (`300 DPI`) pour les schémas complexes.
- **Anti-débordement strict** :
  - Calcule toujours la hauteur estimée du texte : `lignes ≈ ceil(nb_caracteres / caracteres_par_ligne)` × `taille_pt × 1.35 / 72` pouces + marge de sécurité `+20%`.
  - Active toujours le retour à la ligne (`word_wrap = True`) et évite le rétrécissement automatique anarchique qui casse l'uniformité typographique.
  - Ne place **jamais** deux zones de texte avec des boîtes qui se chevauchent.
- **Cohérence du thème** : Centralise toutes les couleurs, polices et marges dans un dictionnaire `THEME` au début du script générateur — zéro valeur hexadécimale codée en dur dans les slides.

---

## 5. Protocole de Validation Visuelle Obligatoire (PPTX)

Un PowerPoint généré par code **ne doit JAMAIS être livré à l'aveugle**. Exécute systématiquement :

1. **Conversion en PDF puis PNG** (via LibreOffice + `pdftoppm` ou `pymupdf`/`fitz`) :
   ```powershell
   soffice --headless --convert-to pdf presentation.pptx --outdir ./preview
   ```
   Puis convertis chaque page du PDF en image PNG (`slide-01.png`, `slide-02.png`...).
2. **Inspection visuelle de CHAQUE slide** via `read_file` sur les PNG générés.
3. **Chasse aux défauts** :
   - Texte coupé, débordant hors d'une carte ou chevauchant un autre élément ? → Corriger immédiatement.
   - Slide trop dense ou déséquilibrée visuellement ? → Scinder ou alléger.
   - Contraste faible ou police illisible ? → Corriger les tokens du `THEME` et régénérer.
   - Deux slides de suite trop similaires ? → Varier le layout.
4. Re-générer et re-vérifier les slides modifiées jusqu'à perfection.
