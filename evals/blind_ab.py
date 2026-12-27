#!/usr/bin/env python3
"""
Design Max v2.5 — Blind Human A/B Benchmark Runner (zero dependencies).

Tests whether the Design Max plugin ACTUALLY improves visual quality and readability:
  1. `init`: creates a structured run folder for the 10 benchmark prompts (baseline vs treatment).
  2. `package`: cryptographically randomizes A/B side assignment per prompt, strips identifying
     labels, saves a private `answer-key.json`, and generates a standalone `blind-vote.html`
     voting app for human evaluators.
  3. `score`: de-blinds voter JSON files against `answer-key.json`, computes win rates and
     exact two-sided binomial sign-test p-values, and writes `results.md`.

Usage:
  python evals/blind_ab.py init --out evals/runs/v2.5
  python evals/blind_ab.py package --run evals/runs/v2.5
  python evals/blind_ab.py score --run evals/runs/v2.5 --votes evals/runs/v2.5/votes
"""

from __future__ import annotations

import argparse
import html
import json
import math
import secrets
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


PROMPTS_FILE = Path(__file__).resolve().parent / "prompts.json"
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")
CRITERIA = [
    ("readability", "Lisibilité & clarté (textes, graphiques, mobile)"),
    ("hierarchy", "Hiérarchie & confort visuel (équilibre, espace, repères)"),
    ("overall", "Préférence globale / beauté perçue"),
]


def load_prompts(path: Path) -> List[Dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    return data["prompts"]


def find_shots(folder: Path) -> Dict[str, Path]:
    """Locate desktop and optional mobile screenshots inside a prompt folder."""
    found: Dict[str, Path] = {}
    if not folder.exists():
        return found
    imgs = sorted([p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS])
    for img in imgs:
        low = img.stem.lower()
        if "mobile" in low or "390" in low:
            found.setdefault("mobile", img)
        elif "desktop" in low or "1440" in low or "slide" in low:
            found.setdefault("desktop", img)
    if "desktop" not in found and imgs:
        found["desktop"] = imgs[0]
    if "mobile" not in found and len(imgs) > 1:
        for img in imgs:
            if img != found.get("desktop"):
                found["mobile"] = img
                break
    return found


def cmd_init(out_dir: Path, prompts_path: Path) -> int:
    prompts = load_prompts(prompts_path)
    (out_dir / "votes").mkdir(parents=True, exist_ok=True)
    for arm in ("baseline", "treatment"):
        for p in prompts:
            (out_dir / arm / p["id"]).mkdir(parents=True, exist_ok=True)

    guide_lines = [
        f"# Campagne Blind A/B — {out_dir.name}",
        "",
        "## Comment remplir cette campagne",
        "1. Pour chacun des 10 prompts ci-dessous :",
        "   - **Sans plug-in (`baseline/<id>/`)** : générez le livrable avec le modèle brut (sans Design Max), puis déposez `desktop.png` (et `mobile.png` si Web/App).",
        "   - **Avec Design Max (`treatment/<id>/`)** : générez le livrable avec Design Max activé, puis déposez `desktop.png` (et `mobile.png` si Web/App).",
        "2. Lancez `python evals/blind_ab.py package --run " + str(out_dir) + "` pour créer le pack de vote anonyme (`blind-pack/blind-vote.html`).",
        "3. Partagez UNIQUEMENT le dossier `blind-pack/` aux votants (gardez `answer-key.json` privé !).",
        "4. Récupérez leurs fichiers `votes-*.json` dans `votes/`, puis lancez `python evals/blind_ab.py score --run " + str(out_dir) + " --votes " + str(out_dir / "votes") + "`.",
        "",
        "## Les 10 Prompts",
        "",
    ]
    for i, p in enumerate(prompts, 1):
        guide_lines.append(f"### {i:02d}. `{p['id']}` — {p['title']} ({p['deliverable_type']})")
        guide_lines.append(f"> {p['prompt']}")
        guide_lines.append("")

    (out_dir / "CHECKLIST.md").write_text("\n".join(guide_lines), encoding="utf-8")
    print(f"[OK] Initialized blind A/B run directory at: {out_dir}")
    print(f"     Created 10 baseline/ and 10 treatment/ prompt folders + CHECKLIST.md.")
    return 0


def build_voting_html(run_name: str, items: List[Dict[str, Any]]) -> str:
    payload_json = json.dumps(items, ensure_ascii=False)
    criteria_json = json.dumps(CRITERIA, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Vote à l'aveugle A/B — {html.escape(run_name)}</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; background: #F1F5F9; color: #0F172A;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5;
    }}
    header {{
      position: sticky; top: 0; z-index: 20; background: #FFFFFF;
      border-bottom: 1px solid #CBD5E1; padding: 14px 24px;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
    }}
    header h1 {{ margin: 0; font-size: 18px; }}
    header p {{ margin: 2px 0 0; font-size: 13px; color: #475569; }}
    .voter-bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }}
    input[type="text"] {{
      min-height: 40px; padding: 0 12px; border: 1px solid #CBD5E1; border-radius: 8px; font-size: 14px;
    }}
    .btn {{
      min-height: 40px; padding: 0 16px; border-radius: 8px; border: 1px solid #0F172A;
      background: #0F172A; color: #FFFFFF; font-weight: 600; font-size: 14px; cursor: pointer;
    }}
    .btn.secondary {{ background: #FFFFFF; color: #0F172A; border-color: #CBD5E1; }}
    main {{ max-width: 1520px; margin: 24px auto 64px; padding: 0 20px; display: grid; gap: 28px; }}
    .case {{
      background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 14px; overflow: hidden;
    }}
    .case-head {{
      padding: 16px 20px; border-bottom: 1px solid #E2E8F0;
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
    }}
    .case-head h2 {{ margin: 0; font-size: 17px; }}
    .case-prompt {{ margin: 4px 0 0; font-size: 13px; color: #475569; max-width: 85ch; }}
    .vp-toggle {{ display: flex; gap: 6px; }}
    .vp-btn {{
      min-height: 36px; padding: 0 12px; border-radius: 8px; border: 1px solid #CBD5E1;
      background: #F8FAFC; color: #334155; font-size: 13px; font-weight: 600; cursor: pointer;
    }}
    .vp-btn[aria-pressed="true"] {{ background: #0F172A; color: #FFFFFF; border-color: #0F172A; }}
    .pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; padding: 18px 20px; background: #F8FAFC; }}
    @media (max-width: 900px) {{ .pair {{ grid-template-columns: 1fr; }} }}
    .side {{
      background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px;
      display: flex; flex-direction: column; gap: 8px;
    }}
    .side-label {{ font-weight: 700; font-size: 14px; color: #0F172A; }}
    .side img {{
      width: 100%; height: auto; max-height: 620px; object-fit: contain;
      border: 1px solid #E2E8F0; border-radius: 6px; background: #F1F5F9; cursor: zoom-in;
    }}
    .vote-panel {{ padding: 16px 20px; border-top: 1px solid #E2E8F0; display: grid; gap: 12px; }}
    .crit-row {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
      padding: 6px 0; border-bottom: 1px solid #F1F5F9;
    }}
    .crit-label {{ font-size: 14px; font-weight: 600; }}
    .choice-group {{ display: flex; gap: 8px; }}
    .choice {{
      min-height: 40px; min-width: 88px; padding: 0 14px; border-radius: 8px;
      border: 1px solid #CBD5E1; background: #FFFFFF; color: #1E293B; font-weight: 600; cursor: pointer;
    }}
    .choice[aria-pressed="true"] {{ background: #1D4ED8; color: #FFFFFF; border-color: #1D4ED8; }}
    textarea {{
      width: 100%; min-height: 54px; padding: 10px; border: 1px solid #CBD5E1;
      border-radius: 8px; font-family: inherit; font-size: 13px;
    }}
    .progress {{ font-size: 13px; font-weight: 600; color: #1D4ED8; }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Vote à l'aveugle A/B — {html.escape(run_name)}</h1>
      <p>L'ordre A / B est tiré au sort pour chaque écran. Jugez uniquement le rendu visible.</p>
    </div>
    <div class="voter-bar">
      <span class="progress" id="progress">0 / {len(items)} complets</span>
      <input type="text" id="voterName" placeholder="Votre prénom / pseudo" aria-label="Votre prénom">
      <button class="btn" id="exportBtn" type="button">Télécharger mes votes (.json)</button>
    </div>
  </header>
  <main id="app"></main>
  <script>
    const ITEMS = {payload_json};
    const CRITERIA = {criteria_json};
    const state = {{}};
    ITEMS.forEach(it => {{
      state[it.id] = {{ readability: null, hierarchy: null, overall: null, note: "" }};
    }});

    const app = document.getElementById("app");
    const prog = document.getElementById("progress");

    function updateProgress() {{
      const done = ITEMS.filter(it => CRITERIA.every(([k]) => state[it.id][k] !== null)).length;
      prog.textContent = `${{done}} / ${{ITEMS.length}} complets`;
    }}

    ITEMS.forEach((it, idx) => {{
      const sec = document.createElement("section");
      sec.className = "case";
      const hasMobile = Boolean(it.a.mobile && it.b.mobile);
      sec.innerHTML = `
        <div class="case-head">
          <div>
            <h2>${{idx + 1}}. ${{it.title}} (${{it.deliverable_type}})</h2>
            <p class="case-prompt">${{it.prompt}}</p>
          </div>
          ${{hasMobile ? `<div class="vp-toggle">
            <button type="button" class="vp-btn" data-vp="desktop" aria-pressed="true">Ordinateur</button>
            <button type="button" class="vp-btn" data-vp="mobile" aria-pressed="false">Mobile</button>
          </div>` : ""}}
        </div>
        <div class="pair">
          <div class="side">
            <div class="side-label">Option A</div>
            <img data-side="a" src="${{it.a.desktop}}" alt="Option A">
          </div>
          <div class="side">
            <div class="side-label">Option B</div>
            <img data-side="b" src="${{it.b.desktop}}" alt="Option B">
          </div>
        </div>
        <div class="vote-panel">
          ${{CRITERIA.map(([key, label]) => `
            <div class="crit-row">
              <span class="crit-label">${{label}}</span>
              <div class="choice-group" data-crit="${{key}}">
                <button type="button" class="choice" data-val="A" aria-pressed="false">Option A</button>
                <button type="button" class="choice" data-val="TIE" aria-pressed="false">Égalité</button>
                <button type="button" class="choice" data-val="B" aria-pressed="false">Option B</button>
              </div>
            </div>
          `).join("")}}
          <textarea placeholder="Commentaire optionnel (défaut repéré, raison du choix)..."></textarea>
        </div>
      `;

      sec.querySelectorAll(".vp-btn").forEach(btn => {{
        btn.addEventListener("click", () => {{
          sec.querySelectorAll(".vp-btn").forEach(b => b.setAttribute("aria-pressed", b === btn ? "true" : "false"));
          const vp = btn.dataset.vp;
          sec.querySelector('img[data-side="a"]').src = it.a[vp];
          sec.querySelector('img[data-side="b"]').src = it.b[vp];
        }});
      }});

      sec.querySelectorAll("img").forEach(im => {{
        im.addEventListener("click", () => window.open(im.src, "_blank"));
      }});

      sec.querySelectorAll(".choice-group").forEach(grp => {{
        const crit = grp.dataset.crit;
        grp.querySelectorAll(".choice").forEach(btn => {{
          btn.addEventListener("click", () => {{
            state[it.id][crit] = btn.dataset.val;
            grp.querySelectorAll(".choice").forEach(b => b.setAttribute("aria-pressed", b === btn ? "true" : "false"));
            updateProgress();
          }});
        }});
      }});

      sec.querySelector("textarea").addEventListener("input", (e) => {{
        state[it.id].note = e.target.value;
      }});
      app.appendChild(sec);
    }});

    document.getElementById("exportBtn").addEventListener("click", () => {{
      const voter = (document.getElementById("voterName").value || "anonyme").trim();
      const missing = ITEMS.filter(it => CRITERIA.some(([k]) => state[it.id][k] === null));
      if (missing.length > 0 && !confirm(`${{missing.length}} écran(s) incomplet(s). Exporter quand même ?`)) return;
      const out = {{ run: {json.dumps(run_name)}, voter, timestamp: new Date().toISOString(), votes: state }};
      const blob = new Blob([JSON.stringify(out, null, 2)], {{ type: "application/json" }});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `votes-${{voter.toLowerCase().replace(/[^a-z0-9]+/g, "-") || "anonyme"}}.json`;
      a.click();
    }});
  </script>
</body>
</html>
"""


def cmd_package(run_dir: Path, prompts_path: Path) -> int:
    prompts = load_prompts(prompts_path)
    rng = secrets.SystemRandom()
    blind_dir = run_dir / "blind-pack"
    assets_dir = blind_dir / "assets"
    if blind_dir.exists():
        shutil.rmtree(blind_dir)
    assets_dir.mkdir(parents=True, exist_ok=True)

    answer_key: Dict[str, Dict[str, str]] = {}
    items: List[Dict[str, Any]] = []
    skipped: List[str] = []

    for idx, p in enumerate(prompts, 1):
        pid = p["id"]
        b_shots = find_shots(run_dir / "baseline" / pid)
        t_shots = find_shots(run_dir / "treatment" / pid)
        if "desktop" not in b_shots or "desktop" not in t_shots:
            skipped.append(pid)
            continue

        # Independent cryptographic coin flip per prompt
        treatment_is_a = rng.choice([True, False])
        side_map = {"A": "treatment", "B": "baseline"} if treatment_is_a else {"A": "baseline", "B": "treatment"}
        answer_key[pid] = side_map

        sources = {"A": t_shots if treatment_is_a else b_shots, "B": b_shots if treatment_is_a else t_shots}
        entry: Dict[str, Any] = {
            "id": pid,
            "title": p["title"],
            "deliverable_type": p["deliverable_type"],
            "prompt": p["prompt"],
            "a": {},
            "b": {},
        }
        for side_key, arm_shots in sources.items():
            low_side = side_key.lower()
            for vp in ("desktop", "mobile"):
                if vp in arm_shots:
                    src = arm_shots[vp]
                    dst_name = f"case-{idx:02d}-{low_side}-{vp}{src.suffix.lower()}"
                    shutil.copy2(src, assets_dir / dst_name)
                    entry[low_side][vp] = f"assets/{dst_name}"
        items.append(entry)

    if not items:
        print(f"[UNVERIFIED] No paired baseline/treatment screenshots found in {run_dir}.")
        print("Deposit desktop.png (and optional mobile.png) into baseline/<id>/ and treatment/<id>/ first.")
        return 2

    (run_dir / "answer-key.json").write_text(
        json.dumps({"run": run_dir.name, "mapping": answer_key}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (blind_dir / "blind-vote.html").write_text(build_voting_html(run_dir.name, items), encoding="utf-8")

    print(f"[OK] Packaged {len(items)} blind A/B pair(s) into: {blind_dir / 'blind-vote.html'}")
    print(f"     Private answer key saved to: {run_dir / 'answer-key.json'} (DO NOT share with voters)")
    if skipped:
        print(f"WARN Skipped {len(skipped)} incomplete prompt(s): {', '.join(skipped)}")
    return 0


def two_sided_sign_test_p(wins: int, losses: int) -> float:
    """Exact two-sided binomial p-value for H0: p = 0.5 (excluding ties)."""
    n = wins + losses
    if n == 0:
        return 1.0
    k = min(wins, losses)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def cmd_score(run_dir: Path, votes_path: Path) -> int:
    key_file = run_dir / "answer-key.json"
    if not key_file.exists():
        print(f"[ERROR] Missing private answer key: {key_file}. Run `package` first.")
        return 2
    mapping: Dict[str, Dict[str, str]] = json.loads(key_file.read_text(encoding="utf-8-sig"))["mapping"]

    vote_files = [votes_path] if votes_path.is_file() else sorted(votes_path.glob("*.json"))
    if not vote_files:
        print(f"[UNVERIFIED] No voter JSON files found in: {votes_path}")
        return 2

    totals: Dict[str, Dict[str, int]] = {
        k: {"treatment": 0, "baseline": 0, "tie": 0} for k, _ in CRITERIA
    }
    per_prompt: Dict[str, Dict[str, int]] = {
        pid: {"treatment": 0, "baseline": 0, "tie": 0} for pid in mapping
    }
    voters: List[str] = []

    for vf in vote_files:
        data = json.loads(vf.read_text(encoding="utf-8-sig"))
        voters.append(str(data.get("voter", vf.stem)))
        votes = data.get("votes", {})
        for pid, side_map in mapping.items():
            pv = votes.get(pid, {})
            for crit_key, _ in CRITERIA:
                choice = pv.get(crit_key)
                if choice in ("A", "B"):
                    winner = side_map[choice]
                elif choice == "TIE":
                    winner = "tie"
                else:
                    continue
                totals[crit_key][winner] += 1
                if crit_key == "overall":
                    per_prompt[pid][winner] += 1

    lines = [
        f"# Résultats Blind A/B — {run_dir.name}",
        "",
        f"- **Votants :** {len(voters)} ({', '.join(voters)})",
        f"- **Écrans évalués :** {len(mapping)}",
        "",
        "## Synthèse par critère (Design Max vs Sans plug-in)",
        "",
        "| Critère | Design Max | Sans plug-in | Égalité | Taux victoire (hors égalités) | p-value (sign test) |",
        "| :--- | :-: | :-: | :-: | :-: | :-: |",
    ]
    for crit_key, crit_label in CRITERIA:
        t_w = totals[crit_key]["treatment"]
        b_w = totals[crit_key]["baseline"]
        ties = totals[crit_key]["tie"]
        decided = t_w + b_w
        rate = f"{(100.0 * t_w / decided):.1f} %" if decided else "N/A"
        pval = two_sided_sign_test_p(t_w, b_w)
        lines.append(f"| {crit_label} | **{t_w}** | {b_w} | {ties} | {rate} | `{pval:.4f}` |")

    lines.extend([
        "",
        "## Détail par demande (Préférence globale / beauté)",
        "",
        "| Prompt | Design Max | Sans plug-in | Égalité |",
        "| :--- | :-: | :-: | :-: |",
    ])
    for pid, res in per_prompt.items():
        lines.append(f"| `{pid}` | {res['treatment']} | {res['baseline']} | {res['tie']} |")

    ov = totals["overall"]
    decided_ov = ov["treatment"] + ov["baseline"]
    ov_rate = (100.0 * ov["treatment"] / decided_ov) if decided_ov else 0.0
    ov_p = two_sided_sign_test_p(ov["treatment"], ov["baseline"])
    lines.append("")
    if decided_ov == 0:
        verdict = "NON CONCLUANT (0 vote décisif)."
    elif ov_rate >= 60.0 and ov_p < 0.05:
        verdict = f"GAIN DÉMONTRÉ ({ov_rate:.1f} % de victoires Design Max, p = {ov_p:.4f} < 0.05)."
    elif ov_rate > 50.0:
        verdict = f"TENDANCE FAVORABLE MAIS NON SIGNIFICATIVE ({ov_rate:.1f} %, p = {ov_p:.4f}) — augmentez le nombre de votants."
    else:
        verdict = f"AUCUN GAIN PROUVÉ ({ov_rate:.1f} % Design Max, p = {ov_p:.4f}) — simplifiez ou corrigez le plug-in."
    lines.append(f"**Conclusion honnête :** {verdict}")

    report = "\n".join(lines) + "\n"
    out_md = run_dir / "results.md"
    out_md.write_text(report, encoding="utf-8")
    print(report)
    print(f"[OK] Report written to: {out_md}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Design Max v2.5 — Blind Human A/B Benchmark Runner")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Initialize baseline/treatment directories for the 10 benchmark prompts")
    p_init.add_argument("--out", type=Path, required=True, help="Output run directory (e.g. evals/runs/v2.5)")
    p_init.add_argument("--prompts", type=Path, default=PROMPTS_FILE)

    p_pkg = sub.add_parser("package", help="Randomize A/B pairs and build blind-vote.html")
    p_pkg.add_argument("--run", type=Path, required=True, help="Run directory containing baseline/ and treatment/")
    p_pkg.add_argument("--prompts", type=Path, default=PROMPTS_FILE)

    p_score = sub.add_parser("score", help="De-blind voter JSON files and compute win rates + p-value")
    p_score.add_argument("--run", type=Path, required=True, help="Run directory containing answer-key.json")
    p_score.add_argument("--votes", type=Path, required=True, help="Directory of voter .json files (or single file)")

    args = parser.parse_args()
    if args.cmd == "init":
        return cmd_init(args.out, args.prompts)
    if args.cmd == "package":
        return cmd_package(args.run, args.prompts)
    if args.cmd == "score":
        return cmd_score(args.run, args.votes)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
