#!/usr/bin/env python3
"""
Design Max v2.5 — Strict Token, Schema, OKLCH & Contrast Auditor (zero dependencies).

Validates a design-lock.json (against schemas/design-lock.schema.json) or a CSS tokens file:
  1. Strict schema validation for JSON lockfiles (required keys, types, unknown key rejection
     with helpful alias hints so typos never silently skip checks).
  2. Parses #HEX and CSS oklch(L C H) colors + resolves local var(--*) references.
  3. WCAG 2.1 AA contrast ratios (>= 4.5:1 body text, >= 3.0:1 UI/accent).
  4. Tonal surface monotonicity (surface_lowest -> surface_low -> surface_high -> surface_highest).
  5. Typography scale (Display / Body >= 2.25x, body >= 12px) and ordered radii.
  6. NEVER validates empty: 0 executed/passed checks -> UNVERIFIED (exit code 2), never APPROVED.

Exit codes:
  0 = APPROVED (at least one mandatory check passed, 0 failures)
  1 = BLOCKED  (schema violation, contrast failure, or tonal inversion)
  2 = UNVERIFIED / ERROR (file missing, unreadable, or 0 checks executed)

Usage:
  python audit_tokens.py path/to/design-lock.json [--json]
  python audit_tokens.py path/to/tokens.css [--json]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


HEX_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
OKLCH_RE = re.compile(
    r"^oklch\(\s*([0-9.]+%?)\s+([0-9.]+)\s+([0-9.]+)(?:deg)?(?:\s*/\s*([0-9.]+%?))?\s*\)$",
    re.IGNORECASE,
)
VAR_RE = re.compile(r"^var\(\s*--([a-zA-Z0-9_-]+)\s*\)$")
CSS_VAR_RE = re.compile(r"--([a-zA-Z0-9_-]+)\s*:\s*([^;]+);")

SLOP_ACCENTS = {"#6366f1", "#8b5cf6", "#7c3aed", "#a855f7"}
SLOP_DARK_BGS = {"#0f172a", "#020617", "#111827"}

SCHEMA_VERSIONS = {"2.0", "2.1", "2.5", "3.0"}
ALLOWED_TOP_KEYS = {
    "$schema",
    "schema_version",
    "project",
    "deliverable_type",
    "direction_chosen",
    "archetype",
    "paradigm_2026",
    "colors",
    "typography",
    "geometry",
    "motion",
    "ux_laws_applied",
}
REQUIRED_TOP_KEYS = ("schema_version", "project", "colors", "typography", "geometry", "motion")

REQUIRED_COLOR_KEYS = (
    "bg_canvas",
    "bg_surface",
    "text_primary",
    "text_secondary",
    "accent_primary",
    "accent_on_primary",
)
ALLOWED_COLOR_KEYS = {
    "bg_canvas",
    "surface_lowest",
    "surface_low",
    "bg_surface",
    "surface_high",
    "surface_highest",
    "bg_dark",
    "text_primary",
    "text_secondary",
    "text_muted",
    "text_on_dark",
    "accent_primary",
    "accent_hover",
    "accent_on_primary",
    "border_subtle",
    "border_strong",
    "status_success",
    "status_warning",
    "status_danger",
    "status_info",
}
COLOR_ALIAS_HINTS = {
    "background": "bg_canvas",
    "canvas": "bg_canvas",
    "bg": "bg_canvas",
    "surface": "bg_surface",
    "card": "bg_surface",
    "foreground": "text_primary",
    "ink": "text_primary",
    "text": "text_primary",
    "muted": "text_muted",
    "primary": "accent_primary",
    "accent": "accent_primary",
    "on_primary": "accent_on_primary",
    "on_accent": "accent_on_primary",
    "border": "border_subtle",
    "success": "status_success",
    "warning": "status_warning",
    "danger": "status_danger",
    "error": "status_danger",
}
ALLOWED_SCALE_KEYS = {"display", "h1", "h2", "h3", "body", "small", "caption"}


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


def normalize_key(key: str) -> str:
    return key.strip().lower().replace("-", "_")


def parse_color(value: str, raw_vars: Optional[Dict[str, str]] = None) -> Optional[Tuple[int, int, int]]:
    v = value.strip()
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


def extract_root_css_block(css_text: str) -> str:
    return re.sub(r":root\[data-theme=[\"']dark[\"']\]\s*\{[^}]*\}", "", css_text, flags=re.DOTALL)


def validate_lock_schema(data: Any) -> Tuple[List[str], List[str]]:
    """Strict zero-dependency validation mirroring schemas/design-lock.schema.json."""
    errors: List[str] = []
    passes: List[str] = []

    if not isinstance(data, dict):
        return ["FAIL  [Schema] design-lock.json must be a JSON object at root."], passes

    unknown_top = sorted(set(data.keys()) - ALLOWED_TOP_KEYS)
    if unknown_top:
        errors.append(
            f"FAIL  [Schema] Unknown top-level key(s): {', '.join(unknown_top)}. "
            "See schemas/design-lock.schema.json and schemas/design-lock.example.json."
        )

    for req in REQUIRED_TOP_KEYS:
        if req not in data:
            errors.append(f"FAIL  [Schema] Missing required top-level key `{req}`.")

    sv = data.get("schema_version")
    if sv is not None and (not isinstance(sv, str) or sv not in SCHEMA_VERSIONS):
        errors.append(
            f"FAIL  [Schema] `schema_version` must be one of {sorted(SCHEMA_VERSIONS)}, got {sv!r}."
        )

    proj = data.get("project")
    if proj is not None and (not isinstance(proj, str) or not proj.strip()):
        errors.append("FAIL  [Schema] `project` must be a non-empty string.")

    # colors
    colors = data.get("colors")
    if colors is not None:
        if not isinstance(colors, dict):
            errors.append("FAIL  [Schema] `colors` must be a flat object mapping role -> #HEX or oklch(...).")
        else:
            for k, v in colors.items():
                if k not in ALLOWED_COLOR_KEYS:
                    hint = COLOR_ALIAS_HINTS.get(normalize_key(k))
                    suffix = f" (did you mean `{hint}`?)" if hint else ""
                    errors.append(f"FAIL  [Schema] Unknown color key `colors.{k}`{suffix}.")
                elif not isinstance(v, str) or parse_color(v) is None:
                    errors.append(
                        f"FAIL  [Schema] Invalid color value for `colors.{k}`: {v!r} "
                        "(expected #RGB, #RRGGBB, or oklch(L C H))."
                    )
            for req_c in REQUIRED_COLOR_KEYS:
                if req_c not in colors:
                    errors.append(f"FAIL  [Schema] Missing required color `colors.{req_c}`.")

    # typography
    typo = data.get("typography")
    if typo is not None:
        if not isinstance(typo, dict):
            errors.append("FAIL  [Schema] `typography` must be an object.")
        else:
            for req_t in ("display", "body"):
                if not isinstance(typo.get(req_t), str) or not str(typo.get(req_t)).strip():
                    errors.append(f"FAIL  [Schema] Missing or invalid string `typography.{req_t}`.")
            scale_px = typo.get("scale_px")
            if not isinstance(scale_px, dict):
                errors.append("FAIL  [Schema] Missing or invalid object `typography.scale_px`.")
            else:
                unknown_sc = sorted(set(scale_px.keys()) - ALLOWED_SCALE_KEYS)
                if unknown_sc:
                    errors.append(f"FAIL  [Schema] Unknown `typography.scale_px` key(s): {', '.join(unknown_sc)}.")
                for req_s in ("display", "body"):
                    val = scale_px.get(req_s)
                    if not isinstance(val, (int, float)) or isinstance(val, bool) or val <= 0:
                        errors.append(f"FAIL  [Schema] Missing or invalid positive number `typography.scale_px.{req_s}`.")
                body_px = scale_px.get("body")
                if isinstance(body_px, (int, float)) and not isinstance(body_px, bool) and body_px < 12:
                    errors.append(f"FAIL  [Schema] `typography.scale_px.body` is {body_px}px (< 12px minimum).")

    # geometry
    geom = data.get("geometry")
    if geom is not None:
        if not isinstance(geom, dict):
            errors.append("FAIL  [Schema] `geometry` must be an object.")
        else:
            sb = geom.get("spacing_base_px")
            if sb not in (4, 8) or isinstance(sb, bool):
                errors.append(f"FAIL  [Schema] `geometry.spacing_base_px` must be 4 or 8, got {sb!r}.")
            rad = geom.get("radii_px")
            if (
                not isinstance(rad, list)
                or len(rad) < 2
                or any(not isinstance(r, (int, float)) or isinstance(r, bool) or r < 0 for r in rad)
            ):
                errors.append("FAIL  [Schema] `geometry.radii_px` must be a list of >= 2 non-negative numbers.")

    # motion
    motion = data.get("motion")
    if motion is not None:
        if not isinstance(motion, dict):
            errors.append("FAIL  [Schema] `motion` must be an object.")
        else:
            if motion.get("forbid_transition_all") is not True:
                errors.append("FAIL  [Schema] `motion.forbid_transition_all` must be `true`.")
            if motion.get("require_reduced_motion") is not True:
                errors.append("FAIL  [Schema] `motion.require_reduced_motion` must be `true`.")
            sup = motion.get("support_motions")
            if sup is not None and (not isinstance(sup, list) or len(sup) > 3):
                errors.append("FAIL  [Schema] `motion.support_motions` must be a list of at most 3 items.")

    if not errors:
        passes.append("PASS  Strict schema validation passed (schemas/design-lock.schema.json).")

    return errors, passes


def load_tokens(
    path: Path,
) -> Tuple[Dict[str, Tuple[int, int, int]], Dict[str, str], Dict[str, float], List[float], List[str], List[str]]:
    text = path.read_text(encoding="utf-8-sig")
    colors_rgb: Dict[str, Tuple[int, int, int]] = {}
    colors_label: Dict[str, str] = {}
    scale: Dict[str, float] = {}
    radii: List[float] = []
    schema_errors: List[str] = []
    schema_passes: List[str] = []

    if path.suffix.lower() == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            return {}, {}, {}, [], [f"FAIL  [JSON] Invalid JSON syntax: {exc}"], []

        schema_errors, schema_passes = validate_lock_schema(data)

        raw_colors = data.get("colors", {}) if isinstance(data, dict) else {}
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

        typo = data.get("typography", {}) if isinstance(data, dict) else {}
        if isinstance(typo, dict):
            raw_scale = typo.get("scale_px", {})
            if isinstance(raw_scale, dict):
                for k, v in raw_scale.items():
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        scale[normalize_key(k)] = float(v)

        geom = data.get("geometry", {}) if isinstance(data, dict) else {}
        if isinstance(geom, dict) and isinstance(geom.get("radii_px"), list):
            radii = [float(r) for r in geom["radii_px"] if isinstance(r, (int, float)) and not isinstance(r, bool)]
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

    return colors_rgb, colors_label, scale, radii, schema_errors, schema_passes


def audit(path: Path, as_json: bool = False) -> int:
    if not path.exists():
        msg = f"[ERROR] File not found: {path}"
        if as_json:
            print(json.dumps({"status": "UNVERIFIED", "exit_code": 2, "error": msg}, ensure_ascii=False, indent=2))
        else:
            print(msg)
            print("Result: UNVERIFIED (NON VÉRIFIÉ)")
        return 2

    colors_rgb, colors_label, scale, radii, schema_errors, schema_passes = load_tokens(path)

    errors: List[str] = list(schema_errors)
    warnings: List[str] = []
    passes: List[str] = list(schema_passes)
    contrast_checks_run = 0

    def check_pair(
        fg_key: str,
        bg_key: str,
        min_ratio: float,
        label: str,
        strict: bool = True,
    ) -> None:
        nonlocal contrast_checks_run
        if fg_key not in colors_rgb or bg_key not in colors_rgb:
            return
        contrast_checks_run += 1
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

    # 2. Tonal surface monotonicity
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
            passes.append(f"PASS  Tonal surface progression is monotonic: {lum_summary}")
        else:
            errors.append(f"FAIL  Tonal surface hierarchy is inverted/non-monotonic: {lum_summary}")

    # 3. Anti-AI-Slop checks
    bg_label = colors_label.get("bg_canvas", "").lower()
    acc_label = colors_label.get("accent_primary", "").lower()
    if bg_label in SLOP_DARK_BGS and acc_label in SLOP_ACCENTS:
        warnings.append(
            f"WARN  Default purple/indigo ({acc_label}) on dark slate ({bg_label}) detected."
        )

    if bg_label == "#000000" and colors_label.get("text_primary", "").lower() == "#ffffff":
        warnings.append(
            "WARN  Harsh halation: pure #000000 background with pure #ffffff text. Prefer tinted dark/light."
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
                f"WARN  Flat typographic scale (display/body = {ratio:.2f}x; recommended >= 2.5x)."
            )

    if radii:
        if radii == sorted(radii):
            passes.append(f"PASS  Radius scale is ordered: {radii}")
        else:
            warnings.append(f"WARN  Radius scale is unsorted: {radii}")

    # Determine final verdict — NEVER validate empty!
    missing_core_css: List[str] = []
    if path.suffix.lower() != ".json":
        missing_core_css = [k for k in REQUIRED_COLOR_KEYS if k not in colors_rgb]

    if errors:
        status = "BLOCKED"
        exit_code = 1
        reason = "Fix schema, contrast, or tonal surface failures before delivery."
    elif len(passes) == 0 or contrast_checks_run == 0:
        status = "UNVERIFIED"
        exit_code = 2
        if missing_core_css:
            reason = (
                "0 contrast check executed — missing required CSS custom properties: "
                + ", ".join(f"--{k.replace('_', '-')}" for k in missing_core_css)
            )
        else:
            reason = (
                "0 check succeeded (empty or unrecognized token names). "
                "See schemas/design-lock.schema.json and schemas/design-lock.example.json."
            )
    else:
        status = "APPROVED"
        exit_code = 0
        reason = "All executed checks passed."

    if as_json:
        print(
            json.dumps(
                {
                    "file": str(path),
                    "status": status,
                    "exit_code": exit_code,
                    "reason": reason,
                    "colors_resolved": len(colors_rgb),
                    "contrast_checks_run": contrast_checks_run,
                    "passes": passes,
                    "warnings": warnings,
                    "errors": errors,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return exit_code

    print(f"=== Design Max v2.5 Token, Schema & Contrast Audit: {path.name} ===")
    print(f"Colors resolved: {len(colors_rgb)} | Contrast pairs checked: {contrast_checks_run}\n")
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
    if status == "UNVERIFIED":
        print(f"Result: UNVERIFIED (NON VÉRIFIÉ) — {reason}")
    elif status == "BLOCKED":
        print(f"Result: BLOCKED — {reason}")
    else:
        print("Result: APPROVED")
    return exit_code


def main() -> int:
    parser = argparse.ArgumentParser(description="Design Max v2.5 Strict Token, Schema & Contrast Auditor")
    parser.add_argument("target", type=Path, help="Path to design-lock.json or tokens.css")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable JSON output")
    args = parser.parse_args()
    return audit(args.target, as_json=args.as_json)


if __name__ == "__main__":
    raise SystemExit(main())
