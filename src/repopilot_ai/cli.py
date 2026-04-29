from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .orchestrator import RepoPilot
from .reporter import ReportRenderer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repopilot",
        description="Run a multi-agent repository maintenance scan.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan = subparsers.add_parser("scan", help="Scan a repository and generate a report.")
    scan.add_argument("path", type=Path, help="Repository or project path to scan.")
    scan.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Report output format.",
    )
    scan.add_argument("--output", type=Path, help="Write report to a file instead of stdout.")
    scan.add_argument(
        "--use-llm",
        action="store_true",
        help="Use the optional OpenAI adapter. Requires OPENAI_API_KEY and repopilot-ai[llm].",
    )
    return parser


def run_scan(args: argparse.Namespace) -> int:
    if not args.path.exists():
        print(f"Path does not exist: {args.path}", file=sys.stderr)
        return 2
    report = RepoPilot(args.path, use_llm=args.use_llm).run()
    renderer = ReportRenderer()
    if args.output:
        renderer.write(report, args.output, args.format)
        print(f"Wrote {args.format} report to {args.output}")
    elif args.format == "json":
        print(renderer.json(report))
    else:
        print(renderer.markdown(report))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "scan":
        return run_scan(args)
    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
