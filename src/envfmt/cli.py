from __future__ import annotations

import argparse
import sys
from pathlib import Path

from envfmt.formatter import format_text, format_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="envfmt",
        description="Format .env files with consistent casing, quoting, and sorting.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".env",
        help="Input .env file path (default: .env)",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Write formatted output to this file instead of stdout",
    )
    parser.add_argument(
        "--no-sort",
        dest="sort",
        action="store_false",
        help="Preserve original key order",
    )
    parser.add_argument(
        "--no-lowercase",
        dest="lowercase_keys",
        action="store_false",
        help="Do not lowercase keys",
    )
    parser.add_argument(
        "--drop-empty",
        action="store_true",
        help="Drop assignments with empty values",
    )
    parser.add_argument(
        "--drop-blank",
        action="store_true",
        help="Drop blank lines",
    )
    parser.add_argument(
        "--drop-comments",
        action="store_true",
        help="Drop comment lines",
    )
    parser.add_argument(
        "-i",
        "--in-place",
        action="store_true",
        help="Rewrite the input file in place",
    )
    parser.add_argument(
        "--diff",
        action="store_true",
        help="Show a diff of the changes instead of rewriting",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    path = Path(args.path)
    if not path.exists():
        print(f"envfmt: {path}: No such file", file=sys.stderr)
        return 1

    original = path.read_text(encoding="utf-8")
    formatted = format_text(
        original,
        sort=args.sort,
        lowercase_keys=args.lowercase_keys,
        drop_empty=args.drop_empty,
        drop_blank=args.drop_blank,
        drop_comments=args.drop_comments,
    )

    if args.in_place:
        path.write_text(formatted, encoding="utf-8")
        return 0

    if args.diff:
        if original == formatted:
            return 0
        import difflib

        diff = "".join(
            difflib.unified_diff(
                original.splitlines(keepends=True),
                formatted.splitlines(keepends=True),
                fromfile=str(path),
                tofile=str(path) + " (formatted)",
            )
        )
        print(diff, end="")
        return 1 if original != formatted else 0

    if args.output:
        Path(args.output).write_text(formatted, encoding="utf-8")
    else:
        print(formatted, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
