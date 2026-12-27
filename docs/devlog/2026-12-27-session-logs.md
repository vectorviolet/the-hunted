# Session logs and a Logs button
<!-- index | refs: #57 -->

**Date:** 2026-12-27 · **Area:** Tooling, UI · **Issue:** [#57](https://github.com/vectorviolet/the-hunted/issues/57)

## Context

The installed game has no console, so a crash on a friend's computer left nothing to look at.
pygamine 2.1.0 added session log files and a crash report
([ADR 0015](../../src/pygamine/docs/decisions/0015-session-logs-and-crash-report.md)). The owner
asked for a logs folder button in the settings. The Hunted had no settings page.

## Decision

The owner chose a Logs button in Settings. Claude proposed the layout: a SETTINGS button in the
main menu's bottom-left corner, mirroring the version label, that opens a page with LOGS and BACK.
The three centered buttons stay where they were, and no page's BACK lands on EXIT. Where there is
no logs folder to open (the browser build), neither button shows.

The desktop entry point starts the log and runs through `logs.run_guarded()`; the browser one only
starts the log, which then goes to the console. The game logs each match's start, rounds and end
(it has no saves and no settings values to log).

## Rejected alternatives

- A fourth centered button: EXIT, or the new button, would sit where the mode menu's BACK is, so
  a double-click on BACK could land on it.
- LOGS on the credits page: it needs no new page, but the engine's notice after a crash says
  "Logs: Settings > Logs".

## Result

<img src="img/57-main-menu.png" width="640">

<img src="img/57-settings.png" width="640">

## Revisit if

- The game gets real settings: they belong on this page.
