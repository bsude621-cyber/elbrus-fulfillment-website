import { api, readJson, send, loadState, saveState, unsign, hashPassword, sessionCookie, CFG, HttpError } from './_lib.js';

// POST {token, password}. Sets the password from a reset link and signs the user in.
export default api(['POST'], async (req, res) => {
  const { token, password } = await readJson(req);
  const data = unsign(token);
  const bad = 'Bağlantı geçersiz veya süresi dolmuş. "Şifremi unuttum" ile yeni bağlantı isteyin.';
  if (!data || data.x < Date.now() || !CFG.emails.includes(data.e)) throw new HttpError(400, bad);
  const pw = String(password || '');
  if (pw.length < 8) throw new HttpError(400, 'Şifre en az 8 karakter olmalı.');

  const state = await loadState();
  const u = state.users[data.e];
  if (!u || !u.resetNonce || u.resetNonce !== data.n) throw new HttpError(400, bad);
  u.hash = hashPassword(pw);
  u.ver = (u.ver || 0) + 1;           // signs out every other open session
  delete u.resetNonce;
  delete state.locks['u:' + data.e];
  await saveState(state);
  send(res, 200, { ok: true, email: data.e }, { 'Set-Cookie': sessionCookie(data.e, u.ver) });
});
