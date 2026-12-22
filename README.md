# FREONTO — free font library for picking commercial-use fonts

A browser app for choosing fonts for your other projects: 3,080 families, all licensed for
commercial use (1,969 from Google Fonts, 428 more from Fontsource, 64 Fontshare fonts under the
ITF Free Font License and 495 from Font Library under OFL, MIT, Apache, CC0, public domain or
Bitstream Vera, plus 124 fonts served straight from foundries' GitHub repos (OFL, MIT or
CC0)). Filter, preview, tag, collect fonts into lists, export them, and try them
together on a paper space. A single-user tool, not a font host.

See `docs/PROJECT_SUMMARY.txt` for the current state (objective, scope, current state, recent
decisions, known limitations, next action) and `docs/PROJECT_PROGRESS.md` for what's being worked
on right now. This README stays a short pointer, not a duplicate of either.

- **Fonts tab:** filters (incl. a "Style and era" group: Modern, Modern serif, Deco and Moderne, Retro, Swiss, Bauhaus,
  Clean, ...; and a "Stylized looks" group: Stencil, Inline, Psychedelic, Western, Brutalist, Horror, Neon and 80s and
  more; and a "Serif or sans" group that tags every font except handwriting and script as Serif or Sans serif), grid and list views with a card size slider, preview controls (untick Preview text's "On" for short
  names-only cards: each font's name set in that font), your own tags with a quick
  tag/untag mode, collapsible font lists with JSON, CSS and Markdown export. "Hide saved fonts"
  hides everything already in a list; each list's Show box hides just that list's fonts. "Show lists only" (can't be on with
  Hide saved fonts) shows only fonts in lists whose Show box is ticked, still filtered by the left panel. 2,295 fonts (760 of them stylized display fonts) show by
  default; 773 pixel, novelty, handwriting and non-Latin extras sit behind "Include extras".
- **Layouts tab:** paper space for text objects and pasted images, align, grid/snap, groups,
  lock, opacity, unlimited undo/redo, saved layouts in groups.
- **Dev mode:** add `?dev=1` to the URL (always on for localhost and file://). Opens the
  workspace dev panel (vendored from `TEMPLATE_DEV_PANEL.html`, see `devpanel/`).

## How to run it

No build step. Either:

- **Locally:** double-click `index.html` (saves go to browser storage), or serve the folder with
  any static server.
- **Deployed:** import the repo into Vercel. It serves `index.html` at `/` and `api/*.js` as
  functions; no `vercel.json` needed. Set the environment variables below. Everything then saves
  to git.

Font previews need internet access to Google Fonts, cdn.jsdelivr.net, api.fontshare.com and
fontlibrary.org.

To rebuild the catalogue (Python 3, no extra packages): stage 1, `tools/build_catalogue.py`,
built the Google Fonts list (output kept as `tools/sources/google-fonts.json`) but reads hardcoded
`/tmp/fv/...` inputs from the original session, so it isn't runnable as-is; start from the kept
JSON instead. Then run
`python3 tools/build_extra.py tools/sources/google-fonts.json families.csv fonts.json`
(stage 2, other sources, Style tags, core/extras split), then regenerate `fonts.js` from
`fonts.json`. `families.csv` is google/fonts `tags/all/families.csv`.

## Saving (git-backed, same as HANDO / HANDY DANDIES)

On the deployed Vercel site everything saves to this repo, for every visitor, dev mode or not:

| What | File | Function |
|---|---|---|
| Font lists, your tags, layouts, layout groups | `data/app-data.json` | `api/app-data.js` |
| Images pasted into layouts | `data/images/<id>.webp` | `api/images.js` |
| Dev panel 💾 Save | `data/dev-panel-settings.json` | `api/save-settings.js` |

Reads are always fresh (`no-store`, raw Contents API, no CDN). App edits are committed about a
second after you stop changing things; the badge in the header shows "Saving to git…",
"Saved to git", or a red error. If the first load from git fails, the page refuses to save (so
it can never overwrite the repo with empty data) and asks you to reload.

Browser storage (localStorage / IndexedDB) is only used when there is no server at all: opening
`index.html` from disk or from a plain static server.

### Vercel environment variables

- `GITHUB_TOKEN`: fine-grained token with Contents read and write on `LeisHo/Freonto`.
- `DEV_PANEL_SAVE_SECRET`: the workspace-wide shared anti-abuse token, which must match
  `SAVE_SECRET` in `index.html` (it ships in the client by design; see the template's note).
- Optional: `GITHUB_REPO` (default `LeisHo/Freonto`), `GITHUB_BRANCH` (default `main`).

No `vercel.json` is needed: Vercel serves `index.html` at `/` and `api/*.js` as functions.

## Project structure

```
FREONTO/
├── index.html               the whole app (see docs/CODE_SUMMARY.txt)
├── fonts.js / fonts.json    generated font catalogue
├── devpanel/                vendored dev panel template (edits marked FREONTO)
├── api/                     Vercel functions for git saving (_github.js = helpers, not a route)
├── data/                    written by the live site: app-data.json, images/, dev-panel-settings.json
├── tools/                   catalogue build scripts + sources/ (cached source lists)
└── docs/                    PROJECT_SUMMARY.txt, CODE_SUMMARY.txt, PROJECT_PROGRESS.md,
                             CHANGELOG.txt, HANDOFF.md
```

This doesn't follow the full workspace skeleton (no `src/`, `scripts/`, `data/raw`); see the
exception in `CLAUDE.md`.

## Known limitations

See `docs/PROJECT_SUMMARY.txt`'s Known Limitations section for the current, maintained list.

## Roadmap

No formal roadmap is tracked separately. See `docs/PROJECT_PROGRESS.md` for what's currently
being worked on and what's next, and `docs/CHANGELOG.txt` for the full history.
