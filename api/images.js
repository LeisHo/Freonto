// Images pasted or dropped into Freonto layouts, one git-tracked file each under
// data/images/. Ids are random and never reused, so a file never changes once
// written, which is why GET can be cached by the browser.
//
//   POST { id: "img-xxxx.webp", data: <base64> }  (header X-Dev-Panel-Secret) -> { ok }
//   GET  ?id=img-xxxx.webp -> the image bytes
//
// Vercel limits a request body to about 4.5 MB; the client shrinks images to fit.
// Environment variables: see api/_github.js.

const { config } = require('./_github');
const DIR = process.env.IMAGES_DIR || 'data/images';
const ID_RE = /^img-[a-z0-9]{4,40}\.(webp|jpg|png)$/;
const TYPES = { webp: 'image/webp', jpg: 'image/jpeg', png: 'image/png' };

module.exports = async (req, res) => {
    if (req.method !== 'POST' && req.method !== 'GET') {
        res.status(405).json({ ok: false, error: 'Method not allowed' });
        return;
    }
    const gh = config(req, res, { write: req.method === 'POST' });
    if (!gh) return;
    try {
        if (req.method === 'GET') {
            const id = req.query && req.query.id;
            if (!ID_RE.test(id || '')) { res.status(400).json({ ok: false, error: 'Bad id' }); return; }
            const buf = await gh.readRaw(`${DIR}/${id}`, true);
            if (!buf) { res.status(404).json({ ok: false, error: 'No such image' }); return; }
            res.setHeader('Content-Type', TYPES[id.split('.').pop()]);
            res.setHeader('Cache-Control', 'public, max-age=31536000, immutable');
            res.status(200).send(buf);
            return;
        }
        const body = req.body || {};
        if (!ID_RE.test(body.id || '') || typeof body.data !== 'string' || !body.data) {
            res.status(400).json({ ok: false, error: 'Needs { id, data }' });
            return;
        }
        const buf = Buffer.from(body.data, 'base64');
        if (!buf.length) { res.status(400).json({ ok: false, error: 'Empty image' }); return; }
        if (await gh.shaOf(`${DIR}/${body.id}`)) { res.status(200).json({ ok: true, existed: true }); return; }
        await gh.writeFile(`${DIR}/${body.id}`, buf, `Add layout image ${body.id}`);
        res.status(200).json({ ok: true });
    } catch (err) {
        res.status(500).json({ ok: false, error: String((err && err.message) || err) });
    }
};
