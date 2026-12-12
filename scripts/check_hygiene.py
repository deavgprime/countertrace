"""Verify repository hygiene, punctuation rules, and public-artifact safety."""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

FORBIDDEN_FILENAMES = {
    "REVIEW.md",
    "NOTES.md",
    ".DS_Store",
}

FORBIDDEN_PREFIXES = (
    "probe_",
)

FORBIDDEN_DIRS = {
    ".claude",
    ".vscode",
    "scratch",
}

PRIVATE_PATH_PATTERN = re.compile(
    r"(/Users/[A-Za-z0-9_.-]+|/home/[A-Za-z0-9_.-]+/)"
)
UNLINKED_TODO_PATTERN = re.compile(r"\b(?:TODO|FIXME)\b(?!\s*\(#\d+\))")
DASH_CHARS = ("\u2013", "\u2014")
TEXT_SUFFIXES = {
    ".py",
    ".md",
    ".yml",
    ".yaml",
    ".toml",
    ".json",
    ".txt",
    ".sh",
    ".go",
    ".cfg",
    ".ini",
}


def iter_tracked_files() -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        parts = rel.parts
        if ".git" in parts or ".venv" in parts or "__pycache__" in parts:
            continue
        if path.is_file():
            files.append(path)
    return files


def check_repo() -> list[str]:
    errors: list[str] = []
    for path in iter_tracked_files():
        rel = path.relative_to(ROOT)
        rel_str = rel.as_posix()

        if any(part in FORBIDDEN_DIRS for part in rel.parts):
            errors.append(f"{rel_str}: forbidden directory in repository")
        if path.name in FORBIDDEN_FILENAMES or path.name.startswith(FORBIDDEN_PREFIXES):
            errors.append(f"{rel_str}: forbidden scratch/review filename")

        if path.suffix not in TEXT_SUFFIXES and path.name not in {
            "Makefile",
            "Dockerfile",
            "LICENSE",
            "CODEOWNERS",
            ".editorconfig",
            ".gitattributes",
            ".gitignore",
        }:
            continue

        raw = path.read_bytes()
        if b"\r\n" in raw:
            errors.append(f"{rel_str}: CRLF line endings detected (use LF)")

        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue

        for lineno, line in enumerate(text.splitlines(), start=1):
            for ch in DASH_CHARS:
                if ch in line:
                    errors.append(f"{rel_str}:{lineno}: forbidden Unicode dash U+{ord(ch):04X}")
            if rel_str != "scripts/check_hygiene.py":
                if PRIVATE_PATH_PATTERN.search(line):
                    errors.append(f"{rel_str}:{lineno}: private local filesystem path detected")
                if UNLINKED_TODO_PATTERN.search(line):
                    errors.append(
                        f"{rel_str}:{lineno}: unlinked TODO/FIXME (link as TODO(#N))"
                    )

    return errors


def main() -> int:
    errors = check_repo()
    if errors:
        for err in errors:
            print(f"HYGIENE FAIL: {err}", file=sys.stderr)
        return 1
    print("Repository hygiene check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
