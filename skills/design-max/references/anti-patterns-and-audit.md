# Anti-Patterns & Protocole de Vérification (Sans Auto-Note `/100`)

Ce guide remplace l'ancienne auto-notation `/100` (biaisée quand l'auteur se juge lui-même) par :
1. Une **liste courte de défauts observables** illustrés dans [visual-references.md](./visual-references.md),
2. Des **contrôles automatiques du rendu réel** (`audit_render.py`, `audit_tokens.py`, `check_regression.py`, `audit_pptx.py`),
3. Une **critique indépendante par un Juge séparé** qui ne voit que les captures ([visual-judge.md](./visual-judge.md)).

---

## 1. Défauts bloquants les plus fréquents (Observables & Mesurables)

| # | Défaut observable | Mesure qui le détecte | Correction directe |
| :-: | :--- | :--- | :--- |
| 1 | **Graphique SVG illisible sur mobile** | `audit_render.py` (`svg text < 10px` ou collision AABB) | Adapter le `viewBox` mobile, réduire à 3–5 graduations, labels ≥ `11–12px` rendus |
| 2 | **Cibles tactiles trop petites sur mobile** | `audit_render.py` (`width < 44px` ou `height < 44px`) | Fixer `min-height: 44px; min-width: 44px` sur boutons, filtres et onglets |
| 3 | **Débordement horizontal mobile** | `audit_render.py` (`scrollWidth > innerWidth`) | Empiler en 1 colonne sous `480px`, ajouter `min-width: 0` sur enfants flex/grid |
| 4 | **Contraste insuffisant** | `audit_tokens.py` + `audit_render.py` (`< 4.5:1` / `< 3.0:1`) | Assombrir ou éclaircir jusqu'à passer WCAG AA sur le fond réel |
| 5 | **Validation à vide / schéma cassé** | `audit_tokens.py` (`UNVERIFIED`, code 2) | Aligner `design-lock.json` sur `schemas/design-lock.schema.json` |
| 6 | **Couleurs en dur / dérive d'itération** | `check_regression.py --verify` | Utiliser uniquement `var(--*)` et préserver les variables de la baseline |
| 7 | **Violet/slate cliché + 3 CTA concurrents** | Revue Juge sur captures + [visual-references.md](./visual-references.md) | 1 palette ancrée dans le domaine, 1 seul CTA primaire dominant |
| 8 | **Mur de texte / collisions en PowerPoint** | `audit_pptx.py` (`> 110 mots`, chevauchement AABB) | 1 Action Title, ≤ 50 mots, 1 graphique annoté, marges ≥ `0,6"` |

---

## 2. Pipeline de Vérification (Aucun Résultat Vide Accepté)

```powershell
# 1. Schéma strict + contrastes tokens
python scripts/audit_tokens.py design-lock.json

# 2. Code statique + baseline anti-régression
python scripts/check_regression.py ./src --lock design-lock.json --verify .design-baseline.json

# 3. Rendu réel Desktop (1440x900) + Mobile (390x844) : textes HTML/SVG, cibles tactiles, débordements, contraste
python scripts/audit_render.py index.html --out-dir ./audit-shots --json ./audit-shots/report.json

# 4. Si PowerPoint : géométrie OpenXML + export PNG des slides
python scripts/audit_pptx.py presentation.pptx --lock design-lock.json
```

### Codes de sortie uniformes (tous les scripts)
- **`0` (`APPROVED`)** : au moins 1 contrôle obligatoire a réussi et `0` échec.
- **`1` (`BLOCKED`)** : défaut bloquant détecté — corriger avant de livrer.
- **`2` (`UNVERIFIED`)** : outil indisponible, fichier manquant, ou `0` contrôle exécuté — **ne jamais présenter le livrable comme validé**.

---

## 3. Revue finale : Juge séparé (remplace la note `/100`)

Après passage des scripts, transmets **uniquement les captures** (et le brief) à un second agent selon [visual-judge.md](./visual-judge.md). Il doit citer les **3 défauts principaux** et rendre `PASS` ou `REVISE`.
