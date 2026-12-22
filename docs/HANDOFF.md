# FREONTO — Handoff Notes

A brand-new AI chat with no prior context should be able to read this file
(or `docs/PROJECT_PROGRESS.md`, which covers the same ground for what's
*currently* active) and pick up the project without rediscovering things
already settled. Update this when a real state change makes an existing
section stale — this isn't an append-only log; rewrite in place, the same
convention as `PROJECT_PROGRESS.md` (CLAUDE.md §4c).

## Current State

Freonto is a single-page font library (`index.html` + generated `fonts.js`)
with 3,080 commercial-use font families (2,295 core, 785 extras), a Fonts
tab (filters incl. Style, Stylized looks and Serif or sans tag groups, grid/list, names-only cards, tags, collapsible lists with hide/show, JSON/CSS/Markdown export) and a Layouts
tab (paper-space editor). It's deployed on Vercel from
github.com/LeisHo/Freonto (`main`) and saves everything to the repo through
`api/*.js`. Double-clicking `index.html` also works, with browser storage.

Tested: a Puppeteer run of the Fonts tab on 2026-12-20 (counts, grid columns,
filters, dialog, exports, no page errors) and font loading for Fontsource,
Fontshare, Font Library and the GitHub-hosted fonts in a real browser. One live save from the
deployed site is in git (278568b). Layouts features have no recorded test.

## Known Issues

None currently open. Limitations (untested image/dev saves on Vercel,
Desktop-only dev values, rule-based Style tags) are listed in
`docs/PROJECT_SUMMARY.txt`.

## Architecture Notes

- Read the project `CLAUDE.md` first, then `docs/CODE_SUMMARY.txt`.
- Leis's global rules apply: `J:\CLAUDE\PROJECTS\CLAUDE.md`, `Working_With_Me.md`,
  `Technical_Background.md` and `.claude/TEMPLATE_*`. Every change updates the
  docs in `docs/` and appends to `CHANGELOG.txt`; code is pushed before the
  separate docs commit.
- The live site auto-commits `data/`: always pull before pushing.
- Always set font-family via `fontDecl()`; never re-host font files.
- Cloud sessions can't reach jsDelivr, Fontshare or Font Library; test fonts
  in the device's browser.
- GitHub-hosted fonts (`gh`) load from raw.githubusercontent.com pinned to a
  commit; their list is `tools/sources/github.json`.

## Next Steps

Nothing pending on features. Housekeeping: confirm image and dev panel saves
live, decide `tools/` vs `scripts/active/`, sync the local folder. See
`docs/PROJECT_PROGRESS.md`.
