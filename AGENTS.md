# AGENTS.md — Shirdal Coding & AI Assistant Guide

This repository contains **shirdal**, a transport-agnostic, context-first Python (>=3.11) framework for Telegram Bot API 10.5 and Native MTProto 2.0.

## Authoritative AI Context
- Read `docs/llms-full.txt` (or `docs/rules.md` + `docs/recipes.md`) before generating code using `shirdal`.
- All 113+ public symbols are exported at top-level: `from shirdal import Shirdal, Router, Context, F, ...`.
- Handlers take `(ctx: Context)` and reply via `await ctx.reply(...)` (never `message.answer(...)`).
- Wrap `F` comparisons in parentheses when combining with `&` or `|`: `(F.text == "a") | (F.text == "b")`.
- `text` is a `Filter` instance (checks non-empty text), not a callable; use `F.text == "..."` or `regex(...)`.

## Development & Verification Commands
- Run tests: `PYTHONPATH=src pytest`
- Verify AI docs match source: `PYTHONPATH=src python3 scripts/gen_ai_docs.py --check`
- Regenerate AI docs after editing public APIs: `PYTHONPATH=src python3 scripts/gen_ai_docs.py`
- Lint & type-check: `ruff check src tests && mypy src`
