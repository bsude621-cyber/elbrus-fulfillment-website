import { api, readJson, send, requireUser, getFile, putFile, CONTENT_FILES, HttpError } from './_lib.js';

// GET ?file=iletisim  -> {data, sha}
// POST {file, data, sha} -> commits content/<file>.json, returns {commit, sha}
export default api(['GET', 'POST'], async (req, res) => {
  const email = await requireUser(req);
  if (req.method === 'GET') {
    const file = new URL(req.url, 'http://x').searchParams.get('file');
    if (!CONTENT_FILES.includes(file)) throw new HttpError(400, 'Bilinmeyen içerik.');
    const f = await getFile(`content/${file}.json`);
    return send(res, 200, { data: JSON.parse(f.text), sha: f.sha });
  }
  const { file, data, sha } = await readJson(req);
  if (!CONTENT_FILES.includes(file)) throw new HttpError(400, 'Bilinmeyen içerik.');
  if (!data || typeof data !== 'object' || Array.isArray(data)) throw new HttpError(400, 'Geçersiz içerik.');
  checkImages(data);
  const text = JSON.stringify(data, null, 2) + '\n';
  if (text.length > 300000) throw new HttpError(413, 'İçerik çok büyük.');
  const who = email.split('@')[0];
  const r = await putFile(`content/${file}.json`, Buffer.from(text, 'utf8').toString('base64'), `Panel: ${file} güncellendi (${who})`, sha);
  send(res, 200, r);
});

// image fields may only point at images inside the site
function checkImages(v, key = '') {
  if (Array.isArray(v)) return v.forEach(x => checkImages(x, key));
  if (v && typeof v === 'object') return Object.entries(v).forEach(([k, x]) => checkImages(x, k));
  if (/(photo|image)$/.test(key) && v && !/^\/assets\/img\/[\w\-./]+\.(webp|png|jpe?g)$/i.test(v)) {
    throw new HttpError(400, 'Geçersiz görsel yolu: ' + v);
  }
}
