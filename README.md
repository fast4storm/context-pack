# context-pack

A zero-dependency Python CLI tool that turns any local repository into a clean, structured, token-counted Markdown file ready to paste into ChatGPT, Claude, Gemini, or Codex.

## Why?
When working with LLMs on multi-file projects, manually copying files and folder structures wastes time and context window. `context-pack` automatically:
- Generates an ASCII directory tree
- Ignores noise (`node_modules`, `.git`, `__pycache__`, binaries, lockfiles)
- Wraps every source file in syntax-highlighted Markdown blocks
- Estimates total token count before you paste

## Quick Start

Run directly with Python (no `pip install` needed):

```bash
python context_pack.py /path/to/your/project -o CONTEXT.md
