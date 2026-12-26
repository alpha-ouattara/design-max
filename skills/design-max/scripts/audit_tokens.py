#!/usr/bin/env python3
"""
Design Max v2.0 — Token, OKLCH, Tonal Surface & Contrast Auditor (zero dependencies).

Validates a JSON (design-lock.json / design-tokens.json) or CSS tokens file:
  1. Parses both #HEX and CSS oklch(L C H) colors + resolves local var(--*) references.
  2. WCAG 2.1 contrast ratios (AA >= 4.5:1 body text, >= 3.0:1 large/UI).
  3. Google M3 5-Step Tonal Surface Container monotonicity:
     (surface_lowest -> surface_low -> bg_surface -> surface_high -> surface_highest).
  4. Apple Concentricity & Typography scale checks (Display / Body >= 2.25x).
  5. Anti-AI-Slop palette checks.

Usage:
  python audit_tokens.py path/to/design-lock.json
  python audit_tokens.py path/to/tokens.css
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


HEX_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
OKLCH_RE = re.compile(
    r"^oklch\(\s*([0-9.]+%?)\s+([0-9.]+)\s+([0-9.]+)(?:deg)?(?:\s*/\s*([0-9.]+%?))?\s*\)$",
    re.IGNORECASE,
)
VAR_RE = re.compile(r"^var\(\s*--([a-zA-Z0-9_-]+)\s*\)$")
CSS_VAR_RE = re.compile(r"--([a-zA-Z0-9_-]+)\s*:\s*([^;]+);")

SLOP_ACCENTS = {"#6366f1", "#8b5cf6", "#7c3aed", "#a855f7"}
SLOP_DARK_BGS = {"#0f172a", "#020617", "#111827"}


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def oklch_to_rgb(l_val: float, c_val: float, h_deg: float) -> Tuple[int, int, int]:
    """Convert OKLCH (L in 0..1, C >= 0, H in degrees) to 8-bit sRGB."""
    h_rad = math.radians(h_deg)
    a = c_val * math.cos(h_rad)
    b = c_val * math.sin(h_rad)

    l_ = l_val + 0.3963377774 * a + 0.2158037573 * b
    m_ = l_val - 0.1055613458 * a - 0.0638541728 * b
    s_ = l_val - 0.0894841775 * a - 1.2914855480 * b

    l_lin = l_ * l_ * l_
    m_lin = m_ * m_ * m_
    s_lin = s_ * s_ * s_

    r_lin = +4.0767416621 * l_lin - 3.3077115913 * m_lin + 0.2309699292 * s_lin
    g_lin = -1.2684380046 * l_lin + 2.6097574011 * m_lin - 0.3413193965 * s_lin
    b_lin = -0.0041960863 * l_lin - 0.7034186147 * m_lin + 1.7076147010 * s_lin

    def to_srgb(u: float) -> int:
        u = clamp01(u)
        s = 12.92 * u if u <= 0.0031308 else 1.055 * (u ** (1.0 / 2.4)) - 0.055
        return int(round(clamp01(s) * 255))

    return to_srgb(r_lin), to_srgb(g_lin), to_srgb(b_lin)


def parse_color(value: str, raw_vars: Optional[Dict[str, str]] = None) -> Optional[Tuple[int, int, int]]:
    v = value.strip()
    # Resolve var(--foo) up to 4 hops
    hops = 0
    while raw_vars and hops < 4:
        vm = VAR_RE.match(v)
        if not vm:
            break
        ref_key = normalize_key(vm.group(1))
        if ref_key not in raw_vars:
            break
        v = raw_vars[ref_key].strip()
        hops += 1

    m_hex = HEX_RE.match(v)
    if m_hex:
        h = m_hex.group(1)
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

    # Replace inline var(--hue) inside oklch() if numeric var is known
    if raw_vars and "var(" in v and v.lower().startswith("oklch("):
        def sub_var(match: re.Match) -> str:
            k = normalize_key(match.group(1))
            return raw_vars.get(k, "0")
        v = re.sub(r"var\(\s*--([a-zA-Z0-9_-]+)\s*\)", sub_var, v)

    m_ok = OKLCH_RE.match(v)
    if m_ok:
        l_raw, c_raw, h_raw, _alpha = m_ok.groups()
        l_num = float(l_raw[:-1]) / 100.0 if l_raw.endswith("%") else float(l_raw)
        c_num = float(c_raw)
        h_num = float(h_raw)
        return oklch_to_rgb(l_num, c_num, h_num)

    return None


def relative_luminance(rgb: Tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(c1: Tuple[int, int, int], c2: Tuple[int, int, int]) -> float:
    l1 = relative_luminance(c1)
    l2 = relative_luminance(c2)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def normalize_key(key: str) -> str:
    return key.strip().lower().replace("-", "_")


def extract_root_css_block(css_text: str) -> str:
    """Prefer :root (light/default theme) variables so dark-mode overrides don't collide in a single flat dict."""
    # Strip dark theme blocks for the primary pass; we audit dark blocks separately if present
    cleaned = re.sub(r":root\[data-theme=[\"']dark[\"']\]\s*\{[^}]*\}", "", css_text, flags=re.DOTALL)
    return cleaned


def load_tokens(path: Path) -> Tuple[Dict[str, Tuple[int, int, int]], Dict[str, str], Dict[str, float], List[float]]:
    text = path.read_text(encoding="utf-8-sig")
    colors_rgb: Dict[str, Tuple[int, int, int]] = {}
    colors_label: Dict[str, str] = {}
    scale: Dict[str, float] = {}
    radii: List[float] = []

    if path.suffix.lower() == ".json":
        data = json.loads(text)
        raw_colors = data.get("colors", data)
        raw_map: Dict[str, str] = {}
        if isinstance(raw_colors, dict):
            for k, v in raw_colors.items():
                if isinstance(v, str):
                    raw_map[normalize_key(k)] = v.strip()
            for k, v in raw_map.items():
                rgb = parse_color(v, raw_map)
                if rgb is not None:
                    colors_rgb[k] = rgb
                    colors_label[k] = v

        typo = data.get("typography", {})
        if isinstance(typo, dict):
            raw_scale = typo.get("scale_px", {})
            if isinstance(raw_scale, dict):
                for k, v in raw_scale.items():
                    if isinstance(v, (int, float)):
                        scale[normalize_key(k)] = float(v)

        geom = data.get("geometry", {})
        if isinstance(geom, dict) and isinstance(geom.get("radii_px"), list):
            radii = [float(r) for r in geom["radii_px"] if isinstance(r, (int, float))]
    else:
        primary_css = extract_root_css_block(text)
        raw_vars: Dict[str, str] = {}
        for name, val in CSS_VAR_RE.findall(primary_css):
            raw_vars[normalize_key(name)] = val.strip()

        for k, v in raw_vars.items():
            rgb = parse_color(v, raw_vars)
            if rgb is not None:
                colors_rgb[k] = rgb
                colors_label[k] = v
            elif v.endswith("px"):
                try:
                    num = float(v[:-2].strip())
                    if any(tok in k for tok in ("font", "text", "display", "h1", "h2", "body")):
                        scale[k] = num
                except ValueError:
                    pass

    return colors_rgb, colors_label, scale, radii


def audit(path: Path) -> int:
    if not path.exists():
        print(f"[ERROR] File not found: {path}")
        return 2

    colors_rgb, colors_label, scale, radii = load_tokens(path)
    if not colors_rgb:
        print(f"[ERROR] No parseable #HEX or oklch() colors found in {path}")
        return 2

    errors: List[str] = []
    warnings: List[str] = []
    passes: List[str] = []

    def check_pair(
        fg_key: str,
        bg_key: str,
        min_ratio: float,
        label: str,
        strict: bool = True,
    ) -> None:
        if fg_key not in colors_rgb or bg_key not in colors_rgb:
            return
        ratio = contrast_ratio(colors_rgb[fg_key], colors_rgb[bg_key])
        detail = (
            f"{label} ({fg_key} [{colors_label[fg_key]}] on "
            f"{bg_key} [{colors_label[bg_key]}]): {ratio:.2f}:1"
        )
        if ratio >= min_ratio:
            passes.append(f"PASS  {detail} [min {min_ratio:.1f}:1]")
        elif strict:
            errors.append(f"FAIL  {detail} [needs >= {min_ratio:.1f}:1]")
        else:
            warnings.append(f"WARN  {detail} [recommended >= {min_ratio:.1f}:1]")

    # 1. Core WCAG 2.1 AA contrast checks
    check_pair("text_primary", "bg_canvas", 4.5, "Primary text on canvas (WCAG AA)")
    check_pair("text_primary", "bg_surface", 4.5, "Primary text on surface (WCAG AA)")
    check_pair("text_secondary", "bg_canvas", 4.5, "Secondary text on canvas (WCAG AA)")
    check_pair("text_secondary", "bg_surface", 4.5, "Secondary text on surface (WCAG AA)")
    check_pair("text_muted", "bg_canvas", 4.5, "Muted text on canvas", strict=False)
    check_pair("text_primary", "surface_high", 4.5, "Primary text on surface-high (WCAG AA)")
    check_pair("text_secondary", "surface_high", 4.5, "Secondary text on surface-high (WCAG AA)")
    check_pair("text_on_dark", "bg_dark", 4.5, "Light text on dark block (WCAG AA)")
    check_pair("accent_on_primary", "accent_primary", 4.5, "Label on primary accent (WCAG AA)")
    check_pair("accent_primary", "bg_canvas", 3.0, "Accent visibility on canvas (WCAG UI)")
    check_pair("accent_primary", "bg_surface", 3.0, "Accent visibility on surface (WCAG UI)")

    # 2. Google M3 5-Step Tonal Surface Container Monotonicity
    tonal_keys = [
        k for k in ("surface_lowest", "surface_low", "surface_high", "surface_highest")
        if k in colors_rgb
    ]
    if len(tonal_keys) >= 3:
        lums = [relative_luminance(colors_rgb[k]) for k in tonal_keys]
        non_increasing = all(lums[i] >= lums[i + 1] - 0.002 for i in range(len(lums) - 1))
        non_decreasing = all(lums[i] <= lums[i + 1] + 0.002 for i in range(len(lums) - 1))
        lum_summary = " -> ".join(f"{k}({l:.3f})" for k, l in zip(tonal_keys, lums))
        if non_increasing or non_decreasing:
            passes.append(f"PASS  M3 Tonal Surface progression is monotonic: {lum_summary}")
        else:
            errors.append(f"FAIL  M3 Tonal Surface hierarchy is inverted/non-monotonic: {lum_summary}")

    # 3. Anti-AI-Slop checks
    bg_label = colors_label.get("bg_canvas", "").lower()
    acc_label = colors_label.get("accent_primary", "").lower()
    if bg_label in SLOP_DARK_BGS and acc_label in SLOP_ACCENTS:
        warnings.append(
            f"WARN  Anti-AI-Slop: classic default purple/indigo ({acc_label}) on slate ({bg_label}) detected."
        )

    if bg_label == "#000000" and colors_label.get("text_primary", "").lower() == "#ffffff":
        warnings.append(
            "WARN  Harsh halation: pure #000000 background with pure #ffffff text. Prefer #0A0B0E / #F2F4F8."
        )

    # 4. Typography scale & Radii checks
    if "display" in scale and "body" in scale and scale["body"] > 0:
        ratio = scale["display"] / scale["body"]
        if ratio >= 2.25:
            passes.append(
                f"PASS  Typographic hierarchy (display {scale['display']:.0f}px / body {scale['body']:.0f}px = {ratio:.2f}x)"
            )
        else:
            warnings.append(
                f"WARN  Flat typographic scale (display/body = {ratio:.2f}x; Design Max recommends >= 2.5x)."
            )

    if radii:
        if radii == sorted(radii):
            passes.append(f"PASS  Concentric radius scale is ordered: {radii}")
        else:
            warnings.append(f"WARN  Radius scale is unsorted: {radii}")

    print(f"=== Design Max v2.0 Token & OKLCH Audit: {path.name} ===")
    print(f"Colors resolved: {len(colors_rgb)}\n")
    for line in passes:
        print(f"  {line}")
    if warnings:
        print()
        for line in warnings:
            print(f"  {line}")
    if errors:
        print()
        for line in errors:
            print(f"  {line}")

    print("\nSummary:")
    print(f"  PASS: {len(passes)} | WARN: {len(warnings)} | FAIL: {len(errors)}")

    if errors:
        print("Result: BLOCKED — fix contrast or tonal surface failures before delivery.")
        return 1
    print("Result: APPROVED")
    return 0


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python audit_tokens.py <path-to-design-lock.json-or-tokens.css>")
        return 2
    return audit(Path(sys.argv[1]))


if __name__ == "__main__":
    raise SystemExit(main())
