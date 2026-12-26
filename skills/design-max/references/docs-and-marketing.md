# Documents Exécutifs (PDF / Rapports) & Visuels Marketing

Guide spécialisé pour les rapports PDF, one-pagers, propositions commerciales, études de cas, emails HTML, images Open Graph (OG) et visuels réseaux sociaux.

---

## 1. Documents Exécutifs, Rapports PDF & One-Pagers

### Pipeline de production recommandé
- **Option privilégiée : HTML + CSS Paged Media → PDF** (via Playwright `page.pdf()` ou WeasyPrint) : contrôle typographique total, flexbox/grid, variables CSS partagées avec le web, rendu vectoriel net.
- **Alternative rapide** : Typst ou ReportLab (si pas de navigateur headless).

### Règles éditoriales de mise en page (A4 `210×297mm` ou Letter)
- **Marges généreuses** : `18–24mm` sur les côtés, `20–25mm` en haut et en bas.
- **Couverture magazine / conseil** :
  - Jamais un titre Word centré sur page blanche.
  - Utilise un bloc de couleur signature (ex: bande latérale ou tiers supérieur/inférieur en `bg-dark`), kicker de catégorie, titre fort (`30–38pt`), sous-titre, métadonnées en pied (client, date, version).
- **Pages intérieures** :
  - **En-tête courant discret** (`8–9pt`, `text-muted`, filet `0.5pt` dessous) : titre du document à gauche, section à droite.
  - **Pied de page** : confidentialité/marque à gauche, pagination `04 / 12` à droite.
  - **Largeur de texte** : 60–75 caractères par ligne (colonne principale + marge de notes/callouts, ou mise en page 2 colonnes pour un one-pager dense).
  - **Corps de texte** : `9.5–10.5pt`, interlignage `1.5–1.6`.
- **Contrôle strict des sauts de page CSS** :
  ```css
  @page {
    size: A4;
    margin: 22mm 20mm;
  }
  h1, h2, h3 { break-after: avoid; page-break-after: avoid; }
  .card, .callout, .kpi-grid, figure, tr { break-inside: avoid; page-break-inside: avoid; }
  ```
  Vérifie toujours les pages converties en PNG pour éviter les titres orphelins en bas de page ou les pages quasi vides en fin de document.

### Composants signature pour documents
- **Executive Summary Box** : encadré à fond teinté subtil (`bg-surface`) + barre verticale gauche `3–4px` de couleur d'accent en début de rapport.
- **Pull Quotes / Chiffres clés** : extraire 1 chiffre ou 1 citation forte en marge ou en bandeau horizontal pour briser les blocs de lecture.

---

## 2. Visuels Marketing, Bannières & Open Graph (OG Images)

### Formats standards
- **Open Graph / Link Preview** : `1200 × 630px` (ratio `1.91:1`)
- **Post Social Carré / Carrousel LinkedIn** : `1080 × 1080px` ou `1080 × 1350px` (4:5 — plus d'impact sur mobile)
- **Bannière LinkedIn / Twitter Header** : `1584 × 396px` / `1500 × 500px`
- **Thumbnail YouTube / Vidéo** : `1280 × 720px`

### Le "Thumbnail Test" (Règle d'or)
Réduis mentalement (ou réellement) le visuel à `300px` de large :
1. **Le message principal est-il lisible en 1 seconde ?** (Titre max 5–8 mots, taille ≥ `56–76px` sur un canvas `1200px`).
2. **Un seul sujet visuel dominant** (soit un produit/UI net, soit une typo monumentale, soit une donnée choc — jamais les trois en concurrence).
3. **Zones de sécurité** : garde `64–80px` de marge intérieure libre autour de tous les bords pour éviter tout recadrage automatique par les plateformes.
4. **Signature de marque sobre** : logo ou nom de marque placé proprement dans un coin, sans écraser le message.

---

## 3. Emails HTML (Transactionnels & Newsletters)

- **Largeur conteneur** : `560–600px` centré sur fond neutre (`#F4F5F7` ou `#FAF8F5`).
- **Structure robuste** : mise en page simple 1 colonne (safe Outlook / Gmail / Apple Mail), CSS inliné pour compatibilité, polices système propres avec fallback fiable (`-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif`).
- **Un seul CTA principal** : bouton net (`padding: 12px 24px`, `border-radius` cohérent avec la marque, contraste WCAG ≥ 4.5:1) visible rapidement sans scroller longuement.
- **Dark mode résilient** : évite les logos noirs transparents sur fond transparent (ajoute un halo/fond subtil ou version adaptative), utilise des couleurs de bordure translucides.
