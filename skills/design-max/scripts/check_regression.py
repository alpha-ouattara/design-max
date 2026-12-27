#!/usr/bin/env python3
"""
Design Max v2.0 — Static Code & Baseline Anti-Regression Guardian (zero dependencies).

Prevents UI/Web/App regressions across iterations:
  1. Blocks `transition: all` / `transition-all` (violates M3 Spatial vs Effects spring split).
  2. Enforces Apple HIG 26 Liquid Glass accessibility fallback:
     if `backdrop-filter` is used, `@media (prefers-reduced-transparency: reduce)` MUST exist.
  3. Enforces `@media (prefers-reduced-motion: reduce)` when animations/transitions exist.
  4. Warns on excessive `backdrop-filter` rules ("Glass-on-Glass" risk).
  5. Detects hardcoded #HEX colors leaked inside components outside token files / :root blocks.
  6. Flags placeholder leaks (`Lorem ipsum`, `via.placeholder.com`), wild `z-index` (>1000),
     and panic `!important` declarations.
  7. Snapshot Baseline (`--save-baseline` / `--verify`): locks token fingerprints, declared
     CSS custom properties (`--*`), and HTML landmark IDs so later edits never silently break V1.

Usage:
  python check_regression.py ./src --lock design-lock.json --save-baseline .design-baseline.json
  python check_regression.py ./src --lock design-lock.json --verify .design-baseline.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


IGNORE_DIRS = {"node_modules", ".git", "dist", "build", ".next", "__pycache__", ".venv", "venv"}
CODE_EXTS = {".html", ".htm", ".css", ".scss", ".tsx", ".jsx", ".ts", ".js", ".vue", ".svelte"}
TOKEN_FILENAMES = {
    "tokens.css",
    "theme.css",
    "variables.css",
    "globals.css",
    "design-tokens.css",
    "design-tokens.ts",
    "design-tokens.js",
    "tailwind.config.js",
    "tailwind.config.ts",
}

TRANSITION_ALL_RE = re.compile(r"(?:transition\s*:\s*all\b|\btransition-all\b)")
BACKDROP_RE = re.compile(r"(?<![-\w])backdrop-filter\s*:\s*(?!none\b)[^;]+;")
REDUCED_TRANSPARENCY_RE = re.compile(r"prefers-reduced-transparency\s*:\s*reduce")
REDUCED_MOTION_RE = re.compile(r"prefers-reduced-motion\s*:\s*reduce")
MOTION_TRIGGER_RE = re.compile(r"(?:@keyframes\b|transition\s*:)")
LOREM_RE = re.compile(r"\b(?:lorem\s+ipsum|dolor\s+sit\s+amet|via\.placeholder\.com)\b", re.IGNORECASE)
ZINDEX_RE = re.compile(r"z-index\s*:\s*([0-9]+)")
IMPORTANT_RE = re.compile(r"!\s*important\b")
HEX_INLINE_RE = re.compile(r"#[0-9a-fA-F]{6}\b")
CSS_DECLARED_VAR_RE = re.compile(r"--([a-zA-Z0-9_-]+)\s*:")
HTML_ID_RE = re.compile(r"\bid=[\"']([a-zA-Z0-9_-]+)[\"']")


def iter_files(target: Path) -> List[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in CODE_EXTS else []
    results: List[Path] = []
    for p in sorted(target.rglob("*")):
        if any(part in IGNORE_DIRS for part in p.parts):
            continue
        if p.is_file() and p.suffix.lower() in CODE_EXTS:
            results.append(p)
    return results


def strip_token_blocks(css_or_html: str) -> str:
    """Remove :root {...} and @layer tokens {...} blocks and <svg>...</svg> before scanning for hardcoded hex."""
    out = re.sub(r"<svg\b[^>]*>.*?</svg>", "", css_or_html, flags=re.DOTALL | re.IGNORECASE)
    out = re.sub(r":root(?:\[[^\]]+\])?\s*\{[^}]*\}", "", out, flags=re.DOTALL)
    return out


def strip_reduced_motion_blocks(text: str) -> str:
    """Allow !important inside @media (prefers-reduced-motion: reduce) blocks."""
    return re.sub(
        r"@media\s*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)\s*\{(?:[^{}]|\{[^{}]*\})*\}",
        "",
        text,
        flags=re.DOTALL,
    )


def hash_lock_colors(lock_data: dict) -> str:
    payload = json.dumps(
        {
            "colors": lock_data.get("colors", {}),
            "typography": lock_data.get("typography", {}),
            "geometry": lock_data.get("geometry", {}),
        },
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def run_check(
    target: Path,
    lock_path: Optional[Path],
    save_baseline: Optional[Path],
    verify_baseline: Optional[Path],
) -> int:
    if not target.exists():
        print(f"[ERROR] Target path does not exist: {target}")
        return 2

    lock_data: dict = {}
    allowed_hexes: Set[str] = set()
    if lock_path:
        if not lock_path.exists():
            print(f"[ERROR] Lockfile not found: {lock_path}")
            return 2
        lock_data = json.loads(lock_path.read_text(encoding="utf-8-sig"))
        for v in lock_data.get("colors", {}).values():
            if isinstance(v, str) and v.startswith("#"):
                allowed_hexes.add(v.lower())

    files = iter_files(target)
    if not files:
        print(f"[UNVERIFIED] No UI/code files found in {target}")
        print("Result: UNVERIFIED (NON VÉRIFIÉ) — 0 fichier analysé.")
        return 2

    errors: List[str] = []
    warnings: List[str] = []
    passes: List[str] = []

    total_backdrop_uses = 0
    has_reduced_transparency = False
    has_motion = False
    has_reduced_motion = False
    declared_css_vars: Set[str] = set()
    html_section_ids: Set[str] = set()
    hardcoded_hex_hits: List[str] = []
    important_hits = 0

    for f in files:
        rel = f.name if target.is_file() else str(f.relative_to(target))
        content = f.read_text(encoding="utf-8-sig", errors="replace")

        # Collect structural fingerprint
        for var_name in CSS_DECLARED_VAR_RE.findall(content):
            declared_css_vars.add(f"--{var_name}")
        if f.suffix.lower() in {".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte"}:
            for sec_id in HTML_ID_RE.findall(content):
                html_section_ids.add(sec_id)

        # 1. Forbid transition: all / transition-all
        if TRANSITION_ALL_RE.search(content):
            errors.append(
                f"FAIL  [{rel}] `transition: all` / `transition-all` detected. "
                "Split Spatial Springs (transform/bounds) from Effects Springs (opacity/color)."
            )

        # 2. Track backdrop-filter & accessibility queries
        bf_matches = BACKDROP_RE.findall(content)
        total_backdrop_uses += len(bf_matches)
        if REDUCED_TRANSPARENCY_RE.search(content):
            has_reduced_transparency = True
        if MOTION_TRIGGER_RE.search(content):
            has_motion = True
        if REDUCED_MOTION_RE.search(content):
            has_reduced_motion = True

        # 3. Placeholder / Lorem ipsum leaks
        m_lorem = LOREM_RE.search(content)
        if m_lorem:
            errors.append(f"FAIL  [{rel}] Placeholder content `{m_lorem.group(0)}` detected.")

        # 4. Wild z-index > 1000
        for z_str in ZINDEX_RE.findall(content):
            z_val = int(z_str)
            if z_val > 1000:
                warnings.append(
                    f"WARN  [{rel}] Arbitrary `z-index: {z_val}` (>1000). Use locked z-index tokens (1..100)."
                )

        # 5. Panic !important outside reduced-motion
        cleaned_imp = strip_reduced_motion_blocks(content)
        imp_count = len(IMPORTANT_RE.findall(cleaned_imp))
        if imp_count > 0:
            important_hits += imp_count
            warnings.append(f"WARN  [{rel}] {imp_count} `!important` declaration(s) outside reduced-motion.")

        # 6. Hardcoded #HEX outside token files & :root blocks
        if f.name.lower() not in TOKEN_FILENAMES:
            scannable = strip_token_blocks(content)
            # Also ignore CSS variable declarations themselves
            scannable_no_vars = re.sub(r"--[a-zA-Z0-9_-]+\s*:\s*#[0-9a-fA-F]{3,8}\s*;", "", scannable)
            found_hexes = [h.lower() for h in HEX_INLINE_RE.findall(scannable_no_vars)]
            for hx in found_hexes:
                if allowed_hexes and hx not in allowed_hexes:
                    hardcoded_hex_hits.append(f"{rel} ({hx} NOT in design-lock.json)")
                elif not f.suffix.lower() == ".css":
                    hardcoded_hex_hits.append(f"{rel} ({hx})")

    # Global checks across the scanned bundle
    max_glass = lock_data.get("geometry", {}).get("max_glass_layers_per_view", 1)
    if total_backdrop_uses > 0:
        if not has_reduced_transparency:
            errors.append(
                "FAIL  [Apple HIG 26] `backdrop-filter` is used without `@media (prefers-reduced-transparency: reduce)` fallback."
            )
        else:
            passes.append("PASS  Liquid Glass includes `@media (prefers-reduced-transparency: reduce)` fallback.")
        if total_backdrop_uses > max(3, max_glass * 3):
            warnings.append(
                f"WARN  [Apple HIG 26] {total_backdrop_uses} `backdrop-filter` rules found — verify no 'Glass-on-Glass' stacking."
            )
    else:
        passes.append("PASS  No unguarded translucent glass layers.")

    if has_motion:
        if not has_reduced_motion:
            errors.append(
                "FAIL  [Accessibility] Animations/transitions detected without `@media (prefers-reduced-motion: reduce)`."
            )
        else:
            passes.append("PASS  Motion respects `@media (prefers-reduced-motion: reduce)`.")

    if not any("transition: all" in e for e in errors):
        passes.append("PASS  Zero `transition: all` (Spatial/Effects spring separation respected).")

    if hardcoded_hex_hits:
        sample = ", ".join(hardcoded_hex_hits[:6])
        more = f" (+{len(hardcoded_hex_hits) - 6} more)" if len(hardcoded_hex_hits) > 6 else ""
        if allowed_hexes and any("NOT in design-lock.json" in h for h in hardcoded_hex_hits):
            errors.append(f"FAIL  Unauthorized hardcoded hex color(s) violating design-lock.json: {sample}{more}")
        else:
            warnings.append(f"WARN  Hardcoded hex color(s) outside token layer (prefer var(--*)): {sample}{more}")
    else:
        passes.append("PASS  Zero hardcoded hex color leaks outside token layer.")

    # Baseline save / verify
    current_snapshot = {
        "lock_hash": hash_lock_colors(lock_data) if lock_data else None,
        "css_vars": sorted(declared_css_vars),
        "section_ids": sorted(html_section_ids),
        "file_count": len(files),
    }

    if verify_baseline:
        if not verify_baseline.exists():
            errors.append(f"FAIL  Baseline file not found for --verify: {verify_baseline}")
        else:
            prev = json.loads(verify_baseline.read_text(encoding="utf-8-sig"))
            if prev.get("lock_hash") and current_snapshot["lock_hash"] and prev["lock_hash"] != current_snapshot["lock_hash"]:
                errors.append(
                    "FAIL  [REGRESSION] `design-lock.json` tokens drifted from saved baseline! "
                    "Revert unintended palette/typography changes or update baseline if intentional rebrand."
                )
            else:
                passes.append("PASS  `design-lock.json` fingerprint matches baseline (zero style drift).")

            removed_vars = set(prev.get("css_vars", [])) - set(current_snapshot["css_vars"])
            if removed_vars:
                errors.append(
                    f"FAIL  [REGRESSION] {len(removed_vars)} CSS token(s) deleted since baseline: "
                    f"{', '.join(sorted(removed_vars)[:8])}"
                )
            else:
                passes.append(f"PASS  All {len(prev.get('css_vars', []))} baseline CSS custom properties preserved.")

            removed_ids = set(prev.get("section_ids", [])) - set(current_snapshot["section_ids"])
            if removed_ids:
                warnings.append(
                    f"WARN  [REGRESSION CHECK] HTML landmark ID(s) removed since baseline: {', '.join(sorted(removed_ids))}"
                )

    if save_baseline and not errors:
        save_baseline.write_text(json.dumps(current_snapshot, indent=2), encoding="utf-8")
        passes.append(f"PASS  Saved structural baseline to {save_baseline.name}.")

    # Print report
    print(f"=== Design Max v2.0 Anti-Regression Check ({len(files)} file(s)) ===\n")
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
        print("Result: BLOCKED — fix regression / standard violations before delivery.")
        return 1
    if len(passes) == 0:
        print("Result: UNVERIFIED (NON VÉRIFIÉ) — 0 contrôle réussi.")
        return 2
    print("Result: APPROVED")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Design Max v2.0 Static & Baseline Anti-Regression Guardian")
    parser.add_argument("target", type=Path, help="Directory or file to scan")
    parser.add_argument("--lock", type=Path, default=None, help="Optional path to design-lock.json")
    parser.add_argument("--save-baseline", type=Path, default=None, help="Save baseline snapshot JSON")
    parser.add_argument("--verify", type=Path, default=None, help="Verify against existing baseline snapshot JSON")
    args = parser.parse_args()
    return run_check(args.target, args.lock, args.save_baseline, args.verify)


if __name__ == "__main__":
    raise SystemExit(main())
