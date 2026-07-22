# ADR-003 — Textual TUI replaces Typer CLI

| Field | Value |
|-------|-------|
| Status | **Accepted** |
| Date | 2026-07-22 |
| Initiative | [INIT-INTENTIFIER-002](../product/INIT-INTENTIFIER-002.md) |

## Context

INIT-INTENTIFIER-001 delivered a Typer CLI with Rich tables. Product direction is now a **TUI-only** user surface: no command-line subcommands for classify/batch. Domain library APIs must remain for the UI and for unit tests. Live verify must not depend on Typer CliRunner.

## Decision

1. Adopt **Textual** as the **sole** user-facing interface (built on Rich; Pilot/headless for verify).
2. **Remove** the Typer CLI (`type` / `select` / `random` / `batch` and Rich one-shot tables) by INIT-002 closure (W5).
3. Entrypoint: `intentifier` / `python -m intentifier` launches the Textual app (no required `tui` subcommand).
4. TUI screens call existing domain APIs only (`classify`, `run_batch`, `append_run`, Settings, banks) — no duplicate scoring paths.
5. Replace CLI-oriented verify scripts with Textual Pilot/headless verifies; keep domain verifies that call library APIs directly.

## Consequences

- New dependency: `textual` (pin with existing `rich`).
- New package area: `src/intentifier/tui/`; retire or gut `cli.py` Typer app.
- `verify_cli_classify_paths` and CLI-driven batch verify paths are **migrated or removed**.
- Web UI remains out of scope.
- Non-interactive automation is **library + Pilot**, not a second CLI.

## Alternatives considered

| Option | Why not |
|--------|---------|
| Keep Typer for scripts/verify | Rejected — product wants TUI only |
| Rich Live only | Not a full app model (screens/navigation/focus) |
| prompt_toolkit / urwid | Weaker overlap with Rich; harder Pilot story |
| Web UI | Explicit non-goal |
