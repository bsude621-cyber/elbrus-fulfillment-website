import { api, readJson, send, requireUser, loadState, saveState, checkPassword, hashPassword, sessionCookie, HttpError } from './_lib.js';

// POST {current, password, user?}
// Everyone can change their own password (current password required).
// An admin (users[name].role === 'admin') can also set another user's password by passing `user`;
// the admin's own current password is still required.
// Changing a password logs that account out everywhere else (ver++); the caller stays logged in.
const MIN_LEN = 6;

export default api(['POST'], async (req, res) => {
  const me = await requireUser(req);
  const { current, password, user } = await readJson(req);
  const state = await loadState();
  const self = state.users[me];

  if (!current || !checkPassword(String(current), self.hash)) throw new HttpError(400, 'Mevcut şifreniz hatalı.');
  const pw = String(password || '');
  if (pw.length < MIN_LEN) throw new HttpError(400, `Yeni şifre en az ${MIN_LEN} karakter olmalı.`);

  const target = String(user || me).trim().toLowerCase();
  if (target !== me && self.role !== 'admin') throw new HttpError(403, 'Başka bir kullanıcının şifresini değiştirme yetkiniz yok.');
  const t = Object.prototype.hasOwnProperty.call(state.users, target) ? state.users[target] : null;
  if (!t) throw new HttpError(404, 'Böyle bir kullanıcı yok.');

  t.hash = hashPassword(pw);
  t.ver = (t.ver || 0) + 1;
  for (const k of Object.keys(state.locks)) if (k === 'u:' + target) delete state.locks[k];
  await saveState(state);

  const headers = target === me ? { 'Set-Cookie': sessionCookie(me, t.ver) } : {};
  send(res, 200, { ok: true, user: target }, headers);
});
