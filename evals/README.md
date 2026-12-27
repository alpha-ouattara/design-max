# Évaluation à l'aveugle du Plug-in Design Max (`Blind A/B`)

Un plug-in de design ne se prouve pas par ses propres promesses : il se prouve en **test à l'aveugle avec de vrais humains**.

Ce dossier contient **10 demandes représentatives** ([`prompts.json`](./prompts.json)) couvrant landing pages, dashboard mobile avec graphique SVG, app mobile, console dense, pitch deck `.pptx`, rapport PDF, email HTML, motion et itération anti-régression, ainsi que le script 0-dépendance [`blind_ab.py`](./blind_ab.py).

---

## Protocole en 4 étapes

### 1. Initialiser une campagne
```powershell
python evals/blind_ab.py init --out evals/runs/v2.5
```
Crée 10 dossiers sous `baseline/` (**sans plug-in**) et 10 dossiers sous `treatment/` (**avec Design Max**), plus `CHECKLIST.md`.

### 2. Générer avec et sans le plug-in
Pour chacune des 10 demandes (même modèle, même température, zéro retouche manuelle) :
- **Sans Design Max** → enregistrer `desktop.png` (et `mobile.png` via `audit_render.py`) dans `evals/runs/v2.5/baseline/<id>/`.
- **Avec Design Max** → enregistrer `desktop.png` (et `mobile.png`) dans `evals/runs/v2.5/treatment/<id>/`.

### 3. Créer le pack de vote anonyme
```powershell
python evals/blind_ab.py package --run evals/runs/v2.5
```
- Tire aléatoirement A / B pour chaque écran (indépendamment) et enregistre la clé secrète dans `evals/runs/v2.5/answer-key.json` (**ne pas partager aux votants**).
- Génère `evals/runs/v2.5/blind-pack/blind-vote.html` (application autonome avec bascule Ordinateur / Mobile et zoom).
- Partagez uniquement le dossier `blind-pack/` à 3–10 personnes : chacune vote sur **Lisibilité**, **Hiérarchie** et **Préférence globale / beauté** puis télécharge son `votes-<nom>.json`.

### 4. Dépouiller et mesurer le gain réel
Déposez les fichiers `votes-*.json` dans `evals/runs/v2.5/votes/` puis lancez :
```powershell
python evals/blind_ab.py score --run evals/runs/v2.5 --votes evals/runs/v2.5/votes
```
Produit `evals/runs/v2.5/results.md` avec le taux de victoire par critère, le détail par type de livrable et la **p-value exacte (sign test binomial)**.
