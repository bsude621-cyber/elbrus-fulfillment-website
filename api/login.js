import { api, readJson, send, clientIp, loadState, saveState, checkPassword, sessionCookie, MAX_FAILS, LOCK_MS, HttpError } from './_lib.js';

// POST {username, password}. Accounts live in the PANEL_STATE repo variable (hashed passwords).
// 3 wrong attempts (per username and per IP) -> locked for 10 minutes.
export default api(['POST'], async (req, res) => {
  const { username: rawUser, password } = await readJson(req);
  const username = String(rawUser || '').trim().toLowerCase();
  if (!username || !password) throw new HttpError(400, 'Kullanıcı adı ve şifre gerekli.');

  const state = await loadState();
  const now = Date.now();
  const keys = ['ip:' + clientIp(req), 'u:' + username];
  const locked = keys.map(k => state.locks[k]).filter(l => l && l.until > now);
  if (locked.length) {
    const wait = Math.ceil((Math.max(...locked.map(l => l.until)) - now) / 1000);
    throw new HttpError(429, 'Çok fazla hatalı deneme. Lütfen biraz bekleyin.', { retryAfter: wait });
  }

  const user = Object.prototype.hasOwnProperty.call(state.users, username) ? state.users[username] : null;
  if (user && user.hash && checkPassword(String(password), user.hash)) {
    keys.forEach(k => delete state.locks[k]);
    await saveState(state);
    return send(res, 200, { ok: true, user: username }, { 'Set-Cookie': sessionCookie(username, user.ver || 0) });
  }
  if (!user) checkPassword(String(password), null); // same timing as a real check

  let worst = 0, lockedNow = false;
  for (const k of keys) {
    const l = state.locks[k] || { fails: 0 };
    l.fails = (l.until && l.until <= now ? 0 : l.fails) + 1;
    l.last = now;
    delete l.until;
    if (l.fails >= MAX_FAILS) { l.until = now + LOCK_MS; l.fails = 0; lockedNow = true; }
    worst = Math.max(worst, l.fails);
    state.locks[k] = l;
  }
  await saveState(state);
  if (lockedNow) throw new HttpError(429, '3 kez hatalı giriş yapıldı. 10 dakika sonra tekrar deneyin.', { retryAfter: LOCK_MS / 1000 });
  throw new HttpError(401, 'Kullanıcı adı veya şifre hatalı.', { attemptsLeft: MAX_FAILS - worst });
});
