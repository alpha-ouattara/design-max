# Protocole du Juge Visuel Indépendant (Séparer l'Auteur du Juge)

**Principe :** L'agent qui a écrit le code ne doit **jamais** s'attribuer sa propre note sur 100. L'auto-notation masque les défauts évidents (graphique mobile illisible, boutons trop petits, hiérarchie molle).

La revue visuelle est confiée à un **second agent** (sous-agent ou session vierge) qui **ne voit que les captures d'écran** et le brief d'origine.

---

## 1. Barrière d'information (stricte)

### Ce que le Juge REÇOIT :
1. **Les captures réelles** produites par `audit_render.py` (`desktop-1440x900.png`, `mobile-390x844.png`) ou les PNG de chaque slide/page.
2. **Le brief utilisateur initial** (2–3 lignes : objectif, audience, type de livrable).
3. *(Optionnel)* Le résumé factuel de `audit_render.py` / `audit_pptx.py` (uniquement les mesures, pas le code).

### Ce que le Juge NE DOIT PAS recevoir :
- ❌ Le code source (HTML, CSS, JS, JSX, Python).
- ❌ Le fichier `design-lock.json` ou la Fiche DA de l'auteur.
- ❌ Les justifications de l'auteur (*« j'ai choisi ce gris pour... »*).
- ❌ Une note chiffrée à confirmer (*« dis-moi si ça vaut 90/100 »*).

---

## 2. Prompt du Juge (à passer tel quel au second agent)

```markdown
Tu es un Juge Visuel indépendant. Tu ne connais pas le code ni les intentions de l'auteur.
Brief d'origine : <COLLER LE BRIEF EN 2-3 LIGNES>

Ouvre UNIQUEMENT les captures fournies avec `read_file` (Desktop + Mobile, ou chaque slide/page) :
- <CHEMIN CAPTURE 1>
- <CHEMIN CAPTURE 2>

Ne donne PAS de note sur 100. Réponds exactement dans ce format :

### Verdict : PASS | REVISE

### Top 3 défauts principaux (obligatoire, classés du plus grave au moins grave)
1. **[Viewport / Zone]** — *Symptôme observable* → *Correction concrète*.
2. **[Viewport / Zone]** — *Symptôme observable* → *Correction concrète*.
3. **[Viewport / Zone]** — *Symptôme observable* → *Correction concrète*.

### Contrôle visuel factuel
- **Premier élément vu en 1 seconde :** ...
- **Lisibilité mobile & graphiques/SVG :** OK / Défaut (...).
- **Zones tactiles & débordements :** OK / Défaut (...).
- **Contraste & alignement :** OK / Défaut (...).
- **Crédibilité métier (zéro contenu factice / cliché générique) :** OK / Défaut (...).

Règle de verdict :
- `REVISE` si au moins 1 défaut compromet la lisibilité (texte ou graphique illisible), déborde sur mobile, rend une action ambiguë, ou brise le contraste.
- `PASS` uniquement si les 3 défauts cités sont mineurs et ne bloquent pas l'usage réel.
```

---

## 3. Boucle de correction (max 2 tours)

1. L'agent **Auteur** exécute `audit_render.py` (ou export PNG des slides) et lance un sous-agent **Juge** en contexte vierge (`research` / `self` en lecture seule sur les captures).
2. Si le Juge répond **`REVISE`** :
   - L'Auteur corrige les défauts bloquants (et les 3 défauts cités),
   - Re-exécute `audit_render.py` pour produire de nouvelles captures,
   - Soumet les nouvelles captures à un **nouveau Juge vierge**.
3. Maximum **2 itérations** : si un point mineur subsiste après correction, livrer en le signalant honnêtement à l'utilisateur.
4. **Si l'environnement ne permet pas de lancer un second agent** : le dire explicitement (*« Revue par Juge séparé non exécutée dans cet environnement »*) et fournir les captures + le prompt ci-dessus à l'utilisateur. Ne jamais prétendre qu'une auto-relecture remplace un Juge indépendant.
