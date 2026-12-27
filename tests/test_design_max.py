#!/usr/bin/env python3
"""Automated regression test suite for Design Max v2.5 (zero external dependencies)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "design-max" / "scripts"
SCHEMAS = ROOT / "skills" / "design-max" / "schemas"
VISUALS = ROOT / "skills" / "design-max" / "references" / "visuals"
EVALS = ROOT / "evals"

sys.path.insert(0, str(SCRIPTS))
import audit_render  # noqa: E402
import preview_directions  # noqa: E402


def run_py(script: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


class TestAuditTokensAndSchema(unittest.TestCase):
    def test_valid_example_lock_approved(self):
        res = run_py(SCRIPTS / "audit_tokens.py", str(SCHEMAS / "design-lock.example.json"))
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Result: APPROVED", res.stdout)

    def test_valid_vespera_lock_approved(self):
        res = run_py(SCRIPTS / "audit_tokens.py", str(ROOT / "examples" / "vespera-dashboard" / "design-lock.json"))
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Result: APPROVED", res.stdout)

    def test_never_validate_empty_css(self):
        with tempfile.TemporaryDirectory() as td:
            css = Path(td) / "empty.css"
            css.write_text(":root { --foo: #123456; --bar: #abcdef; }\n", encoding="utf-8")
            res = run_py(SCRIPTS / "audit_tokens.py", str(css))
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
            self.assertIn("UNVERIFIED", res.stdout)
            self.assertNotIn("APPROVED", res.stdout)

    def test_unknown_color_key_suggests_alias_and_blocks(self):
        with tempfile.TemporaryDirectory() as td:
            bad = json.loads((SCHEMAS / "design-lock.example.json").read_text(encoding="utf-8"))
            bad["colors"]["background"] = bad["colors"].pop("bg_canvas")
            p = Path(td) / "design-lock.json"
            p.write_text(json.dumps(bad), encoding="utf-8")
            res = run_py(SCRIPTS / "audit_tokens.py", str(p))
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn("did you mean `bg_canvas`", res.stdout)
            self.assertIn("BLOCKED", res.stdout)

    def test_low_contrast_blocks(self):
        with tempfile.TemporaryDirectory() as td:
            bad = json.loads((SCHEMAS / "design-lock.example.json").read_text(encoding="utf-8"))
            bad["colors"]["text_secondary"] = "#CCCCCC"
            p = Path(td) / "design-lock.json"
            p.write_text(json.dumps(bad), encoding="utf-8")
            res = run_py(SCRIPTS / "audit_tokens.py", str(p))
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn("BLOCKED", res.stdout)

    def test_schema_file_valid_json(self):
        schema = json.loads((SCHEMAS / "design-lock.schema.json").read_text(encoding="utf-8"))
        self.assertIn("required", schema)
        self.assertIn("colors", schema["properties"])


class TestCheckRegressionNeverEmpty(unittest.TestCase):
    def test_empty_dir_returns_unverified(self):
        with tempfile.TemporaryDirectory() as td:
            res = run_py(SCRIPTS / "check_regression.py", td)
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
            self.assertIn("UNVERIFIED", res.stdout)
            self.assertNotIn("APPROVED", res.stdout)

    def test_vespera_baseline_passes(self):
        ex = ROOT / "examples" / "vespera-dashboard"
        res = run_py(
            SCRIPTS / "check_regression.py",
            str(ex),
            "--lock",
            str(ex / "design-lock.json"),
            "--verify",
            str(ex / ".design-baseline.json"),
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Result: APPROVED", res.stdout)


class TestAuditRenderEvaluation(unittest.TestCase):
    def test_catches_shrunk_svg_mobile_touch_overflow_and_contrast(self):
        broken_mobile = {
            "viewport": {"width": 390, "height": 844, "isMobile": True},
            "scrollWidth": 432,
            "overflowPx": 42,
            "counts": {
                "htmlTextChecked": 12,
                "svgTextChecked": 8,
                "touchTargetsChecked": 5,
                "contrastChecked": 14,
                "svgsChecked": 1,
            },
            "smallHtmlText": [],
            "smallSvgText": [
                {"el": 'text "Jan26"', "renderedPx": 6.2, "cssFontSize": 14.0, "ctmScale": 0.443, "severity": "FAIL"}
            ],
            "svgOverlaps": [{"a": 'text "Jan26"', "b": 'text "Feb26"', "overlapPct": 42}],
            "smallTouchTargets": [
                {"el": 'button "7J"', "width": 36.0, "height": 22.0, "requiredPx": 44.0, "severity": "FAIL"}
            ],
            "overflowingElements": [{"el": "div.kpi-card", "left": 210, "right": 432, "viewportWidth": 390}],
            "clippedText": [],
            "contrastFailures": [{"el": 'p.sub "text"', "ratio": 2.8, "minRatio": 4.5, "renderedPx": 13.0}],
            "contrastUncertain": 0,
        }
        passes, warnings, errors, checked = audit_render.evaluate_viewport_metrics("mobile", broken_mobile)
        self.assertGreater(checked, 0)
        joined = "\n".join(errors)
        self.assertIn("Horizontal page overflow", joined)
        self.assertIn("unreadable SVG label", joined)
        self.assertIn("colliding SVG text", joined)
        self.assertIn("below 44x44px", joined)
        self.assertIn("WCAG AA contrast failure", joined)

    def test_zero_checked_elements_produces_zero_passes(self):
        empty = {
            "viewport": {"width": 390, "height": 844, "isMobile": True},
            "scrollWidth": 390,
            "overflowPx": 0,
            "counts": {"htmlTextChecked": 0, "svgTextChecked": 0, "touchTargetsChecked": 0, "contrastChecked": 0},
        }
        passes, warnings, errors, checked = audit_render.evaluate_viewport_metrics("mobile", empty)
        self.assertEqual(checked, 0)
        self.assertEqual(len(passes), 0)

    def test_clean_mobile_passes(self):
        clean = {
            "viewport": {"width": 390, "height": 844, "isMobile": True},
            "scrollWidth": 390,
            "overflowPx": 0,
            "counts": {
                "htmlTextChecked": 10,
                "svgTextChecked": 6,
                "touchTargetsChecked": 4,
                "contrastChecked": 16,
                "svgsChecked": 1,
            },
            "smallHtmlText": [],
            "smallSvgText": [],
            "svgOverlaps": [],
            "smallTouchTargets": [],
            "overflowingElements": [],
            "clippedText": [],
            "contrastFailures": [],
            "contrastUncertain": 0,
        }
        passes, warnings, errors, checked = audit_render.evaluate_viewport_metrics("mobile", clean)
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(passes), 5)


class TestPreviewDirections(unittest.TestCase):
    def test_generates_preview_html_from_example(self):
        with tempfile.TemporaryDirectory() as td:
            out_html = Path(td) / "directions-preview.html"
            res = run_py(
                SCRIPTS / "preview_directions.py",
                "--spec",
                str(SCHEMAS / "directions.example.json"),
                "--out",
                str(out_html),
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            content = out_html.read_text(encoding="utf-8")
            self.assertIn("Direction A", content)
            self.assertIn("Direction B", content)
            self.assertIn("Direction C", content)

    def test_rejects_single_direction(self):
        with tempfile.TemporaryDirectory() as td:
            spec = json.loads((SCHEMAS / "directions.example.json").read_text(encoding="utf-8"))
            spec["directions"] = spec["directions"][:1]
            p = Path(td) / "one.json"
            p.write_text(json.dumps(spec), encoding="utf-8")
            res = run_py(SCRIPTS / "preview_directions.py", "--spec", str(p), "--out", str(Path(td) / "o.html"))
            self.assertEqual(res.returncode, 1)


class TestVisualReferencesAndBlindAB(unittest.TestCase):
    def test_four_annotated_pngs_exist(self):
        expected = [
            "ref-landing-good-bad.png",
            "ref-dashboard-mobile-good-bad.png",
            "ref-deck-slide-good-bad.png",
            "ref-document-good-bad.png",
        ]
        for fname in expected:
            p = VISUALS / fname
            self.assertTrue(p.exists(), f"Missing visual reference: {p}")
            self.assertGreater(p.stat().st_size, 10_000)

    def test_blind_ab_end_to_end(self):
        sample_png = VISUALS / "ref-landing-good-bad.png"
        with tempfile.TemporaryDirectory() as td:
            run_dir = Path(td) / "run1"
            r1 = run_py(EVALS / "blind_ab.py", "init", "--out", str(run_dir))
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)

            prompts = json.loads((EVALS / "prompts.json").read_text(encoding="utf-8"))["prompts"]
            self.assertEqual(len(prompts), 10)

            for p in prompts[:3]:
                for arm in ("baseline", "treatment"):
                    (run_dir / arm / p["id"] / "desktop.png").write_bytes(sample_png.read_bytes())

            r2 = run_py(EVALS / "blind_ab.py", "package", "--run", str(run_dir))
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertTrue((run_dir / "blind-pack" / "blind-vote.html").exists())
            key = json.loads((run_dir / "answer-key.json").read_text(encoding="utf-8"))["mapping"]
            self.assertEqual(len(key), 3)

            # Simulate 3 voters all preferring treatment
            votes_dir = run_dir / "votes"
            for idx in range(3):
                v_map = {}
                for pid, side_map in key.items():
                    win_side = "A" if side_map["A"] == "treatment" else "B"
                    v_map[pid] = {"readability": win_side, "hierarchy": win_side, "overall": win_side, "note": ""}
                (votes_dir / f"voter-{idx}.json").write_text(
                    json.dumps({"run": "run1", "voter": f"Testeur{idx}", "votes": v_map}),
                    encoding="utf-8",
                )

            r3 = run_py(EVALS / "blind_ab.py", "score", "--run", str(run_dir), "--votes", str(votes_dir))
            self.assertEqual(r3.returncode, 0, r3.stdout + r3.stderr)
            self.assertIn("100.0 %", r3.stdout)
            self.assertTrue((run_dir / "results.md").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
