#!/usr/bin/env python3
"""
Design Max v2.0 — PowerPoint (.pptx) OpenXML Geometric & Typographic Auditor (zero dependencies).

Inspects the internal XML of any .pptx archive using pure Python stdlib (`zipfile` + `ElementTree`):
  1. Verifies 16:9 widescreen canvas geometry.
  2. Detects out-of-bounds shapes protruding outside slide boundaries.
  3. Detects AABB bounding-box collisions (overlapping text boxes on the same slide).
  4. Detects illegible micro-text (< 9pt FAIL, < 11pt body WARN).
  5. Detects word-wall slides (> 75 words WARN, > 110 words FAIL).
  6. Audits font family drift across the deck (and against optional design-lock.json).

Usage:
  python audit_pptx.py presentation.pptx [--lock design-lock.json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Set, Tuple


EMU_PER_INCH = 914400.0
NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}


@dataclass
class TextBoxInfo:
    name: str
    x: float
    y: float
    w: float
    h: float
    text: str
    word_count: int
    min_pt: Optional[float]
    is_full_bleed: bool


def slide_sort_key(member_name: str) -> int:
    m = re.search(r"slide(\d+)\.xml$", member_name)
    return int(m.group(1)) if m else 0


def rect_overlap_ratio(a: TextBoxInfo, b: TextBoxInfo) -> float:
    ix1 = max(a.x, b.x)
    iy1 = max(a.y, b.y)
    ix2 = min(a.x + a.w, b.x + b.w)
    iy2 = min(a.y + a.h, b.y + b.h)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    min_area = min(max(a.w * a.h, 0.001), max(b.w * b.h, 0.001))
    return inter / min_area


def audit_pptx(pptx_path: Path, lock_path: Optional[Path]) -> int:
    if not pptx_path.exists():
        print(f"[ERROR] PPTX file not found: {pptx_path}")
        return 2
    if not zipfile.is_zipfile(pptx_path):
        print(f"[ERROR] Not a valid OpenXML .pptx archive: {pptx_path}")
        return 2

    allowed_fonts: Set[str] = set()
    if lock_path and lock_path.exists():
        lock_data = json.loads(lock_path.read_text(encoding="utf-8-sig"))
        typo = lock_data.get("typography", {})
        for k in ("display", "body", "mono"):
            val = typo.get(k)
            if isinstance(val, str) and val.strip():
                allowed_fonts.add(val.split(",")[0].strip().strip("\"'").lower())

    errors: List[str] = []
    warnings: List[str] = []
    passes: List[str] = []
    fonts_used: Set[str] = set()

    with zipfile.ZipFile(pptx_path, "r") as zf:
        if "ppt/presentation.xml" not in zf.namelist():
            print("[ERROR] Missing ppt/presentation.xml inside archive.")
            return 2

        pres_root = ET.fromstring(zf.read("ppt/presentation.xml"))
        sld_sz = pres_root.find("p:sldSz", NS)
        if sld_sz is not None:
            slide_w = int(sld_sz.attrib.get("cx", "12192000")) / EMU_PER_INCH
            slide_h = int(sld_sz.attrib.get("cy", "6858000")) / EMU_PER_INCH
        else:
            slide_w, slide_h = 13.333, 7.5

        aspect = slide_w / slide_h if slide_h else 0
        if 1.72 <= aspect <= 1.82:
            passes.append(f"PASS  Canvas is 16:9 widescreen ({slide_w:.2f}\" x {slide_h:.2f}\").")
        else:
            warnings.append(
                f"WARN  Canvas is {slide_w:.2f}\" x {slide_h:.2f}\" (ratio {aspect:.2f}); Design Max recommends 16:9 (13.33\" x 7.5\")."
            )

        slide_files = sorted(
            [n for n in zf.namelist() if re.match(r"^ppt/slides/slide\d+\.xml$", n)],
            key=slide_sort_key,
        )
        if not slide_files:
            errors.append("FAIL  Presentation contains 0 slides.")

        out_of_bounds_count = 0
        overlap_count = 0

        for idx, s_file in enumerate(slide_files, start=1):
            s_root = ET.fromstring(zf.read(s_file))
            boxes: List[TextBoxInfo] = []
            slide_words = 0

            for sp in s_root.findall(".//p:sp", NS):
                nv = sp.find("p:nvSpPr/p:cNvPr", NS)
                sp_name = nv.attrib.get("name", "Shape") if nv is not None else "Shape"

                xfrm = sp.find("p:spPr/a:xfrm", NS)
                off = xfrm.find("a:off", NS) if xfrm is not None else None
                ext = xfrm.find("a:ext", NS) if xfrm is not None else None

                has_geom = off is not None and ext is not None
                x = int(off.attrib.get("x", "0")) / EMU_PER_INCH if has_geom else 0.0
                y = int(off.attrib.get("y", "0")) / EMU_PER_INCH if has_geom else 0.0
                w = int(ext.attrib.get("cx", "0")) / EMU_PER_INCH if has_geom else 0.0
                h = int(ext.attrib.get("cy", "0")) / EMU_PER_INCH if has_geom else 0.0

                is_full_bleed = (w >= slide_w * 0.92 and h >= slide_h * 0.92)

                # Extract text & font sizes/families
                texts: List[str] = []
                min_pt: Optional[float] = None
                for r in sp.findall(".//a:r", NS):
                    t_el = r.find("a:t", NS)
                    txt = t_el.text if (t_el is not None and t_el.text) else ""
                    if txt.strip():
                        texts.append(txt.strip())
                        rpr = r.find("a:rPr", NS)
                        if rpr is not None:
                            if "sz" in rpr.attrib:
                                pt = int(rpr.attrib["sz"]) / 100.0
                                min_pt = pt if min_pt is None else min(min_pt, pt)
                            for font_tag in ("a:latin", "a:cs", "a:ea"):
                                f_el = rpr.find(font_tag, NS)
                                if f_el is not None and "typeface" in f_el.attrib:
                                    tf = f_el.attrib["typeface"].strip()
                                    if tf and not tf.startswith("+"):
                                        fonts_used.add(tf)

                full_text = " ".join(texts).strip()
                wc = len(full_text.split()) if full_text else 0
                slide_words += wc

                # Out-of-bounds check for shapes with explicit geometry (exclude decorative full-bleed backgrounds)
                tol = 0.08
                if has_geom and not is_full_bleed and (w > 0 and h > 0):
                    if x < -tol or y < -tol or (x + w) > (slide_w + tol) or (y + h) > (slide_h + tol):
                        out_of_bounds_count += 1
                        errors.append(
                            f"FAIL  [Slide {idx}] Shape '{sp_name}' protrudes outside canvas "
                            f"(x={x:.2f}\", y={y:.2f}\", x2={x+w:.2f}\"/{slide_w:.2f}\", y2={y+h:.2f}\"/{slide_h:.2f}\")."
                        )

                # Micro-text legibility check
                if wc > 0 and min_pt is not None:
                    is_footer = has_geom and (y >= slide_h - 0.85)
                    if min_pt < 8.5:
                        errors.append(
                            f"FAIL  [Slide {idx}] Illegible micro-text ({min_pt:.1f}pt) in '{sp_name}'."
                        )
                    elif min_pt < 11.0 and not is_footer:
                        warnings.append(
                            f"WARN  [Slide {idx}] Small body font ({min_pt:.1f}pt < 11pt) in '{sp_name}'."
                        )

                if wc > 0 and has_geom and w > 0 and h > 0 and not is_full_bleed:
                    boxes.append(
                        TextBoxInfo(
                            name=sp_name,
                            x=x,
                            y=y,
                            w=w,
                            h=h,
                            text=full_text[:40],
                            word_count=wc,
                            min_pt=min_pt,
                            is_full_bleed=is_full_bleed,
                        )
                    )

            # Pairwise AABB text-box overlap check
            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    ratio = rect_overlap_ratio(boxes[i], boxes[j])
                    if ratio > 0.15:
                        overlap_count += 1
                        errors.append(
                            f"FAIL  [Slide {idx}] Overlapping text boxes ({ratio*100:.0f}% overlap): "
                            f"'{boxes[i].name}' (\"{boxes[i].text}...\") vs '{boxes[j].name}' (\"{boxes[j].text}...\")."
                        )

            # Word-wall check
            if slide_words > 110:
                errors.append(
                    f"FAIL  [Slide {idx}] Word-wall overload ({slide_words} words > 110 max). Split into 2 slides."
                )
            elif slide_words > 75:
                warnings.append(
                    f"WARN  [Slide {idx}] Dense slide ({slide_words} words; Design Max recommends <= 60 words)."
                )

        if out_of_bounds_count == 0 and slide_files:
            passes.append(f"PASS  All shapes across {len(slide_files)} slide(s) fit cleanly within canvas bounds.")
        if overlap_count == 0 and slide_files:
            passes.append(f"PASS  Zero text-box collisions detected across {len(slide_files)} slide(s).")

        # Font consistency check
        if len(fonts_used) > 3:
            warnings.append(
                f"WARN  {len(fonts_used)} distinct font families used ({', '.join(sorted(fonts_used))}); stick to <= 2 (+1 mono)."
            )
        elif fonts_used:
            passes.append(f"PASS  Disciplined font palette: {', '.join(sorted(fonts_used))}.")

        if allowed_fonts and fonts_used:
            unauthorized = [f for f in sorted(fonts_used) if f.lower() not in allowed_fonts]
            if unauthorized:
                warnings.append(
                    f"WARN  Font(s) not listed in design-lock.json ({', '.join(sorted(allowed_fonts))}): {', '.join(unauthorized)}"
                )

    print(f"=== Design Max v2.0 PPTX Geometric Audit: {pptx_path.name} ===\n")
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
        print("Result: BLOCKED — fix slide overflows, overlaps, or illegible text before delivery.")
        return 1
    if len(passes) == 0:
        print("Result: UNVERIFIED (NON VÉRIFIÉ) — 0 contrôle réussi.")
        return 2
    print("Result: APPROVED (Remember to also run PNG visual inspection + separate Judge review)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Design Max v2.0 OpenXML PPTX Geometric Auditor")
    parser.add_argument("pptx", type=Path, help="Path to .pptx file")
    parser.add_argument("--lock", type=Path, default=None, help="Optional path to design-lock.json")
    args = parser.parse_args()
    return audit_pptx(args.pptx, args.lock)


if __name__ == "__main__":
    raise SystemExit(main())
