#!/usr/bin/env python3
"""Generate crisp annotated Good vs Bad visual reference PNGs for Design Max v2.5."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent.parent / "references" / "visuals"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_DIR = Path(r"C:\Windows\Fonts")


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        FONT_DIR / name,
        FONT_DIR / "segoeui.ttf",
        FONT_DIR / "arial.ttf",
    ]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


F_TITLE = load_font("segoeuib.ttf", 28)
F_SUB = load_font("segoeui.ttf", 16)
F_BADGE = load_font("segoeuib.ttf", 15)
F_H2 = load_font("segoeuib.ttf", 20)
F_SERIF_LG = load_font("georgiab.ttf", 30)
F_SANS_LG = load_font("segoeuib.ttf", 26)
F_SANS_MD = load_font("segoeuib.ttf", 17)
F_BODY = load_font("segoeui.ttf", 14)
F_SMALL = load_font("segoeui.ttf", 12)
F_TINY = load_font("segoeui.ttf", 9)
F_MICRO = load_font("segoeui.ttf", 7)
F_MONO_LG = load_font("consolab.ttf", 24)
F_MONO = load_font("consola.ttf", 13)
F_CALLOUT = load_font("segoeuib.ttf", 14)
F_NOTE = load_font("segoeui.ttf", 14)
F_NOTE_B = load_font("segoeuib.ttf", 14)

BG_PAGE = "#EEF2F6"
INK = "#0F172A"
MUTED = "#475569"
RED = "#DC2626"
RED_BG = "#FEF2F2"
RED_BD = "#FECACA"
GREEN = "#15803D"
GREEN_BG = "#F0FDF4"
GREEN_BD = "#BBF7D0"


def rrect(draw: ImageDraw.ImageDraw, box, radius: int, fill=None, outline=None, width: int = 1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def pin(draw: ImageDraw.ImageDraw, cx: int, cy: int, num: int, color: str):
    r = 14
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color, outline="#FFFFFF", width=2)
    draw.text((cx, cy), str(num), fill="#FFFFFF", font=F_CALLOUT, anchor="mm")


def create_plate(title: str, subtitle: str):
    img = Image.new("RGB", (1600, 960), BG_PAGE)
    draw = ImageDraw.Draw(img)
    # Header bar
    draw.rectangle((0, 0, 1600, 88), fill="#FFFFFF")
    draw.line((0, 88, 1600, 88), fill="#CBD5E1", width=1)
    draw.text((36, 20), title, fill=INK, font=F_TITLE)
    draw.text((36, 55), subtitle, fill=MUTED, font=F_SUB)

    # Two outer cards: Left (MAUVAIS), Right (BON)
    # Left card: x=36..782, y=112..928
    rrect(draw, (36, 112, 782, 928), 16, fill="#FFFFFF", outline=RED_BD, width=2)
    rrect(draw, (56, 130, 210, 162), 16, fill=RED_BG, outline=RED_BD, width=1)
    draw.text((133, 146), "MAUVAIS", fill=RED, font=F_BADGE, anchor="mm")
    draw.text((224, 136), "Défauts mesurables à bloquer", fill=INK, font=F_SANS_MD)

    # Right card: x=818..1564, y=112..928
    rrect(draw, (818, 112, 1564, 928), 16, fill="#FFFFFF", outline=GREEN_BD, width=2)
    rrect(draw, (838, 130, 968, 162), 16, fill=GREEN_BG, outline=GREEN_BD, width=1)
    draw.text((903, 146), "BON", fill=GREEN, font=F_BADGE, anchor="mm")
    draw.text((982, 136), "Critères vérifiables à viser", fill=INK, font=F_SANS_MD)
    return img, draw


def draw_legend(draw: ImageDraw.ImageDraw, x: int, y: int, items: list[tuple[int, str, str]], color: str):
    cur_y = y
    for num, head, detail in items:
        pin(draw, x + 14, cur_y + 12, num, color)
        draw.text((x + 36, cur_y + 1), head, fill=INK, font=F_NOTE_B)
        draw.text((x + 36, cur_y + 21), detail, fill=MUTED, font=F_NOTE)
        cur_y += 52


# ---------------------------------------------------------------------------
# 1. LANDING PAGE
# ---------------------------------------------------------------------------
def make_landing():
    img, draw = create_plate(
        "Référence 01 — Landing Page / Site Web (Bon vs Mauvais)",
        "Ne décrivez pas « calme » ou « premium » : comparez hiérarchie, contraste, nombre de CTA et respiration.",
    )

    # --- BAD MOCK (x=56..762, y=182..680) ---
    bx0, by0, bx1, by1 = 56, 182, 762, 680
    rrect(draw, (bx0, by0, bx1, by1), 12, fill="#0F172A", outline="#1E293B", width=1)
    # Fake violet glow
    draw.ellipse((230, 195, 590, 395), fill="#2E2564")
    # Nav
    draw.text((bx0 + 24, by0 + 18), "NexaFlow AI", fill="#E2E8F0", font=F_SANS_MD)
    for idx, lbl in enumerate(["Features", "Pricing", "Docs", "Blog", "Login"]):
        draw.text((bx0 + 360 + idx * 66, by0 + 21), lbl, fill="#64748B", font=F_SMALL)
    # AI-slop pill
    rrect(draw, (318, by0 + 62, 500, by0 + 88), 13, fill="#312E81", outline="#6366F1", width=1)
    draw.text((409, by0 + 75), "NEW • AI-Powered Next-Gen", fill="#C7D2FE", font=F_SMALL, anchor="mm")
    # Centered cramped headline
    draw.text((409, by0 + 118), "Revolutionize Your Workflow", fill="#FFFFFF", font=F_SANS_LG, anchor="mm")
    draw.text((409, by0 + 148), "With Seamless Smart Synergies", fill="#FFFFFF", font=F_SANS_LG, anchor="mm")
    # Low-contrast grey paragraph centered
    draw.text((409, by0 + 184), "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod", fill="#475569", font=F_SMALL, anchor="mm")
    draw.text((409, by0 + 202), "tempor incididunt ut labore et dolore magna aliqua ut enim ad minim.", fill="#475569", font=F_SMALL, anchor="mm")
    # 3 competing CTAs!
    rrect(draw, (176, by0 + 228, 326, by0 + 264), 8, fill="#6366F1")
    draw.text((251, by0 + 246), "Get Started", fill="#FFFFFF", font=F_BODY, anchor="mm")
    rrect(draw, (338, by0 + 228, 488, by0 + 264), 8, fill="#8B5CF6")
    draw.text((413, by0 + 246), "Book a Demo", fill="#FFFFFF", font=F_BODY, anchor="mm")
    rrect(draw, (500, by0 + 228, 642, by0 + 264), 8, fill="#3B82F6")
    draw.text((571, by0 + 246), "Watch Video", fill="#FFFFFF", font=F_BODY, anchor="mm")

    # 3 identical cards with pastel circles
    for i, t in enumerate(["Fast Speed", "Smart AI", "Cloud Scale"]):
        cx = bx0 + 22 + i * 226
        rrect(draw, (cx, by0 + 296, cx + 210, by0 + 472), 12, fill="#1E293B", outline="#334155", width=1)
        draw.ellipse((cx + 85, by0 + 316, cx + 125, by0 + 356), fill="#4F46E5")
        draw.text((cx + 105, by0 + 378), t, fill="#F8FAFC", font=F_SANS_MD, anchor="mm")
        draw.text((cx + 105, by0 + 408), "Unlock power with our", fill="#64748B", font=F_SMALL, anchor="mm")
        draw.text((cx + 105, by0 + 426), "cutting-edge AI tools.", fill="#64748B", font=F_SMALL, anchor="mm")

    # Pins on BAD
    pin(draw, 514, by0 + 74, 1, RED)
    pin(draw, 622, by0 + 190, 2, RED)
    pin(draw, 654, by0 + 246, 3, RED)
    pin(draw, 728, by0 + 340, 4, RED)

    draw_legend(draw, 56, 704, [
        (1, "Palette violet/slate par défaut + badge cliché", "Fond #0F172A + accent #6366F1 générique, slogan vide."),
        (2, "Texte centré faible contraste (2,7:1) + Lorem ipsum", "Sous-titre #475569 illisible sur fond sombre, bloque WCAG AA."),
        (3, "3 CTA primaires concurrents sur la même ligne", "Aucun point focal dominant : l'utilisateur hésite."),
        (4, "Soupe de 3 cartes identiques à ronds pastel", "Rythme monotone, zéro preuve produit concrète."),
    ], RED)

    # --- GOOD MOCK (x=838..1544, y=182..680) ---
    gx0, gy0, gx1, gy1 = 838, 182, 1544, 680
    rrect(draw, (gx0, gy0, gx1, gy1), 12, fill="#F7F4EF", outline="#DFD8CC", width=1)
    # Clean Nav
    draw.text((gx0 + 28, gy0 + 22), "Klara Audit", fill="#181512", font=F_SANS_MD)
    draw.text((gx0 + 390, gy0 + 25), "Méthode", fill="#575049", font=F_BODY)
    draw.text((gx0 + 472, gy0 + 25), "Tarifs", fill="#575049", font=F_BODY)
    rrect(draw, (gx0 + 540, gy0 + 16, gx0 + 676, gy0 + 48), 8, fill="#181512")
    draw.text((gx0 + 608, gy0 + 32), "Essai 14 jours", fill="#FFFFFF", font=F_SMALL, anchor="mm")
    draw.line((gx0 + 28, gy0 + 64, gx1 - 28, gy0 + 64), fill="#E4DDD2", width=1)

    # Left hero column (split 58/42)
    draw.text((gx0 + 28, gy0 + 96), "CONTRÔLE FACTURES FOURNISSEURS", fill="#A63A24", font=F_SMALL)
    draw.text((gx0 + 28, gy0 + 122), "Détectez les doublons", fill="#181512", font=F_SERIF_LG)
    draw.text((gx0 + 28, gy0 + 158), "avant le virement.", fill="#181512", font=F_SERIF_LG)
    draw.text((gx0 + 28, gy0 + 210), "Klara croise chaque facture PDF avec vos bons", fill="#4D463F", font=F_BODY)
    draw.text((gx0 + 28, gy0 + 232), "de commande et signale les écarts en 4 secondes.", fill="#4D463F", font=F_BODY)
    # Single primary CTA + discreet link
    rrect(draw, (gx0 + 28, gy0 + 276, gx0 + 216, gy0 + 322), 8, fill="#A63A24")
    draw.text((gx0 + 122, gy0 + 299), "Tester sur 10 factures", fill="#FFFFFF", font=F_BODY, anchor="mm")
    draw.text((gx0 + 236, gy0 + 290), "Voir un rapport →", fill="#181512", font=F_NOTE_B)

    # Concrete proof metric strip (bottom left, lots of breathing room)
    draw.line((gx0 + 28, gy0 + 372, gx0 + 390, gy0 + 372), fill="#E4DDD2", width=1)
    draw.text((gx0 + 28, gy0 + 390), "142 000 €", fill="#181512", font=F_MONO_LG)
    draw.text((gx0 + 28, gy0 + 422), "d'erreurs bloquées en moyenne / an", fill="#575049", font=F_SMALL)

    # Right focal product card
    rrect(draw, (gx0 + 416, gy0 + 96, gx1 - 28, gy0 + 446), 12, fill="#FFFFFF", outline="#E2DBD0", width=1)
    draw.text((gx0 + 436, gy0 + 116), "Alerte écart · Facture #8421", fill="#181512", font=F_NOTE_B)
    rrect(draw, (gx0 + 436, gy0 + 146, gx1 - 48, gy0 + 210), 8, fill="#FEF2F2", outline="#FECACA", width=1)
    draw.text((gx0 + 450, gy0 + 158), "Montant facturé : 14 820,00 €", fill="#991B1B", font=F_MONO)
    draw.text((gx0 + 450, gy0 + 180), "Bon de commande : 12 400,00 € (+19,5%)", fill="#7F1D1D", font=F_SMALL)
    draw.text((gx0 + 436, gy0 + 234), "Historique 6 mois", fill="#575049", font=F_SMALL)
    # Mini clean bars
    bars = [42, 56, 38, 64, 48, 92]
    for i, bh in enumerate(bars):
        bx = gx0 + 440 + i * 38
        fill = "#A63A24" if i == 5 else "#D6CEC2"
        rrect(draw, (bx, gy0 + 370 - bh, bx + 24, gy0 + 370), 4, fill=fill)
        draw.text((bx + 12, gy0 + 382), ["A", "M", "J", "J", "A", "S"][i], fill="#575049", font=F_SMALL, anchor="mm")
    draw.text((gx0 + 436, gy0 + 410), "Statut : Mise en attente automatique", fill="#15803D", font=F_SMALL)

    pin(draw, gx0 + 382, gy0 + 138, 1, GREEN)
    pin(draw, gx0 + 218, gy0 + 272, 2, GREEN)
    pin(draw, gx1 - 24, gy0 + 114, 3, GREEN)
    pin(draw, gx0 + 320, gy0 + 412, 4, GREEN)

    draw_legend(draw, 838, 704, [
        (1, "Hiérarchie franche (Display/Body = 2,8×) alignée à gauche", "Titre 2 lignes lisible en < 1,5 s, contraste 16,5:1."),
        (2, "1 seul CTA primaire (46px) + 1 lien secondaire discret", "Action principale évidente, contraste bouton 6,4:1."),
        (3, "1 preuve produit concrète au lieu de 3 cartes vides", "Vraie interface métier et données réelles chiffrées."),
        (4, "≥ 35 % d'espace libre & palette ancrée dans le sujet", "Papier chaud + 1 seul accent terre cuite, zéro bruit."),
    ], GREEN)

    img.save(OUT_DIR / "ref-landing-good-bad.png")


# ---------------------------------------------------------------------------
# 2. DASHBOARD & MOBILE SVG CHART
# ---------------------------------------------------------------------------
def make_dashboard_mobile():
    img, draw = create_plate(
        "Référence 02 — Dashboard & Graphique Mobile 390px (Bon vs Mauvais)",
        "Le code statique ne voit pas un SVG rétréci sur téléphone : vérifiez la taille rendue, les zones tactiles et les débordements.",
    )

    # --- BAD PHONE MOCK (centered in left card) ---
    px0, py0, px1, py1 = 196, 184, 590, 678
    rrect(draw, (px0, py0, px1, py1), 28, fill="#0B0E14", outline="#334155", width=3)
    draw.text((px0 + 20, py0 + 16), "9:41", fill="#94A3B8", font=F_SMALL)
    draw.text((px1 - 74, py0 + 16), "390 px", fill="#DC2626", font=F_SMALL)
    draw.text((px0 + 20, py0 + 44), "Dashboard Trésorerie", fill="#F8FAFC", font=F_SANS_MD)

    # Tiny cramped buttons (< 44px: 22px tall!)
    for i, lbl in enumerate(["7J", "30J", "90J", "1A", "Export", "Filtres"]):
        bx = px0 + 20 + i * 56
        rrect(draw, (bx, py0 + 76, bx + 50, py0 + 98), 4, fill="#1E293B", outline="#334155", width=1)
        draw.text((bx + 25, py0 + 87), lbl, fill="#CBD5E1", font=F_TINY, anchor="mm")

    # Overflowing KPI row protruding past right phone edge!
    rrect(draw, (px0 + 20, py0 + 114, px0 + 210, py0 + 186), 10, fill="#161C29", outline="#283247", width=1)
    draw.text((px0 + 32, py0 + 126), "SOLDE", fill="#64748B", font=F_TINY)
    draw.text((px0 + 32, py0 + 144), "1428600€", fill="#FFFFFF", font=F_SANS_MD)
    rrect(draw, (px0 + 220, py0 + 114, px1 + 38, py0 + 186), 10, fill="#161C29", outline=RED, width=2)
    draw.text((px0 + 232, py0 + 126), "FLUX NET (DÉBORDE ->)", fill="#F87171", font=F_TINY)
    draw.text((px0 + 232, py0 + 144), "+84200€", fill="#FFFFFF", font=F_SANS_MD)

    # Squashed wide desktop SVG chart -> 6px colliding labels!
    rrect(draw, (px0 + 20, py0 + 204, px1 - 20, py0 + 448), 10, fill="#131824", outline="#283247", width=1)
    draw.text((px0 + 32, py0 + 216), "Évolution 12 mois (viewBox 960x320 rétréci)", fill="#94A3B8", font=F_SMALL)
    # Grid + jagged lines
    for gy in range(py0 + 252, py0 + 392, 28):
        draw.line((px0 + 50, gy, px1 - 30, gy), fill="#1E293B", width=1)
        draw.text((px0 + 26, gy - 4), "1200k", fill="#64748B", font=F_MICRO)
    pts = [(px0 + 54 + i * 26, py0 + 360 - [10, 34, 28, 65, 52, 80, 74, 92, 60, 102, 88, 108][i]) for i in range(12)]
    draw.line(pts, fill="#6366F1", width=2)
    # Colliding micro X labels (7px overlapping!)
    months = ["Jan26", "Feb26", "Mar26", "Apr26", "May26", "Jun26", "Jul26", "Aug26", "Sep26", "Oct26", "Nov26", "Dec26"]
    for i, m in enumerate(months):
        draw.text((px0 + 48 + i * 24, py0 + 398), m, fill="#64748B", font=F_MICRO)
    # Cramped legend overlapping
    draw.text((px0 + 32, py0 + 422), "■ Entrées ■ Sorties ■ Prévision ■ Seuil min ■ Budget", fill="#64748B", font=F_MICRO)

    pin(draw, px0 + 356, py0 + 86, 1, RED)
    pin(draw, px1 + 26, py0 + 150, 2, RED)
    pin(draw, px0 + 190, py0 + 404, 3, RED)
    pin(draw, px0 + 188, py0 + 158, 4, RED)

    draw_legend(draw, 56, 704, [
        (1, "Zones tactiles de 22px (< 44px mobile)", "Impossible à toucher sans erreur au pouce."),
        (2, "Débordement horizontal (+38px hors écran)", "Scroll horizontal parasite non vu par un lint CSS."),
        (3, "Textes SVG rendus à 6px et chevauchés", "Un viewBox 960px rétréci à 350px détruit les axes."),
        (4, "KPI brut sans espace, sans période ni delta", "« 1428600€ » sans contexte ni tabular-nums."),
    ], RED)

    # --- GOOD PHONE MOCK (centered in right card) ---
    qx0, qy0, qx1, qy1 = 978, 184, 1372, 678
    rrect(draw, (qx0, qy0, qx1, qy1), 28, fill="#0B0D12", outline="#334155", width=3)
    draw.text((qx0 + 20, qy0 + 16), "9:41", fill="#A3ADBE", font=F_SMALL)
    draw.text((qx1 - 74, qy0 + 16), "390 px", fill="#34D399", font=F_SMALL)
    draw.text((qx0 + 20, qy0 + 44), "Trésorerie", fill="#F2F4F8", font=F_SANS_MD)

    # Proper 44px touch segmented control
    seg_w = (qx1 - qx0 - 40) // 3
    for i, lbl in enumerate(["30 jours", "90 jours", "1 an"]):
        sx = qx0 + 20 + i * seg_w
        active = i == 1
        rrect(draw, (sx, qy0 + 76, sx + seg_w - 6, qy0 + 120), 10, fill="#34D399" if active else "#161B26", outline="#283142", width=1)
        draw.text((sx + (seg_w - 6) // 2, qy0 + 98), lbl, fill="#061B13" if active else "#E2E8F0", font=F_BODY, anchor="mm")

    # Stacked full-width KPI card (0 overflow, tabular, delta + period)
    rrect(draw, (qx0 + 20, qy0 + 136, qx1 - 20, qy0 + 226), 12, fill="#141821", outline="#262E3E", width=1)
    draw.text((qx0 + 36, qy0 + 150), "Position nette · 90 jours", fill="#A3ADBE", font=F_SMALL)
    draw.text((qx0 + 36, qy0 + 172), "1 428 600 €", fill="#F2F4F8", font=F_MONO_LG)
    rrect(draw, (qx1 - 128, qy0 + 172, qx1 - 34, qy0 + 200), 14, fill="#0C2E22", outline="#1F6F52", width=1)
    draw.text((qx1 - 81, qy0 + 186), "+8,4 %", fill="#34D399", font=F_SMALL, anchor="mm")

    # Responsive Mobile SVG chart with 12px legible ticks & direct label
    rrect(draw, (qx0 + 20, qy0 + 242, qx1 - 20, qy0 + 462), 12, fill="#141821", outline="#262E3E", width=1)
    draw.text((qx0 + 36, qy0 + 256), "Trésorerie (k€)", fill="#F2F4F8", font=F_NOTE_B)
    draw.text((qx1 - 110, qy0 + 258), "Actuel : 1 429k", fill="#34D399", font=F_SMALL)
    for idx, val in enumerate(["1 500", "1 200", "900"]):
        gy = qy0 + 298 + idx * 54
        draw.line((qx0 + 78, gy, qx1 - 36, gy), fill="#232A38", width=1)
        draw.text((qx0 + 34, gy - 7), val, fill="#A3ADBE", font=F_SMALL)
    gpts = [(qx0 + 84, qy0 + 392), (qx0 + 148, qy0 + 368), (qx0 + 216, qy0 + 342), (qx0 + 278, qy0 + 318), (qx0 + 332, qy0 + 298)]
    draw.line(gpts, fill="#34D399", width=3)
    draw.ellipse((qx0 + 327, qy0 + 293, qx0 + 337, qy0 + 303), fill="#34D399")
    for xlbl, txt in [(qx0 + 84, "Jan"), (qx0 + 168, "Mar"), (qx0 + 252, "Mai"), (qx0 + 324, "Jul")]:
        draw.text((xlbl, qy0 + 432), txt, fill="#A3ADBE", font=F_SMALL, anchor="mm")

    pin(draw, qx1 - 12, qy0 + 98, 1, GREEN)
    pin(draw, qx1 - 12, qy0 + 156, 2, GREEN)
    pin(draw, qx0 + 210, qy0 + 432, 3, GREEN)
    pin(draw, qx0 + 226, qy0 + 188, 4, GREEN)

    draw_legend(draw, 838, 704, [
        (1, "Cibles tactiles 44px de hauteur, bien espacées", "Mesuré par audit_render.py sur viewport 390×844."),
        (2, "0px de débordement horizontal", "Cartes empilées en 1 colonne propre sous 480px."),
        (3, "Labels SVG rendus à 12px réels, 4 graduations espacées", "ViewBox adapté mobile : 0 collision, contraste > 7:1."),
        (4, "Chiffres tabulaires + période + variation explicite", "Lecture immédiate sans ouvrir de légende complexe."),
    ], GREEN)

    img.save(OUT_DIR / "ref-dashboard-mobile-good-bad.png")


# ---------------------------------------------------------------------------
# 3. PRESENTATION SLIDE (16:9)
# ---------------------------------------------------------------------------
def make_deck():
    img, draw = create_plate(
        "Référence 03 — Slide PowerPoint / Pitch Deck 16:9 (Bon vs Mauvais)",
        "1 idée par slide, Action Title factuel, ≤ 50 mots, zéro chevauchement vérifié par audit_pptx.py.",
    )

    # --- BAD SLIDE (16:9 inside left card) ---
    bx0, by0, bx1, by1 = 56, 206, 762, 603
    rrect(draw, (bx0, by0, bx1, by1), 8, fill="#FFFFFF", outline="#CBD5E1", width=2)
    draw.rectangle((bx0, by0, bx1, by0 + 42), fill="#1E3A8A")
    draw.text((bx0 + 14, by0 + 12), "Résultats Financiers Q3 2026", fill="#FFFFFF", font=F_SANS_MD)
    bullets = [
        "• Notre chiffre d'affaires a fortement augmenté ce trimestre grâce à l'équipe.",
        "• Les clients grands comptes ont renouvelé leurs licences annuelles avec hausse.",
        "• Le taux de churn est en baisse continue sur tous les segments commerciaux.",
        "• Nous avons lancé trois nouvelles fonctionnalités demandées par le marché.",
        "• Les coûts d'acquisition restent maîtrisés malgré le recrutement de 4 AE.",
        "• L'expansion net dollar retention dépasse désormais largement notre objectif.",
        "• La trésorerie permet d'envisager sereinement l'ouverture du bureau Europe.",
        "• Prochaines étapes : finaliser la roadmap Q4 et préparer la levée Série A.",
        "• Remarque : tous les chiffres incluent les revenus récurrents annuels nets.",
    ]
    for i, line in enumerate(bullets):
        draw.text((bx0 + 14, by0 + 54 + i * 26), line, fill="#334155", font=F_SMALL)
    # Overlapping chart box colliding with bullets!
    rrect(draw, (bx0 + 430, by0 + 170, bx1 - 6, by1 - 8), 4, fill="#F1F5F9", outline=RED, width=2)
    draw.text((bx0 + 444, by0 + 182), "Croissance (chevauche le texte!)", fill=RED, font=F_SMALL)
    for i, h in enumerate([40, 58, 72, 95, 118]):
        draw.rectangle((bx0 + 455 + i * 44, by1 - 36 - h, bx0 + 485 + i * 44, by1 - 36), fill="#64748B")

    pin(draw, bx0 + 290, by0 + 24, 1, RED)
    pin(draw, bx0 + 412, by0 + 152, 2, RED)
    pin(draw, bx0 + 438, by0 + 230, 3, RED)
    pin(draw, bx1 - 18, by0 + 58, 4, RED)

    draw_legend(draw, 56, 650, [
        (1, "Titre descriptif vide (« Résultats Q3 »)", "Le lecteur ne connaît pas la conclusion avant de tout lire."),
        (2, "Mur de 115 mots en 9 puces serrées", "Illisible en salle : bloqué par audit_pptx.py (> 110 mots)."),
        (3, "Boîte graphique qui chevauche le texte", "Collision AABB bloquante détectée automatiquement."),
        (4, "Marges quasi nulles, aucune respiration", "Tout colle aux bords, aucun point focal dominant."),
    ], RED)

    # --- GOOD SLIDE (16:9 inside right card) ---
    gx0, gy0, gx1, gy1 = 838, 206, 1544, 603
    rrect(draw, (gx0, gy0, gx1, gy1), 8, fill="#FAFBFC", outline="#CBD5E1", width=2)
    # Generous margins (38px ~ 0.7")
    draw.text((gx0 + 38, gy0 + 26), "T3 2026 · RÉTENTION & EXPANSION", fill="#0D7A72", font=F_SMALL)
    draw.text((gx0 + 38, gy0 + 48), "La rétention nette atteint 124 %, portée par", fill="#0F223D", font=F_H2)
    draw.text((gx0 + 38, gy0 + 74), "l'expansion des comptes Enterprise.", fill="#0F223D", font=F_H2)
    draw.line((gx0 + 38, gy0 + 108, gx1 - 38, gy0 + 108), fill="#E2E8F0", width=1)

    # Left: clean bar chart
    draw.text((gx0 + 38, gy0 + 126), "Net Dollar Retention (%)", fill="#475569", font=F_SMALL)
    vals = [("T4", 104), ("T1", 109), ("T2", 116), ("T3", 124)]
    for i, (q, v) in enumerate(vals):
        bx = gx0 + 50 + i * 86
        bh = int((v - 80) * 3.4)
        col = "#0D7A72" if i == 3 else "#CBD5E1"
        rrect(draw, (bx, gy0 + 324 - bh, bx + 54, gy0 + 324), 6, fill=col)
        draw.text((bx + 27, gy0 + 308 - bh), f"{v}%", fill="#0F223D" if i == 3 else "#475569", font=F_NOTE_B, anchor="mm")
        draw.text((bx + 27, gy0 + 340), q, fill="#475569", font=F_SMALL, anchor="mm")

    # Right: 3 clean KPI callouts with left rule
    kpis = [
        ("124 %", "Rétention nette T3 (+8 pts vs T2)"),
        ("38 %", "Part des revenus issus de l'expansion"),
        ("14 mois", "Payback CAC maintenu sous objectif"),
    ]
    for i, (num, desc) in enumerate(kpis):
        ky = gy0 + 132 + i * 74
        draw.rectangle((gx0 + 428, ky, gx0 + 432, ky + 54), fill="#0D7A72" if i == 0 else "#CBD5E1")
        draw.text((gx0 + 446, ky), num, fill="#0F223D", font=F_MONO_LG)
        draw.text((gx0 + 446, ky + 32), desc, fill="#475569", font=F_SMALL)

    pin(draw, gx0 + 532, gy0 + 62, 1, GREEN)
    pin(draw, gx0 + 382, gy0 + 224, 2, GREEN)
    pin(draw, gx1 - 28, gy0 + 162, 3, GREEN)
    pin(draw, gx0 + 38, gy0 + 365, 4, GREEN)

    draw_legend(draw, 838, 650, [
        (1, "Action Title qui énonce la conclusion chiffrée", "Compréhensible en 2 secondes sans lire le reste."),
        (2, "1 graphique annoté avec 1 seule barre d'accent", "La valeur 124 % est lisible directement, zéro légende inutile."),
        (3, "38 mots au total, 3 chiffres-clés structurés", "Zéro puce fleuve, 0 collision entre zones de texte."),
        (4, "Marges généreuses (0,7\") et ~40 % de blanc", "Respiration constante, contraste > 12:1."),
    ], GREEN)

    img.save(OUT_DIR / "ref-deck-slide-good-bad.png")


# ---------------------------------------------------------------------------
# 4. EXECUTIVE DOCUMENT / PDF REPORT
# ---------------------------------------------------------------------------
def make_document():
    img, draw = create_plate(
        "Référence 04 — Rapport PDF / Document Exécutif (Bon vs Mauvais)",
        "Largeur de lecture ≤ 65 caractères, résumé exécutif isolé, tableaux alignés à droite en chiffres tabulaires.",
    )

    # --- BAD DOC ---
    bx0, by0, bx1, by1 = 104, 184, 714, 676
    rrect(draw, (bx0, by0, bx1, by1), 4, fill="#FFFFFF", outline="#CBD5E1", width=2)
    draw.text((bx0 + 16, by0 + 18), "Rapport trimestriel d'activité opérationnelle Q3", fill="#1E293B", font=F_SANS_MD)
    dense = [
        "Au cours du troisième trimestre 2026 l'ensemble des entités opérationnelles ont enregistré une évolution",
        "notable de leurs indicateurs de performance globale dans un contexte macroéconomique exigeant qui",
        "nécessite une vigilance accrue sur les marges brutes et le pilotage des stocks régionaux sur douze mois.",
        "Par ailleurs les dépenses d'infrastructure ont augmenté suite au déploiement des nouveaux capteurs",
        "industriels sur les sites de Lyon, Lille et Nantes sans impact négatif sur la disponibilité moyenne.",
    ]
    for i, line in enumerate(dense):
        draw.text((bx0 + 16, by0 + 50 + i * 18), line, fill="#334155", font=F_SMALL)
    draw.text((bx0 + 16, by0 + 152), "2. Détail financier par région", fill="#1E293B", font=F_NOTE_B)
    # Ugly dark zebra table with centered unaligned numbers
    headers = ["Région", "CA", "Marge", "Delta", "Statut"]
    draw.rectangle((bx0 + 16, by0 + 178, bx1 - 16, by0 + 204), fill="#1E293B")
    for i, h in enumerate(headers):
        draw.text((bx0 + 28 + i * 114, by0 + 185), h, fill="#FFFFFF", font=F_SMALL)
    rows = [
        ["Nord", "1240500€", "18.4%", "+4%", "OK"],
        ["Ouest", "89400€", "14.2%", "-2%", "A voir"],
        ["Sud-Est", "2104300€", "21.0%", "+11%", "OK"],
        ["Est", "0", "N/A", "0", ""],
    ]
    for r, row in enumerate(rows):
        ry = by0 + 204 + r * 30
        draw.rectangle((bx0 + 16, ry, bx1 - 16, ry + 30), fill="#CBD5E1" if r % 2 == 1 else "#FFFFFF")
        for c, val in enumerate(row):
            draw.text((bx0 + 28 + c * 114, ry + 8), val, fill="#0F172A", font=F_SMALL)
    for i in range(6):
        draw.text((bx0 + 16, by0 + 344 + i * 18), "Texte continu sur toute la largeur de la page rendant le retour à la ligne pénible à suivre...", fill="#475569", font=F_SMALL)

    pin(draw, bx0 + 448, by0 + 28, 1, RED)
    pin(draw, bx1 - 24, by0 + 82, 2, RED)
    pin(draw, bx0 + 222, by0 + 250, 3, RED)
    pin(draw, bx0 + 308, by0 + 310, 4, RED)

    draw_legend(draw, 56, 704, [
        (1, "Hiérarchie plate (titre à peine plus grand que le corps)", "Aucun point d'entrée : le document ressemble à un bloc brut."),
        (2, "Lignes de 105+ caractères bord à bord", "Fatigue oculaire immédiate, marges insuffisantes."),
        (3, "Zebra striping lourd + chiffres non alignés", "« 1240500€ » et « 89400€ » impossibles à comparer."),
        (4, "Cellules vides incohérentes (« 0 », « N/A », vide)", "Aucune convention claire ni synthèse exécutive."),
    ], RED)

    # --- GOOD DOC ---
    gx0, gy0, gx1, gy1 = 886, 184, 1496, 676
    rrect(draw, (gx0, gy0, gx1, gy1), 4, fill="#FFFFFF", outline="#CBD5E1", width=2)
    # Clean page margins (44px)
    draw.text((gx0 + 44, gy0 + 26), "RAPPORT FINANCIER · T3 2026", fill="#1D4ED8", font=F_SMALL)
    draw.text((gx0 + 44, gy0 + 48), "Performance Régionale", fill="#0F172A", font=F_SANS_LG)
    draw.line((gx0 + 44, gy0 + 86, gx1 - 44, gy0 + 86), fill="#E2E8F0", width=1)

    # Executive takeaway box with left accent bar
    rrect(draw, (gx0 + 44, gy0 + 104, gx1 - 44, gy0 + 172), 6, fill="#F8FAFC", outline="#E2E8F0", width=1)
    draw.rectangle((gx0 + 44, gy0 + 104, gx0 + 49, gy0 + 172), fill="#1D4ED8")
    draw.text((gx0 + 64, gy0 + 114), "À retenir", fill="#0F172A", font=F_NOTE_B)
    draw.text((gx0 + 64, gy0 + 136), "Le chiffre d'affaires progresse de +9,2 % (3,43 M€) avec une marge", fill="#334155", font=F_SMALL)
    draw.text((gx0 + 64, gy0 + 153), "en hausse de 1,4 pt, tirée par la région Sud-Est.", fill="#334155", font=F_SMALL)

    # Comfortable 62ch paragraph
    draw.text((gx0 + 44, gy0 + 194), "Les trois régions actives dépassent leur plan annuel. L'ouverture", fill="#334155", font=F_BODY)
    draw.text((gx0 + 44, gy0 + 216), "du site Est est planifiée au T4 ; les données restent donc neutres.", fill="#334155", font=F_BODY)

    # Clean hairline table with right-aligned tabular numbers & '--' empty cells
    draw.text((gx0 + 44, gy0 + 262), "Détail par région (en €)", fill="#0F172A", font=F_NOTE_B)
    ty = gy0 + 290
    draw.line((gx0 + 44, ty + 24, gx1 - 44, ty + 24), fill="#0F172A", width=2)
    draw.text((gx0 + 44, ty + 4), "Région", fill="#475569", font=F_SMALL)
    draw.text((gx0 + 310, ty + 4), "Chiffre d'affaires", fill="#475569", font=F_SMALL, anchor="ra")
    draw.text((gx0 + 410, ty + 4), "Marge", fill="#475569", font=F_SMALL, anchor="ra")
    draw.text((gx1 - 44, ty + 4), "Variation", fill="#475569", font=F_SMALL, anchor="ra")

    grows = [
        ("Sud-Est", "2 104 300 €", "21,0 %", "+11,0 %", "#15803D"),
        ("Nord", "1 240 500 €", "18,4 %", "+4,0 %", "#15803D"),
        ("Ouest", "89 400 €", "14,2 %", "-2,0 %", "#B91C1C"),
        ("Est (T4)", "--", "--", "--", "#64748B"),
    ]
    for r, (reg, ca, mg, dlt, dcol) in enumerate(grows):
        ry = ty + 34 + r * 36
        draw.text((gx0 + 44, ry), reg, fill="#0F172A", font=F_BODY)
        draw.text((gx0 + 310, ry), ca, fill="#0F172A", font=F_MONO, anchor="ra")
        draw.text((gx0 + 410, ry), mg, fill="#0F172A", font=F_MONO, anchor="ra")
        draw.text((gx1 - 44, ry), dlt, fill=dcol, font=F_MONO, anchor="ra")
        draw.line((gx0 + 44, ry + 26, gx1 - 44, ry + 26), fill="#E2E8F0", width=1)

    pin(draw, gx0 + 368, gy0 + 58, 1, GREEN)
    pin(draw, gx1 - 36, gy0 + 136, 2, GREEN)
    pin(draw, gx0 + 340, gy0 + 344, 3, GREEN)
    pin(draw, gx0 + 444, gy0 + 434, 4, GREEN)

    draw_legend(draw, 838, 704, [
        (1, "Échelle typographique nette + marges généreuses", "Titre clair, hiérarchie scannable en < 2 secondes."),
        (2, "Encadré « À retenir » en tête de page", "La décision clé est lisible avant le tableau détaillé."),
        (3, "Tableau hairline : chiffres tabulaires alignés à droite", "Comparaison verticale immédiate, zéro zebra striping lourd."),
        (4, "Cellules sans donnée normalisées par « -- »", "Convention uniforme, jamais de « N/A » ou de case ambiguë."),
    ], GREEN)

    img.save(OUT_DIR / "ref-document-good-bad.png")


if __name__ == "__main__":
    make_landing()
    make_dashboard_mobile()
    make_deck()
    make_document()
    print(f"[OK] Generated 4 annotated reference PNGs in {OUT_DIR}")
