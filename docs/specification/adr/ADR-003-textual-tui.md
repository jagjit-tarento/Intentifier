# ADR-003 — Textual TUI as interactive surface

| Field | Value |
|-------|-------|
| Status | **Proposed** (accept in INIT-INTENTIFIER-002 W0) |
| Date | 2026-07-21 |
| Initiative | [INIT-INTENTIFIER-002](../product/INIT-INTENTIFIER-002.md) |

## Context

INIT-INTENTIFIER-001 delivered a Typer CLI with Rich tables for type / select / random / batch. Interactive exploration (browsing the sentence bank, watching batch progress) is awkward as one-shot commands. A full-screen TUI was explicitly out of scope for v1 and is now requested.

Domain logic (`classify`, `run_batch`, TSV logging) must not fork. Live verify and scripts still need a non-interactive entrypoint.

## Decision

1. Adopt **Textual** for the interactive UI (built on Rich; supports headless/Pilot testing).
2. Keep the **Typer CLI** subcommands as the automation and verify surface.
3. Expose TUI via `intentifier tui` (W1); optionally make bare `intentifier` open the TUI when stdin is a TTY (W5).
4. TUI screens call existing domain APIs only — no duplicate classify/batch implementations.

## Consequences

- New dependency: `textual` (version-pin with existing `rich`).
- New package area: `src/intentifier/tui/`.
- Verify grows Textual Pilot / headless scripts; INIT-001 CLI verifies remain mandatory.
- Web UI remains out of scope.

## Alternatives considered

| Option | Why not |
|--------|---------|
| Rich Live only | Not a full app model (screens/navigation/focus) |
| prompt_toolkit / urwid | Weaker overlap with existing Rich stack; harder Pilot story |
| Replace Typer entirely | Breaks scripted verify and CI-like runs |
| Web UI | Explicit non-goal |
