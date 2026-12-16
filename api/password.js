import crypto from 'node:crypto';
import { api, readJson, send, requireUser, loadState, saveState, checkPassword, hashPassword, sessionCookie, HttpError } from './_lib.js';

// POST {current, password}         -> change your own password (current password required).
// POST {user}  (admins only)       -> reset another user's password; the system generates a new one
//                                     and returns it once so the admin can pass it on.
// Changing a password logs that account out everywhere else (ver++); the caller stays logged in.
const MIN_LEN = 6;
const ALPHABET = 'abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'; // no look-alikes (0/O, 1/l/I)
const generate = (n = 10) => Array.from({ length: n }, () => ALPHABET[crypto.randomInt(ALPHABET.length)]).join('');

export default api(['POST'], async (req, res) => {
  const me = await requireUser(req);
  const { current, password, user } = await readJson(req);
  const state = await loadState();
  const self = state.users[me];
  const target = String(user || me).trim().toLowerCase();

  let pw;
  if (target === me) {
    if (!current || !checkPassword(String(current), self.hash)) throw new HttpError(400, 'Mevcut şifreniz hatalı.');
    pw = String(password || '');
    if (pw.length < MIN_LEN) throw new HttpError(400, `Yeni şifre en az ${MIN_LEN} karakter olmalı.`);
  } else {
    if (self.role !== 'admin') throw new HttpError(403, 'Başka bir kullanıcının şifresini sıfırlama yetkiniz yok.');
    pw = generate();
  }
  const t = Object.prototype.hasOwnProperty.call(state.users, target) ? state.users[target] : null;
  if (!t) throw new HttpError(404, 'Böyle bir kullanıcı yok.');

  t.hash = hashPassword(pw);
  t.ver = (t.ver || 0) + 1;
  delete state.locks['u:' + target];
  await saveState(state);

  if (target === me) return send(res, 200, { ok: true, user: me }, { 'Set-Cookie': sessionCookie(me, t.ver) });
  send(res, 200, { ok: true, user: target, password: pw });
});
