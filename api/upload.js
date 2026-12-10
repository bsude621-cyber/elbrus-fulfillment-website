import { api, readJson, send, requireUser, putFile, HttpError } from './_lib.js';

const TYPES = { 'image/webp': 'webp', 'image/png': 'png', 'image/jpeg': 'jpg' };

// POST {name, type, base64} -> commits assets/img/uploads/<name>, returns {path}
export default api(['POST'], async (req, res) => {
  const email = await requireUser(req);
  const { name, type, base64 } = await readJson(req);
  const ext = TYPES[type];
  if (!ext) throw new HttpError(400, 'Sadece JPG, PNG veya WEBP görsel yüklenebilir.');
  const buf = Buffer.from(String(base64 || ''), 'base64');
  if (!buf.length) throw new HttpError(400, 'Görsel boş.');
  if (buf.length > 3 * 1024 * 1024) throw new HttpError(413, 'Görsel 3 MB\'tan küçük olmalı.');
  const slug = String(name || 'gorsel').toLowerCase().replace(/\.[a-z0-9]+$/, '')
    .normalize('NFKD').replace(/[^\w-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'gorsel';
  const path = `assets/img/uploads/${Date.now()}-${slug}.${ext}`;
  await putFile(path, buf.toString('base64'), `Panel: görsel yüklendi ${path} (${email.split('@')[0]})`);
  send(res, 200, { path: '/' + path });
});
