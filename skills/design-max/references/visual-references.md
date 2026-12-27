# Écrans de Référence Annotés — Montrer au lieu de Décrire

Les mots vagues comme *« calme »*, *« premium »*, *« épuré »* ou *« moderne »* ne guident ni un humain ni un modèle. Ce guide montre **4 planches Bon vs Mauvais** annotées avec des critères **observables et mesurables**.

> **Consigne pour l'agent :** Ouvre la planche correspondant au type de livrable avec `read_file` avant de concevoir, et utilise les repères chiffrés ci-dessous pour vérifier le résultat.

---

## 1. Landing Page / Site Web

![Référence Landing Page Bon vs Mauvais](./visuals/ref-landing-good-bad.png)

| Critère mesurable | Mauvais (à bloquer) | Bon (à viser) |
| :--- | :--- | :--- |
| **Point focal & CTA** | 3 boutons primaires concurrents sur la même ligne | 1 CTA primaire (≥ 44px haut) + 1 lien secondaire discret |
| **Hiérarchie** | Titre centré + paragraphe long centré | Titre aligné à gauche, ratio Display/Body ≥ 2,5× |
| **Contraste** | Sous-titre gris foncé sur fond sombre (`2,7:1`) | Texte principal > `10:1`, secondaire ≥ `4,5:1` |
| **Preuve visuelle** | 3 cartes identiques à ronds pastel + slogan vide | 1 capture/composant métier réel avec vraies données |

---

## 2. Dashboard & Graphique Mobile (`390px`)

![Référence Dashboard Mobile Bon vs Mauvais](./visuals/ref-dashboard-mobile-good-bad.png)

| Critère mesurable | Mauvais (à bloquer) | Bon (à viser) |
| :--- | :--- | :--- |
| **Textes SVG rendus** | `viewBox="0 0 960 320"` rétréci à `350px` → labels de `6px` chevauchés | `viewBox` adapté mobile, labels rendus ≥ `11–12px`, 3–4 graduations espacées |
| **Zones tactiles** | Boutons de filtre `22px` de haut | Boutons & onglets ≥ `44×44px` sur mobile |
| **Débordement** | Cartes KPI qui dépassent hors de l'écran (`+38px`) | `0px` de scroll horizontal (`scrollWidth <= innerWidth`) |
| **Chiffres & contexte** | `1428600€` sans séparateur, sans période ni delta | `1 428 600 €` en `tabular-nums` + période + variation |

> **Contrôle automatique :** `python scripts/audit_render.py page.html --out-dir ./shots` mesure ces 4 critères sur `1440×900` et `390×844`.

---

## 3. Slide PowerPoint / Pitch Deck (`16:9`)

![Référence Slide PowerPoint Bon vs Mauvais](./visuals/ref-deck-slide-good-bad.png)

| Critère mesurable | Mauvais (à bloquer) | Bon (à viser) |
| :--- | :--- | :--- |
| **Titre** | Descriptif générique (*« Résultats Q3 »*) | **Action Title** qui énonce la conclusion chiffrée |
| **Densité** | 9 puces / 115 mots serrés | ≤ 50 mots, 1 graphique + 3 repères chiffrés |
| **Géométrie** | Boîte graphique qui chevauche les puces, marges `0,2"` | `0` collision AABB, marges ≥ `0,6–0,7"`, ≥ `35 %` de vide |
| **Couleur** | Toutes les barres uniformes sans mise en évidence | 1 seule barre mise en avant dans la couleur d'accent |

> **Contrôle automatique :** `python scripts/audit_pptx.py deck.pptx --lock design-lock.json` + export PNG de chaque slide pour le Juge.

---

## 4. Rapport PDF / Document Exécutif

![Référence Document PDF Bon vs Mauvais](./visuals/ref-document-good-bad.png)

| Critère mesurable | Mauvais (à bloquer) | Bon (à viser) |
| :--- | :--- | :--- |
| **Largeur de ligne** | `105+` caractères bord à bord | `55–68` caractères max (`max-width: 65ch`) |
| **Synthèse** | Aucun résumé ; il faut tout lire pour conclure | Encadré **« À retenir »** en tête de page |
| **Tableau** | Zebra striping sombre + chiffres alignés à gauche | Filets `1px` sobres + chiffres `tabular-nums` alignés à droite |
| **Cellules vides** | Mélange de `0`, `N/A` et cases vides | Convention uniforme `--` pour toute donnée absente |
