// Shared helpers for the ELBRUS content panel API (Vercel Node functions).
// Files starting with "_" are not deployed as their own endpoints.
import crypto from 'node:crypto';

// ---------------------------------------------------------------- config
export const CFG = {
  repo: process.env.GITHUB_REPO || 'bsude621-cyber/elbrus-fulfillment-website',
  branch: process.env.GITHUB_BRANCH || 'main',
  token: process.env.GITHUB_TOKEN || '',
  stateVar: process.env.PANEL_STATE_VAR || 'PANEL_STATE',
  // SESSION_SECRET is optional: without it the signing key is derived from GITHUB_TOKEN
  // (rotating the token then simply logs everyone out).
  secret: process.env.SESSION_SECRET || (process.env.GITHUB_TOKEN
    ? crypto.createHash('sha256').update('elbrus-panel-session:' + process.env.GITHUB_TOKEN).digest('hex') : ''),
  siteUrl: (process.env.SITE_URL || 'https://elbrus-fl.com').replace(/\/$/, ''),
  emails: (process.env.PANEL_EMAILS || '').split(',').map(s => s.trim().toLowerCase()).filter(Boolean),
  dev: process.env.PANEL_DEV === '1',
};
export const MAX_FAILS = 3;
export const LOCK_MS = 10 * 60 * 1000;
export const SESSION_MS = 8 * 60 * 60 * 1000;
export const RESET_MS = 60 * 60 * 1000;
export const CONTENT_FILES = ['iletisim', 'fiyatlar', 'sss', 'anasayfa', 'rakamlar', 'hizmetler', 'kimler-icin', 'hakkimizda'];

export function configProblem() {
  if (!CFG.token) return 'GITHUB_TOKEN ayarlanmamış.';
  if (!CFG.secret || CFG.secret.length < 32) return 'SESSION_SECRET ayarlanmamış.';
  if (!CFG.emails.length) return 'PANEL_EMAILS ayarlanmamış.';
  return null;
}

// ---------------------------------------------------------------- http
export async function readJson(req) {
  if (req.body !== undefined && req.body !== null && req.body !== '') {
    return typeof req.body === 'string' ? JSON.parse(req.body) : req.body;
  }
  const chunks = [];
  let size = 0;
  for await (const c of req) {
    size += c.length;
    if (size > 6 * 1024 * 1024) throw new HttpError(413, 'İstek çok büyük.');
    chunks.push(c);
  }
  const raw = Buffer.concat(chunks).toString('utf8');
  return raw ? JSON.parse(raw) : {};
}

export class HttpError extends Error {
  constructor(status, message, extra = {}) { super(message); this.status = status; this.extra = extra; }
}

export function send(res, status, data, headers = {}) {
  res.statusCode = status;
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  for (const [k, v] of Object.entries(headers)) res.setHeader(k, v);
  res.end(JSON.stringify(data));
}

// Wraps a handler: method check, same-origin JSON requests only, uniform errors.
export function api(methods, fn) {
  return async (req, res) => {
    try {
      if (!methods.includes(req.method)) throw new HttpError(405, 'Desteklenmeyen istek.');
      if (req.method !== 'GET') {
        const ct = String(req.headers['content-type'] || '');
        if (!ct.includes('application/json')) throw new HttpError(415, 'Geçersiz istek.');
        const origin = req.headers.origin;
        const host = req.headers['x-forwarded-host'] || req.headers.host;
        if (origin && host && new URL(origin).host !== host) throw new HttpError(403, 'Geçersiz kaynak.');
      }
      const problem = configProblem();
      if (problem) throw new HttpError(503, 'Panel henüz yapılandırılmadı: ' + problem);
      await fn(req, res);
    } catch (e) {
      if (e instanceof HttpError) return send(res, e.status, { error: e.message, ...e.extra });
      console.error(e);
      send(res, 500, { error: 'Beklenmeyen bir hata oluştu. Lütfen tekrar deneyin.' });
    }
  };
}

export function clientIp(req) {
  const xf = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim();
  return xf || req.headers['x-real-ip'] || req.socket?.remoteAddress || 'unknown';
}

// ---------------------------------------------------------------- crypto
const b64u = buf => Buffer.from(buf).toString('base64url');
const hmac = data => crypto.createHmac('sha256', CFG.secret).update(data).digest('base64url');

export function sign(obj) {
  const body = b64u(JSON.stringify(obj));
  return body + '.' + hmac(body);
}
export function unsign(token) {
  if (typeof token !== 'string' || !token.includes('.')) return null;
  const [body, mac] = token.split('.');
  const good = hmac(body);
  if (mac.length !== good.length || !crypto.timingSafeEqual(Buffer.from(mac), Buffer.from(good))) return null;
  try { return JSON.parse(Buffer.from(body, 'base64url').toString('utf8')); } catch { return null; }
}

export function hashPassword(pw) {
  const salt = crypto.randomBytes(16);
  const hash = crypto.scryptSync(pw, salt, 64);
  return `scrypt$${b64u(salt)}$${b64u(hash)}`;
}
export function checkPassword(pw, stored) {
  if (!stored || !stored.startsWith('scrypt$')) {
    crypto.scryptSync(pw, 'x', 64); // keep timing similar
    return false;
  }
  const [, salt, hash] = stored.split('$');
  const want = Buffer.from(hash, 'base64url');
  const got = crypto.scryptSync(pw, Buffer.from(salt, 'base64url'), want.length);
  return crypto.timingSafeEqual(want, got);
}
export const randomId = () => crypto.randomBytes(18).toString('base64url');

// ---------------------------------------------------------------- session cookie
const COOKIE = 'elbrus_panel';
export function sessionCookie(email, ver) {
  const tok = sign({ e: email, v: ver, x: Date.now() + SESSION_MS });
  return `${COOKIE}=${tok}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=${SESSION_MS / 1000}`;
}
export const clearCookie = `${COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=0`;

export async function requireUser(req) {
  const raw = String(req.headers.cookie || '').split(/;\s*/).find(c => c.startsWith(COOKIE + '='));
  const data = raw && unsign(raw.slice(COOKIE.length + 1));
  if (!data || data.x < Date.now() || !CFG.emails.includes(data.e)) throw new HttpError(401, 'Oturum süresi doldu, lütfen tekrar giriş yapın.');
  const state = await loadState();
  const u = state.users[data.e];
  if (!u || (u.ver || 0) !== data.v) throw new HttpError(401, 'Oturum süresi doldu, lütfen tekrar giriş yapın.');
  return data.e;
}

// ---------------------------------------------------------------- GitHub
async function gh(path, opts = {}) {
  const r = await fetch(`https://api.github.com/repos/${CFG.repo}${path}`, {
    ...opts,
    headers: {
      Authorization: `Bearer ${CFG.token}`,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28',
      'User-Agent': 'elbrus-panel',
      ...(opts.body ? { 'Content-Type': 'application/json' } : {}),
    },
  });
  const text = await r.text();
  const data = text ? JSON.parse(text) : {};
  return { status: r.status, data };
}

export async function getFile(path) {
  const r = await gh(`/contents/${encodeURI(path)}?ref=${encodeURIComponent(CFG.branch)}`);
  if (r.status !== 200) throw new HttpError(502, 'İçerik okunamadı (GitHub ' + r.status + ').');
  return { sha: r.data.sha, text: Buffer.from(r.data.content, 'base64').toString('utf8') };
}

export async function putFile(path, base64, message, sha) {
  const body = { message, content: base64, branch: CFG.branch };
  if (sha) body.sha = sha;
  const r = await gh(`/contents/${encodeURI(path)}`, { method: 'PUT', body: JSON.stringify(body) });
  if (r.status === 409 || r.status === 422 && /sha/i.test(JSON.stringify(r.data))) {
    throw new HttpError(409, 'Bu içerik siz düzenlerken başka biri tarafından değiştirildi. Sayfayı yenileyip tekrar deneyin.');
  }
  if (r.status !== 200 && r.status !== 201) throw new HttpError(502, 'Kaydedilemedi (GitHub ' + r.status + ').');
  return { commit: r.data.commit.sha, sha: r.data.content.sha };
}

export async function commitStatus(sha) {
  const r = await gh(`/commits/${encodeURIComponent(sha)}/status`);
  if (r.status !== 200) return 'unknown';
  const s = (r.data.statuses || []).find(x => /vercel/i.test(x.context)) || (r.data.statuses || [])[0];
  return s ? s.state : 'pending';
}

// Panel state (password hashes, lockouts, reset nonces) lives in a GitHub Actions
// repository variable: not visible publicly, no extra database needed.
// Plain repo variable (GitHub Actions variable, not public). Returns '' if missing.
export async function readVar(name) {
  const r = await gh(`/actions/variables/${name}`);
  return r.status === 200 ? String(r.data.value || '').trim() : '';
}

export async function loadState() {
  const r = await gh(`/actions/variables/${CFG.stateVar}`);
  let st = {};
  if (r.status === 200) { try { st = JSON.parse(r.data.value); } catch { st = {}; } }
  else if (r.status !== 404) throw new HttpError(502, 'Panel durumu okunamadı (GitHub ' + r.status + ').');
  st.users = st.users || {};
  st.locks = st.locks || {};
  st._exists = r.status === 200;
  return st;
}
export async function saveState(st) {
  const now = Date.now();
  for (const [k, v] of Object.entries(st.locks)) if ((v.until || 0) < now && (v.last || 0) < now - LOCK_MS) delete st.locks[k];
  const { _exists, ...clean } = st;
  const body = JSON.stringify({ name: CFG.stateVar, value: JSON.stringify(clean) });
  const r = _exists
    ? await gh(`/actions/variables/${CFG.stateVar}`, { method: 'PATCH', body })
    : await gh(`/actions/variables`, { method: 'POST', body });
  if (r.status !== 204 && r.status !== 201) throw new HttpError(502, 'Panel durumu kaydedilemedi (GitHub ' + r.status + ').');
  st._exists = true;
}

// ---------------------------------------------------------------- mail
export async function sendMail(to, subject, text, opts = {}) {
  const { SMTP_PORT, SMTP_USER, SMTP_PASS, MAIL_FROM } = process.env;
  const SMTP_HOST = process.env.SMTP_HOST || 'smtp.gmail.com';
  if (!SMTP_USER || !SMTP_PASS) {
    if (CFG.dev) { console.log(`[dev mail] to=${to}\n${subject}\n${text}`); return; }
    throw new HttpError(503, 'E-posta gönderimi henüz yapılandırılmadı. Site yöneticisiyle iletişime geçin.');
  }
  const nodemailer = (await import('nodemailer')).default;
  const port = Number(SMTP_PORT || 465);
  const t = nodemailer.createTransport({ host: SMTP_HOST, port, secure: port === 465, auth: { user: SMTP_USER, pass: SMTP_PASS } });
  await t.sendMail({ from: MAIL_FROM || `ELBRUS <${SMTP_USER}>`, to, subject, text, ...(opts.replyTo ? { replyTo: opts.replyTo } : {}) });
}
