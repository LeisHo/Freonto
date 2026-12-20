// Shared GitHub Contents API helpers for Freonto's Vercel functions
// (api/app-data.js, api/images.js). Same mechanism and environment variables
// as api/save-settings.js (the HANDO / HANDY DANDIES dev panel Save):
//   GITHUB_TOKEN            - fine-grained PAT, contents:read+write on this repo
//   DEV_PANEL_SAVE_SECRET   - shared anti-abuse token; must match the client's copy (writes only)
// Optional: GITHUB_REPO (default "LeisHo/Freonto"), GITHUB_BRANCH (default "main").
// Files prefixed with "_" are not exposed as routes by Vercel.

const DEFAULT_REPO = 'LeisHo/Freonto';
const DEFAULT_BRANCH = 'main';

function config(req, res, { write }) {
    const token = process.env.GITHUB_TOKEN;
    const secret = process.env.DEV_PANEL_SAVE_SECRET;
    const missing = [];
    if (!token) missing.push('GITHUB_TOKEN');
    if (write && !secret) missing.push('DEV_PANEL_SAVE_SECRET');
    if (missing.length) {
        res.status(500).json({ ok: false, error: `Server not configured - missing: ${missing.join(', ')}` });
        return null;
    }
    if (write && req.headers['x-dev-panel-secret'] !== secret) {
        res.status(401).json({ ok: false, error: 'Unauthorized' });
        return null;
    }
    const repo = process.env.GITHUB_REPO || DEFAULT_REPO;
    const branch = process.env.GITHUB_BRANCH || DEFAULT_BRANCH;
    const headers = {
        Authorization: `Bearer ${token}`,
        Accept: 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28',
        'Content-Type': 'application/json',
    };
    const urlFor = (path) => `https://api.github.com/repos/${repo}/contents/${path.split('/').map(encodeURIComponent).join('/')}`;
    const refQ = `?ref=${encodeURIComponent(branch)}`;

    async function shaOf(path) {
        const r = await fetch(urlFor(path) + refQ, { headers, cache: 'no-store' });
        if (r.status === 404) return undefined;
        if (!r.ok) throw new Error(`GitHub lookup failed (${r.status}): ${await r.text()}`);
        return (await r.json()).sha;
    }
    // Raw media type: fresh data straight from the Contents API (up to 100MB), no
    // raw.githubusercontent.com CDN cache in between (the HANDY DANDIES 2026-10-04 fix).
    async function readRaw(path, binary) {
        const r = await fetch(urlFor(path) + refQ, { headers: { ...headers, Accept: 'application/vnd.github.raw+json' }, cache: 'no-store' });
        if (r.status === 404) return null;
        if (!r.ok) throw new Error(`GitHub read failed (${r.status}): ${await r.text()}`);
        return binary ? Buffer.from(await r.arrayBuffer()) : r.text();
    }
    // Writes a file; retries once with a fresh sha if another save landed in between (409/422).
    async function writeFile(path, buffer, message) {
        for (let attempt = 0; attempt < 3; attempt++) {
            const sha = await shaOf(path);
            const r = await fetch(urlFor(path), {
                method: 'PUT', headers,
                body: JSON.stringify({ message, content: buffer.toString('base64'), branch, ...(sha ? { sha } : {}) }),
            });
            if (r.ok) { const j = await r.json(); return j.commit && j.commit.sha; }
            if ((r.status === 409 || r.status === 422) && attempt < 2) continue;
            throw new Error(`GitHub commit failed (${r.status}): ${await r.text()}`);
        }
    }
    return { shaOf, readRaw, writeFile };
}

module.exports = { config };
