#!/usr/bin/env python3
"""
Design Max v2.5 — Compare-Before-Build Preview Generator (zero dependencies).

Generates a self-contained interactive HTML page (`directions-preview.html`) presenting
2 or 3 genuinely distinct artistic directions side-by-side (desktop & mobile toggle)
so the user can SEE and CHOOSE before any production code or `design-lock.json` is written.

Features:
  - Enforces 2 to 3 directions and checks real visual diversity (palette, polarity, fonts, radii).
  - Computes real WCAG 2.1 contrast badges for every direction.
  - Renders each direction with realistic domain copy, primary CTA, KPI block, and responsive SVG chart.
  - Supports side-by-side, single-direction focus, and 390px mobile preview toggles.
  - Optional `--screenshot path.png` when Playwright is available.

Usage:
  python preview_directions.py --spec directions.json --out directions-preview.html
  python preview_directions.py --init-example directions.json
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


HEX_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def esc(val: Any) -> str:
    return html.escape("" if val is None else str(val), quote=True)


def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    m = HEX_RE.match(h.strip())
    if not m:
        return (128, 128, 128)
    raw = m.group(1)
    if len(raw) == 3:
        raw = "".join(c * 2 for c in raw)
    return int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16)


def luminance(rgb: Tuple[int, int, int]) -> float:
    def ch(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def contrast(c1: str, c2: str) -> float:
    l1 = luminance(hex_to_rgb(c1))
    l2 = luminance(hex_to_rgb(c2))
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def color_distance(c1: str, c2: str) -> float:
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    return math.sqrt((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2)


def check_diversity(directions: List[Dict[str, Any]]) -> List[str]:
    warnings: List[str] = []
    for i in range(len(directions)):
        for j in range(i + 1, len(directions)):
            a, b = directions[i], directions[j]
            ca, cb = a.get("colors", {}), b.get("colors", {})
            bg_dist = color_distance(ca.get("bg_canvas", "#fff"), cb.get("bg_canvas", "#fff"))
            acc_dist = color_distance(ca.get("accent_primary", "#000"), cb.get("accent_primary", "#000"))
            same_display = (
                a.get("typography", {}).get("display", "").strip().lower()
                == b.get("typography", {}).get("display", "").strip().lower()
            )
            if bg_dist < 35 and acc_dist < 60 and same_display:
                warnings.append(
                    f"Directions '{a.get('name')}' and '{b.get('name')}' look too similar "
                    "(same canvas polarity, close accent, same display font). Differentiate at least 2 axes."
                )
    return warnings


def google_font_url(directions: List[Dict[str, Any]]) -> str:
    system_fonts = {
        "system-ui", "sans-serif", "serif", "monospace", "georgia", "arial",
        "helvetica", "helvetica neue", "segoe ui", "consolas", "sf pro",
    }
    families: List[str] = []
    seen = set()
    for d in directions:
        typo = d.get("typography", {})
        for role in ("display", "body", "mono"):
            f = str(typo.get(role, "")).split(",")[0].strip().strip("\"'")
            if f and f.lower() not in system_fonts and f.lower() not in seen:
                seen.add(f.lower())
                families.append(f.replace(" ", "+") + ":wght@400;600;700")
    if not families:
        return ""
    return "https://fonts.googleapis.com/css2?" + "&".join(f"family={fam}" for fam in families) + "&display=swap"


def render_direction_card(idx: int, d: Dict[str, Any], project: str) -> str:
    letter = chr(65 + idx)
    c = d["colors"]
    t = d["typography"]
    g = d.get("geometry", {})
    sample = d.get("sample", {})

    bg = c["bg_canvas"]
    surf = c["bg_surface"]
    text = c["text_primary"]
    sec = c["text_secondary"]
    acc = c["accent_primary"]
    on_acc = c["accent_on_primary"]
    border = c.get("border_subtle", "rgba(128,128,128,0.22)")

    r_card = int(g.get("card_radius_px", 12))
    r_btn = int(g.get("button_radius_px", 8))
    density = str(g.get("density", "balanced"))
    pad = "16px" if density == "compact" else ("26px" if density == "airy" else "20px")

    ratio_text = contrast(text, bg)
    ratio_btn = contrast(on_acc, acc)
    polarity = "Sombre" if luminance(hex_to_rgb(bg)) < 0.2 else "Clair"

    headline = sample.get("headline", f"{project} — Pilotage clair")
    subhead = sample.get("subhead", "Suivez vos indicateurs clés et arbitrez en un coup d'œil.")
    cta = sample.get("cta", "Démarrer")
    secondary_cta = sample.get("secondary_cta", "Voir l'exemple")
    kpi_label = sample.get("kpi_label", "Trésorerie nette")
    kpi_value = sample.get("kpi_value", "1 428 600 €")
    kpi_delta = sample.get("kpi_delta", "+8,4 % vs M-1")
    pros = d.get("pros", [])
    tradeoff = d.get("tradeoff", "")

    pros_html = "".join(f"<li>{esc(p)}</li>" for p in pros[:3])
    font_disp = esc(t.get("display", "Georgia, serif"))
    font_body = esc(t.get("body", "system-ui, sans-serif"))
    font_mono = esc(t.get("mono", "ui-monospace, monospace"))

    return f"""
    <article class="dir-wrap" data-dir="{letter}">
      <header class="dir-meta">
        <div class="dir-badge-row">
          <span class="dir-letter">Direction {letter}</span>
          <span class="dir-pill">{polarity}</span>
          <span class="dir-pill">Contraste texte {ratio_text:.1f}:1</span>
          <span class="dir-pill">Bouton {ratio_btn:.1f}:1</span>
        </div>
        <h2 class="dir-title">{esc(d.get('name', f'Direction {letter}'))}</h2>
        <p class="dir-summary">{esc(d.get('rationale', ''))}</p>
      </header>

      <div class="canvas-frame" style="background:{esc(bg)}; color:{esc(text)}; font-family:'{font_body}', system-ui, sans-serif; border-color:{esc(border)};">
        <div class="mock-nav" style="border-bottom:1px solid {esc(border)};">
          <strong style="font-family:'{font_disp}', Georgia, serif; font-size:15px; letter-spacing:-0.02em;">{esc(project)}</strong>
          <div class="mock-nav-links" style="color:{esc(sec)};">
            <span>Aperçu</span><span>Rapports</span>
            <span class="mock-nav-btn" style="background:{esc(acc)}; color:{esc(on_acc)}; border-radius:{r_btn}px;">{esc(cta)}</span>
          </div>
        </div>

        <div class="mock-body" style="padding:{pad};">
          <div class="mock-kicker" style="color:{esc(acc)};">PROPOSITION {letter} · {esc(d.get('archetype', ''))}</div>
          <h3 class="mock-h1" style="font-family:'{font_disp}', Georgia, serif; color:{esc(text)};">{esc(headline)}</h3>
          <p class="mock-sub" style="color:{esc(sec)};">{esc(subhead)}</p>

          <div class="mock-actions">
            <button type="button" class="mock-btn-primary" style="background:{esc(acc)}; color:{esc(on_acc)}; border-radius:{r_btn}px;">{esc(cta)}</button>
            <button type="button" class="mock-btn-sec" style="color:{esc(text)}; border:1px solid {esc(border)}; background:{esc(surf)}; border-radius:{r_btn}px;">{esc(secondary_cta)}</button>
          </div>

          <div class="mock-card" style="background:{esc(surf)}; border:1px solid {esc(border)}; border-radius:{r_card}px; padding:{pad};">
            <div class="mock-kpi-row">
              <div>
                <div class="mock-kpi-label" style="color:{esc(sec)};">{esc(kpi_label)}</div>
                <div class="mock-kpi-val" style="font-family:'{font_mono}', monospace; color:{esc(text)};">{esc(kpi_value)}</div>
              </div>
              <span class="mock-delta" style="color:{esc(acc)}; border:1px solid {esc(border)}; border-radius:999px;">{esc(kpi_delta)}</span>
            </div>
            <svg class="mock-chart" viewBox="0 0 320 96" role="img" aria-label="Aperçu graphique">
              <line x1="28" y1="70" x2="310" y2="70" stroke="{esc(border)}" stroke-width="1"/>
              <line x1="28" y1="40" x2="310" y2="40" stroke="{esc(border)}" stroke-width="1" stroke-dasharray="3 3"/>
              <polyline fill="none" stroke="{esc(acc)}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"
                points="32,62 86,54 140,48 194,35 248,30 302,16"/>
              <circle cx="302" cy="16" r="4" fill="{esc(acc)}"/>
              <text x="32" y="88" font-size="11" fill="{esc(sec)}">Jan</text>
              <text x="140" y="88" font-size="11" fill="{esc(sec)}">Mar</text>
              <text x="282" y="88" font-size="11" fill="{esc(sec)}">Jun</text>
              <text x="4" y="20" font-size="11" fill="{esc(sec)}">Max</text>
            </svg>
          </div>
        </div>
      </div>

      <footer class="dir-specs">
        <div class="swatches">
          <span class="sw" title="Canvas {esc(bg)}" style="background:{esc(bg)}"></span>
          <span class="sw" title="Surface {esc(surf)}" style="background:{esc(surf)}"></span>
          <span class="sw" title="Text {esc(text)}" style="background:{esc(text)}"></span>
          <span class="sw" title="Accent {esc(acc)}" style="background:{esc(acc)}"></span>
          <span class="spec-fonts">{esc(t.get('display'))} / {esc(t.get('body'))} · r={r_card}px</span>
        </div>
        <ul class="pros">{pros_html}</ul>
        {f'<p class="tradeoff"><strong>Point d&apos;attention :</strong> {esc(tradeoff)}</p>' if tradeoff else ''}
      </footer>
    </article>
    """


def build_html(spec: Dict[str, Any]) -> str:
    project = spec.get("project", "Projet")
    brief = spec.get("brief", "")
    directions = spec.get("directions", [])
    fonts_href = google_font_url(directions)
    fonts_link = f'<link rel="stylesheet" href="{esc(fonts_href)}">' if fonts_href else ""
    cards_html = "\n".join(render_direction_card(i, d, project) for i, d in enumerate(directions))

    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Comparer avant de construire — {esc(project)}</title>
  {fonts_link}
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; background: #F1F3F6; color: #14171F;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      line-height: 1.5;
    }}
    .topbar {{
      position: sticky; top: 0; z-index: 20;
      background: #FFFFFF; border-bottom: 1px solid #DDE2EA;
      padding: 14px 24px; display: flex; flex-wrap: wrap;
      align-items: center; justify-content: space-between; gap: 12px;
    }}
    .topbar h1 {{ margin: 0; font-size: 17px; letter-spacing: -0.01em; }}
    .topbar p {{ margin: 2px 0 0; font-size: 13px; color: #4B5563; }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .ctrl-btn {{
      min-height: 40px; padding: 0 14px; border-radius: 8px;
      border: 1px solid #CBD5E1; background: #FFFFFF; color: #1E293B;
      font-size: 13px; font-weight: 600; cursor: pointer;
    }}
    .ctrl-btn[aria-pressed="true"] {{ background: #111827; color: #FFFFFF; border-color: #111827; }}
    .grid {{
      max-width: 1480px; margin: 24px auto; padding: 0 20px 48px;
      display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 22px;
      align-items: start;
    }}
    .grid.mobile-mode {{ grid-template-columns: repeat(auto-fit, 390px); justify-content: center; }}
    .grid.focus-mode {{ grid-template-columns: minmax(320px, 840px); justify-content: center; }}
    .dir-wrap {{
      background: #FFFFFF; border: 1px solid #DDE2EA; border-radius: 14px;
      overflow: hidden; display: flex; flex-direction: column;
    }}
    .dir-wrap.hidden {{ display: none; }}
    .dir-meta {{ padding: 16px 18px 12px; border-bottom: 1px solid #EDF0F5; }}
    .dir-badge-row {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; }}
    .dir-letter {{
      background: #111827; color: #FFFFFF; font-size: 12px; font-weight: 700;
      padding: 3px 9px; border-radius: 999px;
    }}
    .dir-pill {{
      background: #F1F5F9; color: #334155; font-size: 11px; font-weight: 600;
      padding: 3px 8px; border-radius: 999px;
    }}
    .dir-title {{ margin: 0 0 4px; font-size: 18px; }}
    .dir-summary {{ margin: 0; font-size: 13px; color: #475569; }}
    .canvas-frame {{ border-top: 1px solid transparent; border-bottom: 1px solid transparent; }}
    .mock-nav {{
      display: flex; align-items: center; justify-content: space-between;
      padding: 12px 18px; font-size: 12px;
    }}
    .mock-nav-links {{ display: flex; align-items: center; gap: 12px; }}
    .mock-nav-btn {{ padding: 6px 11px; font-weight: 600; font-size: 12px; }}
    .mock-kicker {{ font-size: 11px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 8px; }}
    .mock-h1 {{ margin: 0 0 8px; font-size: 28px; line-height: 1.12; letter-spacing: -0.025em; }}
    .mock-sub {{ margin: 0 0 18px; font-size: 14px; max-width: 48ch; }}
    .mock-actions {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 20px; }}
    .mock-btn-primary, .mock-btn-sec {{
      min-height: 44px; padding: 0 18px; font-size: 14px; font-weight: 600; border: none; cursor: pointer;
    }}
    .mock-kpi-row {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 10px; }}
    .mock-kpi-label {{ font-size: 12px; margin-bottom: 2px; }}
    .mock-kpi-val {{ font-size: 22px; font-weight: 700; font-variant-numeric: tabular-nums; }}
    .mock-delta {{ font-size: 12px; font-weight: 600; padding: 3px 9px; white-space: nowrap; }}
    .mock-chart {{ width: 100%; height: auto; display: block; }}
    .dir-specs {{ padding: 14px 18px 18px; font-size: 13px; color: #334155; }}
    .swatches {{ display: flex; align-items: center; gap: 6px; flex-wrap: wrap; margin-bottom: 10px; }}
    .sw {{ width: 18px; height: 18px; border-radius: 50%; border: 1px solid rgba(0,0,0,0.18); display: inline-block; }}
    .spec-fonts {{ font-size: 12px; color: #475569; margin-left: 4px; }}
    .pros {{ margin: 0 0 8px; padding-left: 18px; }}
    .pros li {{ margin-bottom: 4px; }}
    .tradeoff {{ margin: 0; font-size: 12px; color: #475569; }}
  </style>
</head>
<body>
  <header class="topbar">
    <div>
      <h1>Comparer avant de construire — {esc(project)}</h1>
      <p>{esc(brief) if brief else "Choisissez une direction (A, B ou C) avant la génération de design-lock.json et du code."}</p>
    </div>
    <div class="controls">
      <button class="ctrl-btn" data-mode="all" aria-pressed="true">Côte à côte</button>
      <button class="ctrl-btn" data-mode="mobile" aria-pressed="false">Largeur mobile 390px</button>
      {"".join(f'<button class="ctrl-btn" data-focus="{chr(65+i)}" aria-pressed="false">Focus {chr(65+i)}</button>' for i in range(len(directions)))}
    </div>
  </header>
  <main class="grid" id="grid">
    {cards_html}
  </main>
  <script>
    const grid = document.getElementById('grid');
    const cards = Array.from(document.querySelectorAll('.dir-wrap'));
    const btns = Array.from(document.querySelectorAll('.ctrl-btn'));
    function resetButtons(active) {{
      btns.forEach(b => b.setAttribute('aria-pressed', b === active ? 'true' : 'false'));
    }}
    btns.forEach(btn => {{
      btn.addEventListener('click', () => {{
        resetButtons(btn);
        grid.classList.remove('mobile-mode', 'focus-mode');
        cards.forEach(c => c.classList.remove('hidden'));
        if (btn.dataset.mode === 'mobile') {{
          grid.classList.add('mobile-mode');
        }} else if (btn.dataset.focus) {{
          grid.classList.add('focus-mode');
          cards.forEach(c => {{
            if (c.dataset.dir !== btn.dataset.focus) c.classList.add('hidden');
          }});
        }}
      }});
    }});
  </script>
</body>
</html>
"""


EXAMPLE_SPEC = {
    "project": "Atelier Nord — Énergie",
    "brief": "Tableau de bord de suivi énergétique multi-sites (Desktop & Mobile).",
    "directions": [
        {
            "name": "Clarté Suisse (Fond clair, grille nette)",
            "archetype": "Swiss Precision",
            "rationale": "Maximise la lecture rapide en plein jour et l'impression de rapports.",
            "colors": {
                "bg_canvas": "#F6F7F9",
                "bg_surface": "#FFFFFF",
                "text_primary": "#111418",
                "text_secondary": "#4B5563",
                "accent_primary": "#1D4ED8",
                "accent_on_primary": "#FFFFFF",
                "border_subtle": "#DCE1E8",
            },
            "typography": {"display": "Manrope", "body": "Plus Jakarta Sans", "mono": "JetBrains Mono"},
            "geometry": {"card_radius_px": 8, "button_radius_px": 6, "density": "compact"},
            "sample": {
                "headline": "Consommation maîtrisée sur 14 sites",
                "subhead": "Identifiez les dérives horaires et comparez vos contrats sans bruit visuel.",
                "cta": "Exporter l'audit",
                "secondary_cta": "Filtrer les sites",
                "kpi_label": "Consommation 30 jours",
                "kpi_value": "412,8 MWh",
                "kpi_delta": "-6,2 % vs M-1",
            },
            "pros": ["Contraste > 17:1 idéal sur écrans lumineux et PDF", "Densité compacte adaptée aux analystes"],
            "tradeoff": "Plus austère ; moins différenciant sur une vitrine marketing.",
        },
        {
            "name": "Salle de Contrôle Sombre (Obsidian + Émeraude)",
            "archetype": "Obsidian Spatial",
            "rationale": "Met les courbes et alertes en avant pour un pilotage temps réel continu.",
            "colors": {
                "bg_canvas": "#0B0D12",
                "bg_surface": "#141821",
                "text_primary": "#F2F4F8",
                "text_secondary": "#A3ADBE",
                "accent_primary": "#34D399",
                "accent_on_primary": "#061B13",
                "border_subtle": "#242A38",
            },
            "typography": {"display": "Space Grotesk", "body": "Plus Jakarta Sans", "mono": "JetBrains Mono"},
            "geometry": {"card_radius_px": 14, "button_radius_px": 10, "density": "balanced"},
            "sample": {
                "headline": "Pilotage réseau en temps réel",
                "subhead": "Surveillez pics de charge, seuils tarifaires et alertes capteurs sur un seul écran.",
                "cta": "Voir les alertes",
                "secondary_cta": "Mode journalier",
                "kpi_label": "Puissance appelée",
                "kpi_value": "1 284 kW",
                "kpi_delta": "Stable · 98 % dispo",
            },
            "pros": ["Réduit l'éblouissement en usage prolongé", "Courbes et statuts immédiatement lisibles"],
            "tradeoff": "Moins lisible en extérieur sur smartphone au soleil.",
        },
        {
            "name": "Éditorial Papier Chaud (Serif + Terre cuite)",
            "archetype": "Warm Craft / Editorial",
            "rationale": "Positionnement humain et durable destiné aux dirigeants et rapports RSE.",
            "colors": {
                "bg_canvas": "#F7F3EC",
                "bg_surface": "#FFFDF9",
                "text_primary": "#1C1917",
                "text_secondary": "#575049",
                "accent_primary": "#A63A24",
                "accent_on_primary": "#FFFFFF",
                "border_subtle": "#E4DCCF",
            },
            "typography": {"display": "Georgia", "body": "Plus Jakarta Sans", "mono": "JetBrains Mono"},
            "geometry": {"card_radius_px": 16, "button_radius_px": 999, "density": "airy"},
            "sample": {
                "headline": "Votre trajectoire bas-carbone, lisible à chaque trimestre",
                "subhead": "Un bilan clair pour les équipes terrain comme pour le comité de direction.",
                "cta": "Lire le bilan Q3",
                "secondary_cta": "Comparer 2025",
                "kpi_label": "Émissions évitées",
                "kpi_value": "84,5 tCO₂e",
                "kpi_delta": "+19 % objectif",
            },
            "pros": ["Identité immédiatement mémorable, zéro look SaaS générique", "Lecture très confortable sur mobile"],
            "tradeoff": "Moins d'éléments visibles simultanément à l'écran (densité aérée).",
        },
    ],
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Design Max v2.5 — Compare-Before-Build Preview Generator")
    parser.add_argument("--spec", type=Path, help="Path to JSON spec defining 2 or 3 directions")
    parser.add_argument("--out", type=Path, default=Path("directions-preview.html"), help="Output HTML file")
    parser.add_argument("--init-example", type=Path, default=None, help="Write an example 3-direction JSON spec and exit")
    parser.add_argument("--screenshot", type=Path, default=None, help="Optional PNG screenshot via Playwright")
    args = parser.parse_args()

    if args.init_example:
        args.init_example.parent.mkdir(parents=True, exist_ok=True)
        args.init_example.write_text(json.dumps(EXAMPLE_SPEC, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[OK] Example 3-direction spec written to: {args.init_example}")
        return 0

    if not args.spec:
        print("[ERROR] Provide --spec <directions.json> or --init-example <directions.json>")
        return 2
    if not args.spec.exists():
        print(f"[ERROR] Spec file not found: {args.spec}")
        return 2

    spec = json.loads(args.spec.read_text(encoding="utf-8-sig"))
    directions = spec.get("directions", [])
    if not isinstance(directions, list) or not (2 <= len(directions) <= 3):
        print(f"[ERROR] Spec must define 2 or 3 distinct directions (found {len(directions) if isinstance(directions, list) else 0}).")
        return 1

    warnings = check_diversity(directions)
    for w in warnings:
        print(f"WARN  {w}")

    html_out = build_html(spec)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(html_out, encoding="utf-8")
    print(f"[OK] Preview written to: {args.out} ({len(directions)} directions)")

    if args.screenshot:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                page = browser.new_page(viewport={"width": 1440, "height": 900})
                page.goto(args.out.resolve().as_uri(), wait_until="networkidle")
                args.screenshot.parent.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(args.screenshot), full_page=True)
                browser.close()
            print(f"[OK] Screenshot saved to: {args.screenshot}")
        except ImportError:
            print("[WARN] Playwright not installed — skipped PNG screenshot. Open HTML directly in browser.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
