#!/usr/bin/env python3
"""
Design Max v2.5 — Real Rendered DOM & Visual Auditor (Playwright, Desktop + Mobile).

Audits the ACTUAL rendered page — not just static source code — across Desktop (1440x900)
and Mobile (390x844) viewports:
  1. Rendered text size in HTML AND inside SVG (<text>, <tspan> via getScreenCTM + bbox),
     catching shrunk viewBox charts whose labels become unreadable on mobile.
  2. SVG label collisions (AABB overlap between <text> boxes in the same <svg>).
  3. Interactive touch target sizes (mobile >= 44x44px, desktop >= 24x24px).
  4. Horizontal overflow (document scrollWidth > innerWidth) & protruding/clipped elements.
  5. Rendered WCAG 2.1 AA contrast (compositing translucent ancestor backgrounds onto opaque).
  6. Captures screenshots (desktop + mobile) for the independent Visual Judge.
  7. NEVER validates empty: missing Playwright or 0 checks executed -> UNVERIFIED (exit code 2).

Requirements (optional outside static guardians):
  pip install playwright && playwright install chromium

Exit codes:
  0 = APPROVED (rendered checks passed on all viewports)
  1 = BLOCKED  (rendered readability, SVG, touch-target, overflow, or contrast failures)
  2 = UNVERIFIED / ERROR (Playwright missing, page unreadable, or 0 checks executed)

Usage:
  python audit_render.py index.html --out-dir ./audit-shots
  python audit_render.py http://localhost:3000 --out-dir ./audit-shots --json report.json
  python audit_render.py index.html --viewports desktop:1440x900,mobile:390x844
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


DEFAULT_VIEWPORTS = "desktop:1440x900,mobile:390x844"

# Thresholds (blocking FAIL / WARN)
MIN_HTML_TEXT_FAIL_PX = 11.0
MIN_HTML_TEXT_WARN_PX = 12.0
MIN_SVG_TEXT_FAIL_PX = 10.0
MIN_SVG_TEXT_WARN_PX = 11.0
MIN_MOBILE_TOUCH_PX = 44.0
MIN_DESKTOP_TOUCH_PX = 24.0
MOBILE_WIDTH_THRESHOLD = 480


AUDIT_JS = r"""
(config) => {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const isMobile = vw <= config.mobileWidthThreshold;

  function parseRgba(str) {
    if (!str || str === 'none' || str === 'transparent') return [0, 0, 0, 0];
    const m = str.match(/rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,/\s]+([\d.]+%?))?\s*\)/i);
    if (!m) return null;
    let a = 1;
    if (m[4] !== undefined) {
      a = m[4].endsWith('%') ? parseFloat(m[4]) / 100 : parseFloat(m[4]);
    }
    return [parseFloat(m[1]), parseFloat(m[2]), parseFloat(m[3]), Math.max(0, Math.min(1, a))];
  }

  function blend(fg, bg) {
    const a = fg[3];
    const outA = a + bg[3] * (1 - a);
    if (outA <= 0) return [255, 255, 255, 1];
    return [
      (fg[0] * a + bg[0] * bg[3] * (1 - a)) / outA,
      (fg[1] * a + bg[1] * bg[3] * (1 - a)) / outA,
      (fg[2] * a + bg[2] * bg[3] * (1 - a)) / outA,
      outA,
    ];
  }

  function luminance(rgb) {
    const chan = (c) => {
      const s = c / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    };
    return 0.2126 * chan(rgb[0]) + 0.7152 * chan(rgb[1]) + 0.0722 * chan(rgb[2]);
  }

  function contrastRatio(c1, c2) {
    const l1 = luminance(c1);
    const l2 = luminance(c2);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  }

  function isVisible(el) {
    if (!el || el.nodeType !== 1) return false;
    const style = getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity) === 0) {
      return false;
    }
    const rect = el.getBoundingClientRect();
    if (rect.width <= 0.5 && rect.height <= 0.5) return false;
    // Detect sr-only clip patterns
    if (rect.width <= 2 && rect.height <= 2 && style.overflow === 'hidden') return false;
    return true;
  }

  function describeEl(el) {
    const tag = el.tagName.toLowerCase();
    const id = el.id ? '#' + el.id : '';
    let cls = '';
    if (typeof el.className === 'string' && el.className.trim()) {
      cls = '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.');
    } else if (el.className && typeof el.className.baseVal === 'string' && el.className.baseVal.trim()) {
      cls = '.' + el.className.baseVal.trim().split(/\s+/).slice(0, 2).join('.');
    }
    const txt = (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 42);
    return `${tag}${id}${cls}${txt ? ' "' + txt + '"' : ''}`;
  }

  function resolveEffectiveBackground(el) {
    const layers = [];
    let cur = el;
    let hasImageOrGradient = false;
    while (cur && cur.nodeType === 1) {
      const st = getComputedStyle(cur);
      if (st.backgroundImage && st.backgroundImage !== 'none') {
        hasImageOrGradient = true;
      }
      const bg = parseRgba(st.backgroundColor);
      const op = parseFloat(st.opacity);
      if (bg && bg[3] > 0) {
        layers.push([bg[0], bg[1], bg[2], bg[3] * (Number.isFinite(op) ? op : 1)]);
        if (bg[3] * (Number.isFinite(op) ? op : 1) >= 0.999) break;
      }
      cur = cur.parentElement;
    }
    let acc = [255, 255, 255, 1];
    for (let i = layers.length - 1; i >= 0; i--) {
      acc = blend(layers[i], acc);
    }
    return { rgb: acc, hasImageOrGradient };
  }

  function effectiveScale(el) {
    // Compute cumulative CSS 2D transform scale along ancestors
    let scale = 1.0;
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const t = getComputedStyle(cur).transform;
      if (t && t !== 'none') {
        const m = t.match(/matrix\(([^)]+)\)/);
        if (m) {
          const vals = m[1].split(',').map(parseFloat);
          if (vals.length >= 4) {
            const sx = Math.hypot(vals[0], vals[1]);
            const sy = Math.hypot(vals[2], vals[3]);
            scale *= Math.min(sx, sy);
          }
        }
      }
      cur = cur.parentElement;
    }
    return scale;
  }

  function hasHorizontallyScrollableAncestor(el) {
    let cur = el.parentElement;
    while (cur && cur !== document.documentElement) {
      const st = getComputedStyle(cur);
      if ((st.overflowX === 'auto' || st.overflowX === 'scroll') && cur.scrollWidth > cur.clientWidth + 2) {
        return true;
      }
      cur = cur.parentElement;
    }
    return false;
  }

  const result = {
    viewport: { width: vw, height: vh, isMobile },
    scrollWidth: document.documentElement.scrollWidth,
    overflowPx: Math.max(0, document.documentElement.scrollWidth - vw),
    counts: {
      htmlTextChecked: 0,
      svgTextChecked: 0,
      touchTargetsChecked: 0,
      contrastChecked: 0,
      svgsChecked: 0,
    },
    smallHtmlText: [],
    smallSvgText: [],
    svgOverlaps: [],
    smallTouchTargets: [],
    overflowingElements: [],
    clippedText: [],
    contrastFailures: [],
    contrastUncertain: 0,
  };

  // 1. HTML text size, clipping & contrast
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const visitedTextEls = new Set();
  let node;
  while ((node = walker.nextNode())) {
    if (!node.nodeValue || !node.nodeValue.trim()) continue;
    const el = node.parentElement;
    if (!el || visitedTextEls.has(el)) continue;
    if (el.closest('svg, script, style, noscript, template')) continue;
    visitedTextEls.add(el);
    if (!isVisible(el)) continue;

    const st = getComputedStyle(el);
    const fontSize = parseFloat(st.fontSize) || 0;
    const scale = effectiveScale(el);
    const renderedPx = fontSize * scale;
    const rect = el.getBoundingClientRect();

    result.counts.htmlTextChecked += 1;
    if (renderedPx < config.minHtmlTextWarnPx) {
      result.smallHtmlText.push({
        el: describeEl(el),
        renderedPx: Number(renderedPx.toFixed(2)),
        computedPx: Number(fontSize.toFixed(2)),
        severity: renderedPx < config.minHtmlTextFailPx ? 'FAIL' : 'WARN',
      });
    }

    // Contrast check
    const fg = parseRgba(st.color);
    const elOpacity = parseFloat(st.opacity);
    if (fg && fg[3] > 0) {
      const bgInfo = resolveEffectiveBackground(el);
      if (bgInfo.hasImageOrGradient) {
        result.contrastUncertain += 1;
      } else {
        const effFg = blend([fg[0], fg[1], fg[2], fg[3] * (Number.isFinite(elOpacity) ? elOpacity : 1)], bgInfo.rgb);
        const ratio = contrastRatio(effFg, bgInfo.rgb);
        const weight = parseInt(st.fontWeight, 10) || 400;
        const isLarge = renderedPx >= 24 || (renderedPx >= 18.66 && weight >= 700);
        const minRatio = isLarge ? 3.0 : 4.5;
        result.counts.contrastChecked += 1;
        if (ratio < minRatio) {
          result.contrastFailures.push({
            el: describeEl(el),
            ratio: Number(ratio.toFixed(2)),
            minRatio,
            renderedPx: Number(renderedPx.toFixed(1)),
          });
        }
      }
    }

    // Overflowing / clipped text inside fixed containers
    if (
      (st.overflow === 'hidden' || st.overflowX === 'hidden') &&
      st.textOverflow !== 'ellipsis' &&
      el.scrollWidth > el.clientWidth + 4 &&
      el.clientWidth > 0
    ) {
      result.clippedText.push({
        el: describeEl(el),
        scrollWidth: Math.round(el.scrollWidth),
        clientWidth: Math.round(el.clientWidth),
      });
    }

    // Element protruding past viewport horizontally
    if ((rect.right > vw + 2 || rect.left < -2) && !hasHorizontallyScrollableAncestor(el)) {
      if (result.overflowingElements.length < 20) {
        result.overflowingElements.push({
          el: describeEl(el),
          left: Math.round(rect.left),
          right: Math.round(rect.right),
          viewportWidth: vw,
        });
      }
    }
  }

  // 2. SVG text real rendered size (getScreenCTM + bbox), contrast & label collision
  const svgs = Array.from(document.querySelectorAll('svg'));
  for (const svg of svgs) {
    if (!isVisible(svg)) continue;
    result.counts.svgsChecked += 1;
    const svgRect = svg.getBoundingClientRect();
    if ((svgRect.right > vw + 2 || svgRect.left < -2) && !hasHorizontallyScrollableAncestor(svg)) {
      if (result.overflowingElements.length < 20) {
        result.overflowingElements.push({
          el: describeEl(svg),
          left: Math.round(svgRect.left),
          right: Math.round(svgRect.right),
          viewportWidth: vw,
        });
      }
    }

    const textBoxes = [];
    const textEls = Array.from(svg.querySelectorAll('text'));
    for (const tel of textEls) {
      const txt = (tel.textContent || '').trim();
      if (!txt || !isVisible(tel)) continue;
      const st = getComputedStyle(tel);
      const cssFontSize = parseFloat(st.fontSize) || 12;
      let ctmScale = 1.0;
      try {
        const ctm = tel.getScreenCTM();
        if (ctm) {
          const sx = Math.hypot(ctm.a, ctm.b);
          const sy = Math.hypot(ctm.c, ctm.d);
          ctmScale = Math.min(sx, sy);
        }
      } catch (e) {
        ctmScale = 1.0;
      }
      const rect = tel.getBoundingClientRect();
      // Rendered cap/em height: combine CTM-scaled font-size with actual bbox height if single-line
      const renderedPx = ctmScale > 0 ? cssFontSize * ctmScale : rect.height;

      result.counts.svgTextChecked += 1;
      if (renderedPx < config.minSvgTextWarnPx) {
        result.smallSvgText.push({
          el: describeEl(tel),
          renderedPx: Number(renderedPx.toFixed(2)),
          cssFontSize: Number(cssFontSize.toFixed(1)),
          ctmScale: Number(ctmScale.toFixed(3)),
          severity: renderedPx < config.minSvgTextFailPx ? 'FAIL' : 'WARN',
        });
      }

      // SVG text contrast against enclosing background
      const fill = parseRgba(st.fill);
      const op = parseFloat(st.opacity);
      if (fill && fill[3] > 0) {
        const bgInfo = resolveEffectiveBackground(svg);
        if (!bgInfo.hasImageOrGradient) {
          const effFg = blend([fill[0], fill[1], fill[2], fill[3] * (Number.isFinite(op) ? op : 1)], bgInfo.rgb);
          const ratio = contrastRatio(effFg, bgInfo.rgb);
          const minRatio = renderedPx >= 24 ? 3.0 : 4.5;
          result.counts.contrastChecked += 1;
          if (ratio < minRatio) {
            result.contrastFailures.push({
              el: describeEl(tel),
              ratio: Number(ratio.toFixed(2)),
              minRatio,
              renderedPx: Number(renderedPx.toFixed(1)),
            });
          }
        }
      }

      textBoxes.push({ el: describeEl(tel), rect });
    }

    // Check pairwise AABB collisions between SVG <text> labels
    for (let i = 0; i < textBoxes.length; i++) {
      for (let j = i + 1; j < textBoxes.length; j++) {
        const a = textBoxes[i].rect;
        const b = textBoxes[j].rect;
        const ix = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        const iy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (ix > 2 && iy > 2) {
          const inter = ix * iy;
          const minArea = Math.min(a.width * a.height, b.width * b.height);
          if (minArea > 0 && inter / minArea > 0.15) {
            result.svgOverlaps.push({
              a: textBoxes[i].el,
              b: textBoxes[j].el,
              overlapPct: Math.round((inter / minArea) * 100),
            });
          }
        }
      }
    }
  }

  // 3. Interactive touch target sizes
  const interactiveSelector =
    'a[href], button, input:not([type="hidden"]), select, textarea, [role="button"], [role="tab"], [role="link"], [tabindex]:not([tabindex="-1"])';
  const minTouch = isMobile ? config.minMobileTouchPx : config.minDesktopTouchPx;
  const interactives = Array.from(document.querySelectorAll(interactiveSelector));
  for (const el of interactives) {
    if (!isVisible(el)) continue;
    const rect = el.getBoundingClientRect();
    const st = getComputedStyle(el);
    // Inline links inside prose paragraphs are flagged as WARN rather than blocking FAIL
    const isInlineProseLink =
      el.tagName.toLowerCase() === 'a' &&
      st.display === 'inline' &&
      Boolean(el.closest('p, li, dd, blockquote'));

    result.counts.touchTargetsChecked += 1;
    if (rect.width < minTouch - 0.5 || rect.height < minTouch - 0.5) {
      result.smallTouchTargets.push({
        el: describeEl(el),
        width: Number(rect.width.toFixed(1)),
        height: Number(rect.height.toFixed(1)),
        requiredPx: minTouch,
        severity: isInlineProseLink ? 'WARN' : 'FAIL',
      });
    }
  }

  return result;
}
"""


def parse_viewports(spec: str) -> List[Tuple[str, int, int]]:
    out: List[Tuple[str, int, int]] = []
    for item in spec.split(","):
        item = item.strip()
        if not item:
            continue
        if ":" in item:
            name, dims = item.split(":", 1)
        else:
            name, dims = item, item
        w_str, h_str = dims.lower().split("x", 1)
        out.append((name.strip(), int(w_str), int(h_str)))
    return out


def evaluate_viewport_metrics(
    name: str, data: Dict[str, Any]
) -> Tuple[List[str], List[str], List[str], int]:
    """Pure-Python evaluation of DOM measurements (unit-testable without a browser)."""
    passes: List[str] = []
    warnings: List[str] = []
    errors: List[str] = []

    counts = data.get("counts", {})
    total_checked = (
        counts.get("htmlTextChecked", 0)
        + counts.get("svgTextChecked", 0)
        + counts.get("touchTargetsChecked", 0)
        + counts.get("contrastChecked", 0)
    )
    vp = data.get("viewport", {})
    tag = f"[{name} {vp.get('width', '?')}x{vp.get('height', '?')}]"

    if total_checked == 0:
        return passes, warnings, errors, 0

    # 1. Horizontal page overflow
    ov = data.get("overflowPx", 0)
    if ov > 1:
        errors.append(
            f"FAIL  {tag} Horizontal page overflow: scrollWidth={data.get('scrollWidth')}px "
            f"(+{ov}px past viewport)."
        )
    else:
        passes.append(f"PASS  {tag} Zero horizontal page overflow.")

    ov_els = data.get("overflowingElements", [])
    if ov_els:
        sample = ", ".join(f"{e['el']} (right={e['right']}px)" for e in ov_els[:4])
        errors.append(f"FAIL  {tag} {len(ov_els)} element(s) protrude outside viewport: {sample}")

    clipped = data.get("clippedText", [])
    if clipped:
        sample = ", ".join(f"{e['el']} ({e['scrollWidth']}>{e['clientWidth']}px)" for e in clipped[:4])
        warnings.append(f"WARN  {tag} {len(clipped)} horizontally clipped text box(es): {sample}")

    # 2. HTML rendered text size
    small_html_fail = [x for x in data.get("smallHtmlText", []) if x.get("severity") == "FAIL"]
    small_html_warn = [x for x in data.get("smallHtmlText", []) if x.get("severity") != "FAIL"]
    if small_html_fail:
        sample = ", ".join(f"{x['el']} ({x['renderedPx']}px)" for x in small_html_fail[:5])
        errors.append(
            f"FAIL  {tag} {len(small_html_fail)} HTML text element(s) < {MIN_HTML_TEXT_FAIL_PX:.0f}px rendered: {sample}"
        )
    elif counts.get("htmlTextChecked", 0) > 0:
        passes.append(
            f"PASS  {tag} All {counts['htmlTextChecked']} HTML text elements >= {MIN_HTML_TEXT_FAIL_PX:.0f}px rendered."
        )
    if small_html_warn:
        sample = ", ".join(f"{x['el']} ({x['renderedPx']}px)" for x in small_html_warn[:4])
        warnings.append(
            f"WARN  {tag} {len(small_html_warn)} small HTML text element(s) (< {MIN_HTML_TEXT_WARN_PX:.0f}px): {sample}"
        )

    # 3. SVG rendered text size & label collisions
    small_svg_fail = [x for x in data.get("smallSvgText", []) if x.get("severity") == "FAIL"]
    small_svg_warn = [x for x in data.get("smallSvgText", []) if x.get("severity") != "FAIL"]
    if small_svg_fail:
        sample = ", ".join(
            f"{x['el']} (rendered {x['renderedPx']}px, css {x['cssFontSize']}px, scale {x['ctmScale']})"
            for x in small_svg_fail[:5]
        )
        errors.append(
            f"FAIL  {tag} {len(small_svg_fail)} unreadable SVG label(s) < {MIN_SVG_TEXT_FAIL_PX:.0f}px rendered: {sample}"
        )
    elif counts.get("svgTextChecked", 0) > 0:
        passes.append(
            f"PASS  {tag} All {counts['svgTextChecked']} SVG text labels >= {MIN_SVG_TEXT_FAIL_PX:.0f}px rendered."
        )
    if small_svg_warn:
        sample = ", ".join(f"{x['el']} ({x['renderedPx']}px)" for x in small_svg_warn[:4])
        warnings.append(f"WARN  {tag} {len(small_svg_warn)} small SVG label(s) (< {MIN_SVG_TEXT_WARN_PX:.0f}px): {sample}")

    svg_overlaps = data.get("svgOverlaps", [])
    if svg_overlaps:
        sample = ", ".join(f"{x['a']} <-> {x['b']} ({x['overlapPct']}%)" for x in svg_overlaps[:4])
        errors.append(f"FAIL  {tag} {len(svg_overlaps)} colliding SVG text label pair(s): {sample}")
    elif counts.get("svgTextChecked", 0) > 1:
        passes.append(f"PASS  {tag} Zero SVG text label collisions.")

    # 4. Touch targets
    small_touch_fail = [x for x in data.get("smallTouchTargets", []) if x.get("severity") == "FAIL"]
    small_touch_warn = [x for x in data.get("smallTouchTargets", []) if x.get("severity") != "FAIL"]
    req_touch = MIN_MOBILE_TOUCH_PX if vp.get("isMobile") else MIN_DESKTOP_TOUCH_PX
    if small_touch_fail:
        sample = ", ".join(f"{x['el']} ({x['width']}x{x['height']}px)" for x in small_touch_fail[:5])
        errors.append(
            f"FAIL  {tag} {len(small_touch_fail)} interactive target(s) below {req_touch:.0f}x{req_touch:.0f}px: {sample}"
        )
    elif counts.get("touchTargetsChecked", 0) > 0:
        passes.append(
            f"PASS  {tag} All {counts['touchTargetsChecked']} interactive targets meet >= {req_touch:.0f}px."
        )
    if small_touch_warn:
        warnings.append(
            f"WARN  {tag} {len(small_touch_warn)} inline prose link(s) below {req_touch:.0f}px height."
        )

    # 5. Real rendered contrast
    contrast_fails = data.get("contrastFailures", [])
    if contrast_fails:
        sample = ", ".join(
            f"{x['el']} ({x['ratio']}:1 < {x['minRatio']}:1)" for x in contrast_fails[:5]
        )
        errors.append(
            f"FAIL  {tag} {len(contrast_fails)} rendered WCAG AA contrast failure(s): {sample}"
        )
    elif counts.get("contrastChecked", 0) > 0:
        passes.append(
            f"PASS  {tag} All {counts['contrastChecked']} rendered text nodes pass WCAG AA contrast."
        )

    uncertain = data.get("contrastUncertain", 0)
    if uncertain > 0:
        warnings.append(
            f"WARN  {tag} {uncertain} text element(s) sit over a background image/gradient — inspect visually."
        )

    return passes, warnings, errors, total_checked


def run_audit(
    target: str,
    viewports: List[Tuple[str, int, int]],
    out_dir: Optional[Path],
    json_out: Optional[Path],
    wait_ms: int,
    full_page: bool,
) -> int:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        msg = (
            "Playwright is not installed (`pip install playwright && playwright install chromium`). "
            "Rendered UI was NOT verified."
        )
        print(f"[UNVERIFIED] {msg}")
        print("Result: UNVERIFIED (NON VÉRIFIÉ) — 0 contrôle de rendu exécuté.")
        if json_out:
            json_out.parent.mkdir(parents=True, exist_ok=True)
            json_out.write_text(
                json.dumps({"status": "UNVERIFIED", "exit_code": 2, "reason": msg}, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        return 2

    if "://" in target:
        url = target
    else:
        p = Path(target).resolve()
        if not p.exists():
            print(f"[ERROR] Target page not found: {p}")
            print("Result: UNVERIFIED (NON VÉRIFIÉ)")
            return 2
        url = p.as_uri()

    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    all_passes: List[str] = []
    all_warnings: List[str] = []
    all_errors: List[str] = []
    viewport_reports: Dict[str, Any] = {}
    screenshots: List[str] = []
    total_elements_checked = 0

    config = {
        "mobileWidthThreshold": MOBILE_WIDTH_THRESHOLD,
        "minHtmlTextFailPx": MIN_HTML_TEXT_FAIL_PX,
        "minHtmlTextWarnPx": MIN_HTML_TEXT_WARN_PX,
        "minSvgTextFailPx": MIN_SVG_TEXT_FAIL_PX,
        "minSvgTextWarnPx": MIN_SVG_TEXT_WARN_PX,
        "minMobileTouchPx": MIN_MOBILE_TOUCH_PX,
        "minDesktopTouchPx": MIN_DESKTOP_TOUCH_PX,
    }

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            for name, width, height in viewports:
                page_errors: List[str] = []
                context = browser.new_context(
                    viewport={"width": width, "height": height},
                    device_scale_factor=2 if width <= MOBILE_WIDTH_THRESHOLD else 1,
                )
                page = context.new_page()
                page.on("pageerror", lambda exc: page_errors.append(str(exc)))
                page.goto(url, wait_until="networkidle")
                if wait_ms > 0:
                    page.wait_for_timeout(wait_ms)

                metrics = page.evaluate(AUDIT_JS, config)
                viewport_reports[name] = metrics

                if out_dir:
                    shot_path = out_dir / f"{name}-{width}x{height}.png"
                    page.screenshot(path=str(shot_path), full_page=full_page)
                    screenshots.append(str(shot_path))

                p_list, w_list, e_list, checked = evaluate_viewport_metrics(name, metrics)
                all_passes.extend(p_list)
                all_warnings.extend(w_list)
                all_errors.extend(e_list)
                for pe in page_errors:
                    all_errors.append(f"FAIL  [{name}] Uncaught JS error: {pe}")
                total_elements_checked += checked

                context.close()
        finally:
            browser.close()

    if all_errors:
        status = "BLOCKED"
        exit_code = 1
    elif len(all_passes) == 0 or total_elements_checked == 0:
        status = "UNVERIFIED"
        exit_code = 2
    else:
        status = "APPROVED"
        exit_code = 0

    report = {
        "target": target,
        "status": status,
        "exit_code": exit_code,
        "screenshots": screenshots,
        "summary": {
            "pass": len(all_passes),
            "warn": len(all_warnings),
            "fail": len(all_errors),
            "elements_checked": total_elements_checked,
        },
        "passes": all_passes,
        "warnings": all_warnings,
        "errors": all_errors,
        "viewports": viewport_reports,
    }

    if json_out:
        json_out.parent.mkdir(parents=True, exist_ok=True)
        json_out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"=== Design Max v2.5 Real Render Audit: {target} ===")
    print(f"Viewports: {', '.join(f'{n}({w}x{h})' for n, w, h in viewports)} | Elements checked: {total_elements_checked}\n")
    for line in all_passes:
        print(f"  {line}")
    if all_warnings:
        print()
        for line in all_warnings:
            print(f"  {line}")
    if all_errors:
        print()
        for line in all_errors:
            print(f"  {line}")
    if screenshots:
        print("\nScreenshots saved (pass ONLY these to the separate Visual Judge):")
        for s in screenshots:
            print(f"  - {s}")

    print("\nSummary:")
    print(f"  PASS: {len(all_passes)} | WARN: {len(all_warnings)} | FAIL: {len(all_errors)}")
    if status == "UNVERIFIED":
        print("Result: UNVERIFIED (NON VÉRIFIÉ) — 0 contrôle de rendu réussi.")
    elif status == "BLOCKED":
        print("Result: BLOCKED — corrigez les défauts mesurés sur le rendu réel avant livraison.")
    else:
        print("Result: APPROVED (mécanique) — transmettre les captures au Juge visuel indépendant.")
    return exit_code


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Design Max v2.5 Real Rendered DOM & Visual Auditor (Playwright Desktop + Mobile)"
    )
    parser.add_argument("target", help="Local HTML file path or http(s):// URL")
    parser.add_argument(
        "--viewports",
        default=DEFAULT_VIEWPORTS,
        help=f"Comma-separated name:WxH list (default: {DEFAULT_VIEWPORTS})",
    )
    parser.add_argument("--out-dir", type=Path, default=None, help="Directory to save desktop/mobile screenshots")
    parser.add_argument("--json", type=Path, default=None, dest="json_out", help="Write full JSON report to file")
    parser.add_argument("--wait-ms", type=int, default=400, help="Wait time after networkidle before measuring")
    parser.add_argument("--above-the-fold", action="store_true", help="Capture viewport only instead of full page")
    args = parser.parse_args()

    viewports = parse_viewports(args.viewports)
    if not viewports:
        print("[ERROR] No valid viewports provided.")
        return 2
    return run_audit(
        target=args.target,
        viewports=viewports,
        out_dir=args.out_dir,
        json_out=args.json_out,
        wait_ms=args.wait_ms,
        full_page=not args.above_the_fold,
    )


if __name__ == "__main__":
    raise SystemExit(main())
