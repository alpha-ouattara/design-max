#!/usr/bin/env python3
"""Voir et contrôler une transition : planche d'images clés + audit motion.

Usage: python capture_motion.py page.html --click "[data-go=curtain]" [--click ...] [--out motion.png]
Sans --click : capture l'animation d'ouverture de la page.
Requiert: pip install playwright pillow && playwright install chromium
Sortie: 0 = OK, 1 = blocage, 2 = outil indisponible ou page inaccessible.
"""
import argparse
import io
import sys
from pathlib import Path

FRAMES = [0.0, 0.25, 0.5, 0.75, 1.0]
LIST = """() => document.getAnimations()
  .filter(a => Number.isFinite(a.effect.getComputedTiming().endTime))
  .map(a => {
    const skip = ['offset','computedOffset','easing','composite'];
    return { name: a.animationName || '', total: a.effect.getComputedTiming().endTime,
             props: [...new Set(a.effect.getKeyframes().flatMap(k => Object.keys(k)))].filter(p => !skip.includes(p)) };
  })"""
SEEK = """p => {
  const all = document.getAnimations().filter(a => Number.isFinite(a.effect.getComputedTiming().endTime));
  const end = Math.max(0, ...all.map(a => a.effect.getComputedTiming().endTime));
  all.forEach(a => { a.pause(); a.currentTime = Math.min(end * p, a.effect.getComputedTiming().endTime - 0.1); });
}"""
LAYOUT = {"width", "height", "top", "left", "right", "bottom", "margin", "padding",
          "marginTop", "marginLeft", "paddingTop", "paddingLeft", "fontSize"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page")
    ap.add_argument("--click", action="append", default=[])
    ap.add_argument("--out", default="motion.png")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=800)
    ap.add_argument("--timed", type=int, default=0, metavar="MS",
                    help="images en temps réel sur MS millisecondes (séquences enchaînées, ex. voile)")
    a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
        from PIL import Image, ImageDraw
    except ImportError as e:
        print(f"Indisponible: {e.name}. Dire à l'utilisateur que le motion n'a pas été vérifié.")
        return 2
    url = a.page if "://" in a.page else Path(a.page).resolve().as_uri()
    errors, warnings, rows = [], [], []

    with sync_playwright() as p:
        browser = p.chromium.launch()

        def open_page(**kw):
            page = browser.new_page(viewport={"width": a.width, "height": a.height}, **kw)
            page.on("pageerror", lambda e: errors.append(f"Erreur JS: {e}"))
            page.goto(url)
            return page

        for selector in a.click or [None]:
            page = open_page()
            if selector:
                page.wait_for_timeout(1500)
                page.click(selector)
            # deux images : laisser la View Transition créer ses pseudo-éléments
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            anims = page.evaluate(LIST)
            label = selector or "ouverture"
            if not anims:
                warnings.append(f"{label}: aucune animation détectée")
            for an in anims:
                if an["name"].startswith("-ua-"):
                    continue
                bad = LAYOUT & set(an["props"])
                if bad:
                    errors.append(f"{label}: anime la mise en page ({', '.join(sorted(bad))})")
                if an["total"] > 1600:
                    warnings.append(f"{label}: {an['total']:.0f}ms, trop long pour une interaction")
            shots = []
            for i, f in enumerate(FRAMES):
                if a.timed:
                    page.wait_for_timeout(a.timed / (len(FRAMES) - 1) if i else 0)
                else:
                    page.evaluate(SEEK, f)
                shots.append(Image.open(io.BytesIO(page.screenshot())).convert("RGB"))
            rows.append((label, shots))
            page.close()

            calm = open_page(reduced_motion="reduce")
            if selector:
                calm.wait_for_timeout(300)
                calm.click(selector)
            calm.wait_for_timeout(60)
            moving = [x for x in calm.evaluate(LIST) if x["total"] > 20 and {"transform", "translate", "scale", "clipPath"} & set(x["props"])]
            if moving:
                errors.append(f"{label}: {len(moving)} mouvement(s) malgré prefers-reduced-motion")
            calm.close()
        browser.close()

    w, h = 384, int(384 * a.height / a.width)
    sheet = Image.new("RGB", (w * len(FRAMES), (h + 24) * len(rows)), "white")
    draw = ImageDraw.Draw(sheet)
    for r, (label, shots) in enumerate(rows):
        draw.text((8, r * (h + 24) + 6), f"{label}   0 / 25 / 50 / 75 / 100 %", fill="black")
        for c, shot in enumerate(shots):
            sheet.paste(shot.resize((w, h)), (c * w, r * (h + 24) + 24))
    sheet.save(a.out)
    for line in dict.fromkeys(errors):
        print("FAIL ", line)
    for line in dict.fromkeys(warnings):
        print("WARN ", line)
    print(f"Planche: {a.out} — l'ouvrir et la regarder. {'BLOQUÉ' if errors else 'Aucun blocage automatique'}.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
