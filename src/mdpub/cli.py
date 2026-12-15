"""Command-line interface for Markdown Publishing Engine."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .api import ConversionError, ConversionRequest, analyze_markdown, check_pdf, convert, doctor, list_profiles


class JsonAwareParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        if "--format" in sys.argv and "json" in sys.argv:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            print(json.dumps({"schema_version": "1", "kind": "error", "code": "CLI_ARGUMENT_INVALID",
                              "message": message, "detail": "", "hint": "Run 'mdpub --help' for usage."},
                             ensure_ascii=False, sort_keys=True))
        else:
            super().error(message)
        raise SystemExit(2)


def _emit(value, machine: bool) -> None:
    if machine:
        print(json.dumps(value, ensure_ascii=False, sort_keys=True))
    elif isinstance(value, dict) and value.get("kind") == "markdown-analysis":
        structure = value["structure"]
        print(f"Markdown input: {value['source']}")
        print(f"{value['lines']} lines, {value['bytes']} bytes, {len(value['headers'])} headings")
        print("Structure: " + ", ".join(f"{key}={count}" for key, count in structure.items() if count))
    elif isinstance(value, dict) and value.get("kind") == "pdf-check":
        print(f"PDF check passed: {value['pages']} pages, {len(value['fonts'])} fonts")
        print(f"SHA-256: {value['sha256']}")
    else:
        print(json.dumps(value, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = JsonAwareParser(prog="mdpub", description="Convert Markdown documents to designed PDFs.")
    commands = parser.add_subparsers(dest="command", required=True)
    cv = commands.add_parser("convert", help="Analyze and render Markdown to PDF")
    cv.add_argument("source", type=Path)
    cv.add_argument("-o", "--output", type=Path)
    cv.add_argument("--profile", "--type", dest="profile")
    cv.add_argument("--layout")
    cv.add_argument("--paper", choices=("white", "tinted"), default="tinted")
    cv.add_argument("--sidenotes", choices=("right", "outer"), default="right")
    cv.add_argument("--font-path", type=Path, action="append", default=[])
    cv.add_argument("--format", choices=("text", "json"), default="text")
    source = commands.add_parser("inspect", help="Analyze Markdown input structure")
    source.add_argument("source", type=Path)
    source.add_argument("--format", choices=("text", "json"), default="text")
    pdf = commands.add_parser("check", help="Check an existing PDF output")
    pdf.add_argument("pdf", type=Path)
    pdf.add_argument("--format", choices=("text", "json"), default="text")
    doc = commands.add_parser("doctor", help="Check build tools and fonts")
    doc.add_argument("--profile")
    doc.add_argument("--layout")
    doc.add_argument("--format", choices=("text", "json"), default="text")
    profiles = commands.add_parser("profiles", help="List registered profiles and layouts")
    profiles.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    machine = getattr(args, "format", "text") == "json"
    try:
        if args.command == "convert":
            result = convert(ConversionRequest(args.source, args.output, args.profile, args.layout,
                                               args.paper, args.sidenotes, tuple(args.font_path)))
            payload = {"schema_version": "1", "kind": "conversion-result", **result.to_dict()}
        elif args.command == "inspect":
            payload = analyze_markdown(args.source)
        elif args.command == "check":
            payload = check_pdf(args.pdf)
        elif args.command == "doctor":
            payload = doctor(args.profile, args.layout)
        else:
            payload = list_profiles()
        _emit(payload, machine)
        return 0
    except ConversionError as exc:
        if machine:
            print(json.dumps({"schema_version": "1", "kind": "error", **exc.to_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"{exc.code}: {exc.message}", file=sys.stderr)
            if exc.detail: print(exc.detail, file=sys.stderr)
            if exc.hint: print(f"Hint: {exc.hint}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as exc:
        err = ConversionError("OPERATION_FAILED", str(exc))
        if machine:
            print(json.dumps({"schema_version": "1", "kind": "error", **err.to_dict()}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"{err.code}: {err.message}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
