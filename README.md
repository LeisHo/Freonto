# Freonto: free font library

A browser app for picking fonts for your apps. 1,904 Google Fonts families, all licensed for
commercial use (SIL OFL 1.1, Apache 2.0, Ubuntu Font Licence). 1,273 everyday fonts show by
default; 631 novelty, pixel, handwriting and non-Latin extras sit behind the "Include extras" filter.

- **Fonts tab:** filters, grid and list views, preview controls, your own tags (with a quick
  tag/untag mode), font lists with JSON, CSS and Markdown export.
- **Layouts tab:** paper space for text objects and pasted images, align, grid/snap, groups,
  lock, opacity, unlimited undo/redo, saved layouts in groups.
- **Dev mode:** add `?dev=1` to the URL (always on for localhost and file://). Opens the
  workspace dev panel (vendored from `TEMPLATE_DEV_PANEL.html`, see `devpanel/`).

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

## Files

- `index.html`: the app.
- `fonts.js`: the font catalogue (`window.FONTS`), `fonts.json`: same data as JSON.
- `devpanel/`: dev panel template CSS and JS (vendored, project edits marked `FREONTO`).
- `api/`: Vercel functions (`_github.js` holds shared helpers and is not a route).
- `tools/build_catalogue.py`: rebuilds the catalogue from npm `google-font-metadata` plus
  google/fonts `tags/all/families.csv`.
