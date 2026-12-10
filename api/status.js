import { api, send, requireUser, commitStatus, HttpError } from './_lib.js';

// GET ?sha=<commit> -> {state: pending|success|failure|error|unknown}  (Vercel deploy status)
export default api(['GET'], async (req, res) => {
  await requireUser(req);
  const sha = new URL(req.url, 'http://x').searchParams.get('sha') || '';
  if (!/^[0-9a-f]{7,40}$/.test(sha)) throw new HttpError(400, 'Geçersiz istek.');
  send(res, 200, { state: await commitStatus(sha) });
});
