# FREONTO — Project Progress

**This is a live document, not a log.** It holds only the current picture —
what's being worked on right now, what's recently done, and what's next. It
does **not** accumulate a running history of every past session; that
history already lives in `CHANGELOG.txt` (the append-only, authoritative
record — see CLAUDE.md §4a/§4). When something here is finished and no
longer relevant to understand what's current, remove it from this file
rather than leaving it to pile up. Rewrite the sections below in place at
each real update — don't append a new dated block underneath the old one.

This doc functionally doubles as a handoff document (CLAUDE.md §4c): a
brand-new AI chat with no prior context should be able to read this file
alone and know exactly where the project currently stands, and pick up the
work seamlessly from there.

--------------------------------------------------------------------------------

## Currently working on

Nothing in progress — see What's next. (Updated 2026-12-20, after the
standard doc set was created.)

## Recently completed

- 2026-12-20: standard documentation set created from the workspace
  templates, with a catch-up history (`docs/`, README and CLAUDE.md reshaped).
- 2026-12-20, commit 6e2fe99: 2,905 fonts (Fontsource, Fontshare, Font
  Library added), "Style and era" tags incl. Modern/Retro/Swiss/Bauhaus,
  card size slider, tighter cards.
- 2026-12-20, commit 7dab2df: `?dev=1` dev panel and git-backed saving for
  every visitor on Vercel.
- 2026-12-20, commit 278568b: first save from the live site landed in git.

## What's next

1. Leis to confirm on the live site that pasted images and dev panel Save also
   commit (only an app-data save has been seen).
2. Leis to decide on the §11 folder skeleton: keep `tools/` as a stated
   exception, or move the build scripts to `scripts/active/`.
3. Sync the local `J:\CLAUDE\PROJECTS\FREEFONTO` folder fully with the repo
   (it lacks `tools/build_catalogue.py` and `.gitignore`), or clone the repo
   there.
4. Optional: refresh or retire the old "Free font library" Claude artifact.

## Open questions / blockers

- ETA History rows for Freonto work can't be appended from cloud sessions
  (the append script runs on the device). Needs a Remote Control session or a
  local run.
- Leis's local time zone isn't recorded (US Eastern INFERRED from a -0500
  commit offset); docs use UTC until confirmed.
