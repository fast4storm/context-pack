#!/usr/bin/env python3
"""
context-pack: Pack a local codebase into a single token-counted Markdown file for LLMs.
"""

import argparse
import os
from pathlib import Path

DEFAULT_IGNORES = {
    ".git", ".svn", ".hg", "node_modules", "__pycache__", ".venv", "venv",
    "env", "dist", "build", ".next", ".nuxt", "target", ".idea", ".vscode",
    ".DS_Store", "coverage", ".pytest_cache", ".mypy_cache"
}

BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".webp", ".pdf",
    ".zip", ".tar", ".gz", ".7z", ".exe", ".dll", ".so", ".dylib",
    ".pyc", ".pyo", ".woff", ".woff2", ".ttf", ".eot", ".mp3", ".mp4",
    ".sqlite", ".db", ".lock"
}


def estimate_tokens(text: str) -> int:
    # Fast approximation: ~4 characters per token for code/English
    return max(1, len(text) // 4)


def is_ignored(path: Path, root: Path, extra_ignores: set[str]) -> bool:
    rel_parts = path.relative_to(root).parts
    for part in rel_parts:
        if part in DEFAULT_IGNORES or part in extra_ignores:
            return True
    if path.is_file() and path.suffix.lower() in BINARY_EXTENSIONS:
        return True
    return False


def build_tree(root: Path, extra_ignores: set[str]) -> str:
    lines = [f"{root.name}/"]

    def _walk(current: Path, prefix: str = ""):
        entries = sorted(
            [e for e in current.iterdir() if not is_ignored(e, root, extra_ignores)],
            key=lambda x: (not x.is_dir(), x.name.lower())
        )
        for index, entry in enumerate(entries):
            connector = "└── " if index == len(entries) - 1 else "├── "
            lines.append(f"{prefix}{connector}{entry.name}{'/' if entry.is_dir() else ''}")
            if entry.is_dir():
                extension = "    " if index == len(entries) - 1 else "│   "
                _walk(entry, prefix + extension)

    _walk(root)
    return "\n".join(lines)


def pack_repository(root: Path, output_file: Path, max_file_kb: int, extra_ignores: set[str]):
    tree_str = build_tree(root, extra_ignores)
    collected_files = []
    skipped_large = []

    for path in sorted(root.rglob("*")):
        if not path.is_file() or is_ignored(path, root, extra_ignores):
            continue
        if path.resolve() == output_file.resolve():
            continue

        size_kb = path.stat().st_size / 1024
        if size_kb > max_file_kb:
            skipped_large.append(f"{path.relative_to(root)} ({size_kb:.1f} KB)")
            continue

        try:
            content = path.read_text(encoding="utf-8")
            rel_path = path.relative_to(root)
            lang = path.suffix.lstrip(".") or "text"
            collected_files.append((rel_path, lang, content))
        except UnicodeDecodeError:
            continue

    sections = [
        f"# Codebase Context: `{root.name}`\n",
        "## Directory Structure\n",
        f"```text\n{tree_str}\n```\n",
        "## File Contents\n"
    ]

    for rel_path, lang, content in collected_files:
        sections.append(f"### `{rel_path}`\n```{lang}\n{content}\n```\n")

    full_output = "\n".join(sections)
    output_file.write_text(full_output, encoding="utf-8")

    total_tokens = estimate_tokens(full_output)
    print(f"Packed {len(collected_files)} files into '{output_file}'")
    print(f"Estimated LLM tokens: ~{total_tokens:,}")
    if skipped_large:
        print(f"Skipped {len(skipped_large)} files exceeding {max_file_kb} KB.")


def main():
    parser = argparse.ArgumentParser(
        description="Pack a local codebase into a clean, token-counted Markdown file for LLMs."
    )
    parser.add_argument("path", nargs="?", default=".", help="Path to repository (default: current directory)")
    parser.add_argument("-o", "--output", default="CONTEXT.md", help="Output Markdown filename (default: CONTEXT.md)")
    parser.add_argument("--max-kb", type=int, default=200, help="Skip files larger than N KB (default: 200)")
    parser.add_argument("--ignore", nargs="*", default=[], help="Additional folder or file names to ignore")

    args = parser.parse_args()
    root = Path(args.path).resolve()

    if not root.exists() or not root.is_dir():
        print(f"Error: '{root}' is not a valid directory.")
        raise SystemExit(1)

    pack_repository(root, Path(args.output), args.max_kb, set(args.ignore))


if __name__ == "__main__":
    main()
