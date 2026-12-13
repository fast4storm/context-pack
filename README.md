# context-pack

[![PyPI version](https://img.shields.io/pypi/v/context-pack-cli.svg)](https://pypi.org/project/context-pack-cli/)
[![Python versions](https://img.shields.io/pypi/pyversions/context-pack-cli.svg)](https://pypi.org/project/context-pack-cli/)

A zero-dependency Python CLI tool that turns any local repository into a clean, structured, token-counted Markdown file ready to paste into ChatGPT, Claude, Gemini, or Codex.

## Why?
When working with LLMs on multi-file projects, manually copying files and folder structures wastes time and context window. `context-pack` automatically:
- Generates an ASCII directory tree
- Ignores noise (`node_modules`, `.git`, `__pycache__`, binaries, lockfiles)
- Wraps every source file in syntax-highlighted Markdown blocks
- Estimates total token count before you paste

## Installation

```bash
pip install context-pack-cli
```

## Quick Start

Run in any project directory:

```bash
context-pack . -o CONTEXT.md
```

## Options

| Flag | Default | Description |
| :--- | :--- | :--- |
| `path` | `.` | Path to the target repository |
| `-o`, `--output` | `CONTEXT.md` | Output Markdown file path |
| `--max-kb` | `200` | Skip files larger than N KB |
| `--ignore` | `[]` | Additional folder or file names to ignore |

### Example with flags

```bash
context-pack ./my-app -o prompt.md --max-kb 500 --ignore tests docs legacy.py
```

## License

MIT
