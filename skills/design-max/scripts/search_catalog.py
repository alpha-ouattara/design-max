#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Design Max v2.4 — BM25 Design Intelligence Catalog Search (zero dependencies).

Adapted from UI UX Pro Max (MIT License, Next Level Builder) and enriched with
Ant Design v6 enterprise data (MIT License, Ant UED).
Queries 12 curated UI/UX catalogs (194 product profiles & reasoning rules, 194 palettes,
90 styles, 74 font pairings, 25 chart types, 156 UX guidelines, 34 landing patterns,
105 Phosphor icons, 20 motion presets, React performance, app interface) + 24 tech stacks.

Usage:
  python scripts/search_catalog.py "<query>" [--domain <domain>] [--max-results 3]
  python scripts/search_catalog.py "<query>" --stack <stack> [--max-results 3]
  python scripts/search_catalog.py "<query>" --design-system [-p "Project Name"] [--density 8] [--motion 5] [--variance 5]
  python scripts/search_catalog.py "<query>" --design-system --tokens css|dtcg
  python scripts/search_catalog.py "<query>" --design-system --persist -p "Project Name" --output-dir "."
"""

import argparse
import io
import json as json_module
import os
import sys

# Ensure internal _catalog sibling modules resolve regardless of invocation cwd
_CATALOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_catalog")
if _CATALOG_DIR not in sys.path:
    sys.path.insert(0, _CATALOG_DIR)

from core import (
    AVAILABLE_STACKS,
    CSV_CONFIG,
    MAX_RESULTS,
    RTL_LEVEL_CHOICES,
    UNTRUNCATED_COLS,
    search,
    search_stack,
)
from design_system import DataFileError, generate_design_system

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

TRUNCATE_AT = 300


def exit_with_error(error, json_payload=None):
    if json_payload is not None:
        print(json_module.dumps(json_payload, indent=2, ensure_ascii=False))
    print(f"Error: {error}", file=sys.stderr)
    sys.exit(1)


def format_output(result, full=False):
    if "error" in result:
        return f"Error: {result['error']}"

    output = []
    if result.get("stack"):
        output.append("## Design Max Catalog — Stack Guidelines")
        output.append(f"**Stack:** {result['stack']} | **Query:** {result['query']}")
    else:
        output.append("## Design Max Catalog — Search Results")
        domain_note = result["domain"]
        if result.get("auto_detected"):
            domain_note += " (auto-detected"
            if result.get("runner_up_domain"):
                domain_note += f", runner-up: {result['runner_up_domain']}"
            domain_note += ")"
        output.append(f"**Domain:** {domain_note} | **Query:** {result['query']}")
    output.append(f"**Source:** {result['file']} | **Found:** {result['count']} results\n")

    if result["count"] == 0:
        redirect = result.get("redirect")
        if redirect:
            output.append(
                f"This legacy style label is modeled in `{redirect['domain']}` as `{redirect['id']}`. "
                "Search that domain instead."
            )
            return "\n".join(output)
        output.append(
            "No matches found in the local catalog. Retry with broader keywords before using general defaults."
        )
        suggestions = result.get("suggestions") or []
        if suggestions:
            output.append(f"**Closest known terms:** {', '.join(suggestions)}")
        return "\n".join(output)

    for i, row in enumerate(result["results"], 1):
        output.append(f"### Result {i}")
        for key, value in row.items():
            value_str = str(value)
            if not full and key not in UNTRUNCATED_COLS and len(value_str) > TRUNCATE_AT:
                value_str = value_str[:TRUNCATE_AT] + "..."
            output.append(f"- **{key}:** {value_str}")
        output.append("")

    return "\n".join(output)


def _require_design_system(parser, args):
    if args.preview:
        parser.error("--preview requires --design-system")
    if args.lang is not None or args.direction is not None or args.ui_direction is not None:
        parser.error("--lang, --direction, and --ui-direction require --design-system")
    if args.tokens:
        parser.error("--tokens requires --design-system")

    design_system_only = [
        flag
        for flag, present in (
            ("--variance", args.variance is not None),
            ("--motion", args.motion is not None),
            ("--density", args.density is not None),
            ("--project-name", args.project_name is not None),
            ("--format", args.format is not None),
            ("--persist", args.persist),
            ("--page", args.page is not None),
            ("--output-dir", args.output_dir is not None),
            ("--force", args.force),
        )
        if present
    ]
    if design_system_only:
        verb = "requires" if len(design_system_only) == 1 else "require"
        parser.error(f"{', '.join(design_system_only)} {verb} --design-system")


def validate_args(parser, args):
    if args.domain and args.stack:
        parser.error("--domain cannot be combined with --stack; run separate queries")
    if args.design_system and args.domain:
        parser.error("--domain cannot be combined with --design-system; run a separate --domain query")
    if not args.design_system:
        _require_design_system(parser, args)
        return
    if args.page is not None and not args.persist:
        parser.error("--page requires --persist")
    if not args.persist and not args.preview:
        file_write_only = [
            flag
            for flag, present in (
                ("--output-dir", args.output_dir is not None),
                ("--force", args.force),
            )
            if present
        ]
        if file_write_only:
            verb = "requires" if len(file_write_only) == 1 else "require"
            parser.error(f"{', '.join(file_write_only)} {verb} --persist or --preview")


def main():
    parser = argparse.ArgumentParser(
        description="Design Max v2.4 — BM25 Design Intelligence Catalog Search"
    )
    parser.add_argument("query", help="Search query")
    parser.add_argument("--domain", "-d", choices=list(CSV_CONFIG.keys()), help="Search domain")
    parser.add_argument(
        "--rtl",
        nargs="?",
        const="all",
        choices=list(RTL_LEVEL_CHOICES),
        metavar="LEVEL",
        help="Filter style/product results by RTL compatibility (full, partial, caveats). Requires --domain style or product",
    )
    parser.add_argument(
        "--stack",
        "-s",
        choices=AVAILABLE_STACKS,
        help=f"Stack-specific guidelines. Available: {', '.join(AVAILABLE_STACKS)}",
    )
    parser.add_argument(
        "--max-results",
        "-n",
        type=int,
        choices=range(1, 21),
        default=None,
        metavar="1-20",
        help="Max results (default: 3)",
    )
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--full", action="store_true", help="Do not truncate long field values")
    parser.add_argument(
        "--design-system",
        "-ds",
        action="store_true",
        help="Generate complete design system recommendation from industry reasoning rules",
    )
    parser.add_argument("--project-name", "-p", type=str, default=None, help="Project name")
    parser.add_argument(
        "--format",
        "-f",
        choices=["ascii", "markdown"],
        default=None,
        help="Output format for design system (default: ascii)",
    )
    parser.add_argument("--persist", action="store_true", help="Persist design-system/<slug>/MASTER.md")
    parser.add_argument("--page", type=str, default=None, help="Create page override file")
    parser.add_argument("--output-dir", "-o", type=str, default=None, help="Output directory")
    parser.add_argument("--force", action="store_true", help="Overwrite existing persisted files")
    parser.add_argument("--preview", action="store_true", help="Write static preview.html")
    parser.add_argument("--lang", help="Preview language tag (e.g. fr, ar, he, zh-Hans)")
    parser.add_argument("--direction", choices=["ltr", "rtl"], help="Preview text direction")
    parser.add_argument("--ui-direction", choices=["ltr", "rtl"], help="Preview UI chrome direction")
    parser.add_argument(
        "--tokens",
        choices=["dtcg", "css"],
        default=None,
        help="Export design tokens as W3C DTCG JSON or CSS variables",
    )
    parser.add_argument("--variance", type=int, choices=range(1, 11), metavar="1-10", help="Variance dial (1-10)")
    parser.add_argument("--motion", type=int, choices=range(1, 11), metavar="1-10", help="Motion intensity dial (1-10)")
    parser.add_argument("--density", type=int, choices=range(1, 11), metavar="1-10", help="Visual density dial (1-10)")

    args = parser.parse_args()
    validate_args(parser, args)
    max_results = MAX_RESULTS if args.max_results is None else args.max_results

    if args.design_system:
        if args.rtl is not None:
            parser.error("--rtl is not supported with --design-system; use --domain style or product")
        if args.stack:
            print(
                f"note: --stack {args.stack} is ignored in --design-system mode; run a separate --stack query",
                file=sys.stderr,
            )
        try:
            result = generate_design_system(
                args.query,
                args.project_name,
                args.format or "ascii",
                persist=args.persist,
                page=args.page,
                output_dir=args.output_dir,
                variance=args.variance,
                motion=args.motion,
                density=args.density,
                force=args.force,
                preview=args.preview,
                token_format=args.tokens,
                lang=args.lang,
                direction=args.direction,
                ui_direction=args.ui_direction,
            )
        except DataFileError as exc:
            exit_with_error(str(exc), {"error": str(exc)} if args.json else None)

        if args.json:
            payload = {
                "design_system": result["design_system"],
                "persistence": result["persistence"],
            }
            if args.preview:
                payload["preview"] = result["preview"]
            if result.get("tokens") is not None:
                payload["tokens"] = result["tokens"]
            print(json_module.dumps(payload, indent=2, ensure_ascii=False))
        else:
            text = result["text"]
            if args.tokens:
                sys.stdout.write(text if text.endswith("\n") else text + "\n")
            else:
                print(text)

            if args.persist:
                persistence = result["persistence"] or {}
                persist_stream = sys.stderr if args.tokens else sys.stdout
                if persistence.get("status") == "skipped_exists":
                    print(f"[SKIP] {persistence.get('message', 'MASTER.md already exists.')}", file=persist_stream)
                else:
                    ds_dir = persistence.get("design_system_dir", "design-system/<project>")
                    print(f"[OK] Design system persisted to {ds_dir}/", file=persist_stream)
                    for f in persistence.get("created_files", []):
                        print(f"  - {f}", file=persist_stream)

            if args.preview:
                preview = result["preview"] or {}
                preview_stream = sys.stderr if args.tokens else sys.stdout
                if preview.get("status") == "skipped_exists":
                    print(f"[SKIP] {preview.get('message', 'preview.html already exists.')}", file=preview_stream)
                else:
                    print(f"[OK] Preview written: {preview.get('preview_file')}", file=preview_stream)

    elif args.stack:
        if args.rtl is not None:
            parser.error("--rtl cannot be combined with --stack; use --domain style or product")
        result = search_stack(args.query, args.stack, max_results)
        if result.get("error"):
            exit_with_error(result["error"], result if args.json else None)
        if args.json:
            print(json_module.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(format_output(result, full=args.full))

    else:
        try:
            result = search(args.query, args.domain, max_results, rtl=args.rtl)
        except ValueError as exc:
            parser.error(str(exc))
        if result.get("error"):
            exit_with_error(result["error"], result if args.json else None)
        if args.json:
            print(json_module.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(format_output(result, full=args.full))


if __name__ == "__main__":
    main()
