// Freonto's app data: font lists, your own tags, layouts and layout groups, and
// view preferences, kept in ONE git-tracked file (data/app-data.json) in this repo.
// Every visitor (dev mode or not) reads and writes it, so changes made on the
// deployed site are committed to git rather than kept in one browser.
//
//   GET   -> { ok, data: <app data object> | null }   (always fresh: no-store, raw Contents API)
//   POST  <app data object>  (header X-Dev-Panel-Secret) -> { ok, commitSha }
//
// Environment variables: see api/_github.js (same ones as api/save-settings.js).

const { config } = require('./_github');
const PATH = process.env.APP_DATA_FILE_PATH || 'data/app-data.json';

module.exports = async (req, res) => {
    if (req.method !== 'POST' && req.method !== 'GET') {
        res.status(405).json({ ok: false, error: 'Method not allowed' });
        return;
    }
    const gh = config(req, res, { write: req.method === 'POST' });
    if (!gh) return;
    res.setHeader('Cache-Control', 'no-store');
    try {
        if (req.method === 'GET') {
            const text = await gh.readRaw(PATH);
            res.status(200).json({ ok: true, data: text ? JSON.parse(text) : null });
            return;
        }
        const body = req.body;
        if (!body || typeof body !== 'object' || Array.isArray(body)) {
            res.status(400).json({ ok: false, error: 'Body must be a JSON object' });
            return;
        }
        const commitSha = await gh.writeFile(PATH, Buffer.from(JSON.stringify(body, null, 1) + '\n', 'utf-8'), 'Update app-data.json via Freonto save');
        res.status(200).json({ ok: true, commitSha });
    } catch (err) {
        res.status(500).json({ ok: false, error: String((err && err.message) || err) });
    }
};
