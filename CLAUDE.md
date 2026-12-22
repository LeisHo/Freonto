# FREONTO — Project Conventions

Free font library for picking commercially licensed fonts, tagging them, building font lists
and laying out type on a paper space. See `README.md` for features, saving and Vercel setup;
long-form docs live in `docs/` (`PROJECT_SUMMARY.txt`, `CODE_SUMMARY.txt`, `PROJECT_PROGRESS.md`,
`CHANGELOG.txt`, `HANDOFF.md`). Every change updates those docs and appends to `CHANGELOG.txt`.

Built on the workspace dev panel (§12): `devpanel/devpanel.js` and `devpanel/devpanel.css` are
verbatim copies of `.claude/TEMPLATE_DEV_PANEL.html`'s script and style, with project edits
marked `FREONTO` (Save goes to git, demo gallery removed, D/R keys ignore contenteditable,
Ctrl+Z yields to the Layouts tab). The template's markup is inlined at the end of `index.html`.
No UI Layout Engine (§13): single-page app with its own CSS grid layout.

## File map

- `index.html` — the whole app (Fonts tab, Layouts tab, git saving, dev wiring `FREONTO_DEV`).
- `fonts.js` / `fonts.json` — generated catalogue; rebuild with `tools/build_extra.py` (other sources, Style
  tags) from the kept `tools/sources/google-fonts.json`; `tools/build_catalogue.py` (stage 1)
  reads hardcoded `/tmp/fv/` inputs and is reference only. Font record `h:[src,id]` picks the loader
  (`fs` Fontsource via jsDelivr, `sh` Fontshare, `fl` Font Library, `gh` a foundry GitHub repo
  pinned to a commit, files from raw.githubusercontent.com with `gf` weight key -> file path and
  `gv` = variable; none = Google); `fm` maps
  weight keys to per-style family names for Font Library fonts — always go through `fontDecl()`.
- `api/app-data.js`, `api/images.js`, `api/save-settings.js`, `api/_github.js` — Vercel functions.
- `data/` — written by the live site (app data, images, dev settings). Expect auto-commits.

## Untouchable systems

None yet.

## Vocabulary

- **Core / extras** — every font has `x:1` if it's an extra (novelty, pixel, handwriting,
  non-Latin); extras hide unless "Include extras" is on.
- **Style and era** — the derived tag group (Modern, Modern serif, Deco and Moderne, Retro, Swiss, Bauhaus, Clean,
  ...), stored as `Style/<name>` first in each font's `t` tags. Modern serif uses the curated
  `MODERN_SERIF` name list in `build_extra.py` plus rules; Deco and Moderne uses the `DECO` name
  pattern, Art Deco/Nouveau theme tags, Didone display and `Deco` hints in `github.json`. Clean retro fonts are always core.
- **Stylized looks** — the `Look/<name>` tag group (31 tags: `Look/Stylized` plus Stencil, Inline,
  Psychedelic, Western, Brutalist, ...), from the `LOOKS` table in `build_extra.py` (Google theme tags + name
  patterns) and `Look/` hints in `github.json`. Stylized Latin display fonts are core.
- **Serif or sans** — the `Form/Serif` / `Form/Sans serif` tag group on every font except handwriting
  and script ones: Google's Sans/Serif/Slab sub-tags, then the category, then
  `tools/sources/serif-sans.json` (display/monospace fonts measured from the H glyph).
- **Site tags** — `tools/sources/site-tags.json`: tags matched from Font Library descriptions and
  GitHub README intros (`tags`), and Google parents of forks whose Google tags are inherited (`parent`).
  Added in `build_extra.py` before Style tags are derived.
- **Paper space** — a Layouts tab canvas; each has its own undo history.
- **Source codes** — `fs` Fontsource, `sh` Fontshare, `fl` Font Library, `gh` GitHub repo; no `h` = Google Fonts.
- **Hidden saved fonts** — `S.hideSaved` (global) or a list's `l.hidden` (its Show box off);
  computed into `HID` by `calcHid()`. The global switch never changes the per-list flags.
- **Show lists only** — `S.listsOnly`: grid shows only fonts in lists with Show ticked (`SHOWN`,
  `calcShown()`), filters still apply; mutually exclusive with `S.hideSaved`.
- **Names-only cards** — `S.ptOn` false (Preview text's On box unticked): each card shows only
  the font's name in that font; grid class `nmode`.
- **Dev mode** — `?dev=1`, localhost or file://; loads the dev panel.

## Known gotchas

- The live site commits `data/` often: fetch/pull before pushing.
- Dev panel settings are applied for every visitor by `applyDevValues()` without loading the
  panel; only Desktop values are applied (Mobile/Landscape independence is not wired yet).
- Text element controls are initialised from each element's real computed style when the panel
  builds, so an untouched control saves the current look rather than the template's defaults.

## Deliberate architecture exceptions

- Single `index.html` for app code on purpose (it started as a Claude page).
- Browser storage is only a no-server fallback; on Vercel, git is the only store.
- Folder skeleton (§11): no `src/`, `scripts/active|archive`, `data/raw|processed`. The app is
  flat at the root (single-file exception above), build scripts live in `tools/` and the live
  site owns `data/` (Vercel functions write fixed paths there). Moving `tools/` to
  `scripts/active/` is pending Leis's decision; don't move it without asking.
