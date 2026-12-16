import { SECTIONS, RU } from './schema.js';

const $ = (s, el = document) => el.querySelector(s);
// Turkish title + its Russian translation next to it (from schema.js RU)
const B = t => RU[t] ? `${t} / ${RU[t]}` : t; // button text: 'Türkçe / Русский'
const tr_ru = text => RU[text] ? [text, h('span', { class: 'ru', lang: 'ru' }, ' / ' + RU[text])] : [text];
const h = (tag, attrs = {}, ...kids) => {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'class') el.className = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const c of kids.flat()) if (c !== null && c !== undefined && c !== false) el.append(c.nodeType ? c : document.createTextNode(c));
  return el;
};

async function call(path, opts = {}) {
  const r = await fetch('/api/' + path, {
    credentials: 'same-origin',
    ...opts,
    headers: opts.body ? { 'Content-Type': 'application/json' } : {},
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  });
  let data = {};
  try { data = await r.json(); } catch { /* empty */ }
  return { status: r.status, ok: r.ok, data };
}

// ================================================================ auth screens
const auth = $('#auth'), app = $('#app');
const forms = { login: $('#login-form') };

function showView(name) {
  $('#boot').hidden = true;
  app.hidden = true;
  auth.hidden = false;
  for (const [k, f] of Object.entries(forms)) f.hidden = k !== name;
  const first = forms[name].querySelector('input');
  if (first) first.focus();
}
function msg(form, text, kind = 'err') {
  const m = form.querySelector('.msg');
  m.textContent = text || '';
  m.className = 'msg ' + (text ? kind : '');
}
let lockTimer = null;
function lockCountdown(form, seconds) {
  const btn = form.querySelector('button[type=submit]');
  clearInterval(lockTimer);
  const until = Date.now() + seconds * 1000;
  const tick = () => {
    const left = Math.max(0, Math.round((until - Date.now()) / 1000));
    if (!left) { clearInterval(lockTimer); btn.disabled = false; msg(form, ''); return; }
    btn.disabled = true;
    msg(form, `Çok fazla hatalı deneme. ${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')} sonra tekrar deneyebilirsiniz.`);
  };
  tick();
  lockTimer = setInterval(tick, 1000);
}

forms.login.addEventListener('submit', async e => {
  e.preventDefault();
  const f = forms.login, btn = f.querySelector('button[type=submit]');
  const username = f.username.value.trim(), password = f.password.value;
  if (!username || !password) return msg(f, 'Kullanıcı adınızı ve şifrenizi yazın.');
  btn.disabled = true; msg(f, '');
  const r = await call('login', { method: 'POST', body: { username, password } });
  btn.disabled = false;
  if (r.ok) { f.password.value = ''; return startApp(r.data.user); }
  if (r.status === 429 && r.data.retryAfter) return lockCountdown(f, r.data.retryAfter);
  let t = r.data.error || 'Giriş yapılamadı.';
  if (r.data.attemptsLeft !== undefined) t += ` Kalan deneme hakkı: ${r.data.attemptsLeft}.`;
  msg(f, t);
  f.password.value = '';
  f.password.focus();
});

// ---------------------------------------------------------------- password change / reset
const pwDialog = $('#pw-dialog'), pwForm = $('#pw-form');
let pwMe = '';
function pwMode() {
  const own = pwForm.user.value === pwMe;
  $('#pw-own').hidden = !own;
  $('#pw-reset-note').hidden = own;
  $('#pw-result').hidden = true;
  $('#pw-submit').textContent = B(own ? 'Kaydet' : 'Yeni şifre oluştur');
  $('#pw-cancel').textContent = B('Vazgeç');
  msg(pwForm, '');
}
$('#pw-open').addEventListener('click', async () => {
  pwForm.reset(); msg(pwForm, '');
  const r = await call('me');
  if (r.status === 401) return showView('login');
  const sel = pwForm.user, wrap = $('#pw-user-wrap');
  pwMe = r.data.user;
  const users = r.data.users || [pwMe];
  sel.replaceChildren(...users.map(u => h('option', { value: u }, u === pwMe ? `${u} (ben)` : u)));
  sel.value = pwMe;
  wrap.hidden = !r.data.admin || users.length < 2;
  pwMode();
  pwDialog.showModal();
  pwForm.current.focus();
});
pwForm.user.addEventListener('change', pwMode);
$('#pw-cancel').addEventListener('click', () => pwDialog.close());
$('#pw-copy').addEventListener('click', async () => {
  try { await navigator.clipboard.writeText($('#pw-new').textContent); $('#pw-copy').textContent = B('Kopyalandı ✓'); }
  catch { $('#pw-copy').textContent = B('Elle kopyalayın'); }
});
pwForm.addEventListener('submit', async e => {
  e.preventDefault();
  const f = pwForm, btn = $('#pw-submit');
  const own = f.user.value === pwMe;
  let body;
  if (own) {
    if (!f.current.value) return msg(f, 'Mevcut şifrenizi yazın.');
    if (f.password.value.length < 6) return msg(f, 'Yeni şifre en az 6 karakter olmalı.');
    if (f.password.value !== f.password2.value) return msg(f, 'Yeni şifreler aynı değil.');
    body = { current: f.current.value, password: f.password.value };
  } else {
    if (!confirm(`${f.user.value} kullanıcısının şifresi sıfırlansın mı? Eski şifresi artık çalışmayacak.`)) return;
    body = { user: f.user.value };
  }
  btn.disabled = true; msg(f, '');
  const r = await call('password', { method: 'POST', body });
  btn.disabled = false;
  if (r.status === 401) { pwDialog.close(); return showView('login'); }
  if (!r.ok) return msg(f, r.data.error || 'Şifre değiştirilemedi.');
  if (own) {
    f.current.value = f.password.value = f.password2.value = '';
    msg(f, '✓ Şifreniz değiştirildi.', 'ok');
    return setTimeout(() => pwDialog.close(), 1500);
  }
  $('#pw-new').textContent = r.data.password;
  $('#pw-copy').textContent = B('Kopyala');
  $('#pw-result').hidden = false;
  $('#pw-cancel').textContent = B('Kapat');
  msg(f, `✓ ${r.data.user} kullanıcısının şifresi sıfırlandı. Bu şifre bir daha gösterilmeyecek; şimdi kopyalayın.`, 'ok');
});

$('#logout').addEventListener('click', async () => {
  if (dirty && !confirm('Kaydedilmemiş değişiklikler var. Yine de çıkılsın mı?')) return;
  dirty = false;
  await call('logout', { method: 'POST', body: {} });
  showView('login');
});

// ================================================================ editor
let current = null;   // section
let data = null;      // working copy
let original = '';    // JSON at load / last save
let sha = null;
let dirty = false;

window.addEventListener('beforeunload', e => { if (dirty) { e.preventDefault(); e.returnValue = ''; } });

function setStatus(text, kind = '') {
  const s = $('#save-status');
  s.textContent = text;
  s.className = 'save-status ' + kind;
}
function markDirty() {
  dirty = JSON.stringify(data) !== original;
  $('#save').disabled = !dirty;
  $('#discard').disabled = !dirty;
  if (dirty) setStatus('Kaydedilmemiş değişiklikler var', 'dirty');
  else if (!$('#save-status').classList.contains('ok')) setStatus('Değişiklik yok');
}

function startApp(email) {
  $('#boot').hidden = true;
  auth.hidden = true;
  app.hidden = false;
  $('#who').textContent = email;
  const nav = $('#sidenav');
  nav.replaceChildren(...SECTIONS.map(s => h('button', { type: 'button', 'data-file': s.file, onclick: () => openSection(s) }, ...tr_ru(s.title))));
  openSection(SECTIONS[0]);
}

async function openSection(sec) {
  if (dirty && !confirm('Kaydedilmemiş değişiklikler var. Bu bölümden çıkılsın mı?')) return;
  current = sec;
  document.querySelectorAll('#sidenav button').forEach(b => b.setAttribute('aria-current', b.dataset.file === sec.file ? 'true' : 'false'));
  $('#sec-title').replaceChildren(...tr_ru(sec.title));
  $('#sec-help').textContent = sec.help || '';
  const form = $('#editor-form');
  summaries.length = 0;
  form.replaceChildren(h('p', { class: 'help' }, 'Yükleniyor…'));
  dirty = false; $('#save').disabled = true; $('#discard').disabled = true; setStatus('Değişiklik yok');
  const r = await call('content?file=' + encodeURIComponent(sec.file));
  if (r.status === 401) return showView('login');
  if (!r.ok) { form.replaceChildren(h('p', { class: 'msg err' }, r.data.error || 'İçerik yüklenemedi.')); return; }
  data = r.data.data; sha = r.data.sha;
  form.replaceChildren(...renderFields(sec.fields, data));
  original = JSON.stringify(data);   // after render: renderers may add empty defaults
  markDirty();
}

$('#discard').addEventListener('click', () => {
  if (!confirm('Kaydedilmemiş değişiklikler silinsin mi?')) return;
  data = JSON.parse(original);
  summaries.length = 0;
  $('#editor-form').replaceChildren(...renderFields(current.fields, data));
  markDirty();
});

// ---------------------------------------------------------------- field rendering
function renderFields(fields, obj) {
  return fields.map(f => renderField(f, obj));
}

function inputFor(f, obj, key) {
  const attrs = { 'data-required': f.optional ? null : '1', 'data-pattern': f.pattern || null, 'data-pattern-msg': f.patternMsg || null };
  const onInput = e => { obj[key] = e.target.value; e.target.classList.remove('invalid'); markDirty(); refreshSummaries(); };
  if (f.type === 'text') return h('textarea', { ...attrs, oninput: onInput }, obj[key] ?? '');
  const el = h('input', { type: 'text', ...attrs, value: obj[key] ?? '', oninput: onInput });
  return el;
}

function label(f) {
  return h('div', { class: 'lbl' }, h('span', {}, ...tr_ru(f.label)), f.optional ? h('span', { class: 'opt' }, '(isteğe bağlı / необязательно)') : null);
}

function renderField(f, obj) {
  if (f.pair) {
    return h('div', { class: 'field' }, label(f),
      h('div', { class: 'pair' },
        h('div', {}, h('span', { class: 'lang' }, 'TR'), inputFor(f, obj, f.name + '_tr')),
        h('div', {}, h('span', { class: 'lang' }, 'RU'), inputFor(f, obj, f.name + '_ru'))),
      f.hint ? h('div', { class: 'hint' }, f.hint) : null);
  }
  switch (f.type) {
    case 'select': {
      if (!obj[f.name]) obj[f.name] = f.options[0][0];
      const sel = h('select', { onchange: e => { obj[f.name] = e.target.value; markDirty(); } },
        f.options.map(([v, l]) => h('option', { value: v, selected: obj[f.name] === v }, l)));
      return h('div', { class: 'field' }, label(f), sel);
    }
    case 'boolean':
      return h('div', { class: 'field' }, h('label', { class: 'check' },
        h('input', { type: 'checkbox', checked: !!obj[f.name], onchange: e => { obj[f.name] = e.target.checked; markDirty(); } }), ...tr_ru(f.label)));
    case 'image': return renderImage(f, obj);
    case 'strings': return renderStrings(f, obj);
    case 'list': return renderList(f, obj);
    default:
      return h('div', { class: 'field' }, label(f), inputFor(f, obj, f.name), f.hint ? h('div', { class: 'hint' }, f.hint) : null);
  }
}

function renderImage(f, obj) {
  const img = h('img', { src: obj[f.name] || '', alt: '' });
  const path = h('div', { class: 'path' }, obj[f.name] || 'Görsel seçilmedi');
  const status = h('div', { class: 'hint' }, f.hint || '');
  const file = h('input', { type: 'file', accept: 'image/jpeg,image/png,image/webp', hidden: true, onchange: async e => {
    const fl = e.target.files[0];
    if (!fl) return;
    if (fl.size > 3 * 1024 * 1024) { status.textContent = 'Görsel 3 MB\'tan küçük olmalı.'; return; }
    status.textContent = 'Yükleniyor…';
    const base64 = await new Promise(res => { const rd = new FileReader(); rd.onload = () => res(String(rd.result).split(',')[1]); rd.readAsDataURL(fl); });
    const r = await call('upload', { method: 'POST', body: { name: fl.name, type: fl.type, base64 } });
    if (!r.ok) { status.textContent = r.data.error || 'Yüklenemedi.'; return; }
    obj[f.name] = r.data.path;
    img.src = URL.createObjectURL(fl);
    path.textContent = r.data.path;
    status.textContent = 'Yüklendi. Kalıcı olması için "Kaydet ve yayınla"ya basın.';
    markDirty();
  } });
  return h('div', { class: 'field' }, label(f),
    h('div', { class: 'img-field' }, img, h('div', {}, path,
      h('button', { type: 'button', class: 'btn ghost small', onclick: () => file.click() }, B('Görsel değiştir')), file)),
    status);
}

const moveBtns = (arr, i, rerender) => [
  h('button', { type: 'button', class: 'btn ghost small', title: B('Yukarı taşı'), disabled: i === 0, onclick: e => { e.stopPropagation(); [arr[i - 1], arr[i]] = [arr[i], arr[i - 1]]; rerender(); markDirty(); } }, '↑'),
  h('button', { type: 'button', class: 'btn ghost small', title: B('Aşağı taşı'), disabled: i === arr.length - 1, onclick: e => { e.stopPropagation(); [arr[i + 1], arr[i]] = [arr[i], arr[i + 1]]; rerender(); markDirty(); } }, '↓'),
  h('button', { type: 'button', class: 'btn ghost small danger', title: B('Sil'), onclick: e => { e.stopPropagation(); if (confirm('Bu öğe silinsin mi?')) { arr.splice(i, 1); rerender(); markDirty(); } } }, B('Sil')),
];

function renderStrings(f, obj) {
  if (!Array.isArray(obj[f.name])) obj[f.name] = [];
  const arr = obj[f.name];
  const box = h('div', { class: 'items' });
  const rerender = () => box.replaceChildren(...arr.map((v, i) => {
    const onInput = e => { arr[i] = e.target.value; e.target.classList.remove('invalid'); markDirty(); };
    const input = f.multiline ? h('textarea', { 'data-required': '1', oninput: onInput }, v) : h('input', { type: 'text', 'data-required': '1', value: v, oninput: onInput });
    return h('div', { class: 'str-row' }, input, h('div', { class: 'tools' }, moveBtns(arr, i, rerender)));
  }));
  rerender();
  return h('div', { class: 'field' }, label(f), box,
    h('button', { type: 'button', class: 'btn ghost small add', onclick: () => { arr.push(''); rerender(); markDirty(); box.lastChild?.querySelector('input,textarea')?.focus(); } }, '+ ' + B('Ekle')));
}

const summaries = [];
function refreshSummaries() { summaries.forEach(fn => fn()); }

function renderList(f, obj) {
  if (!Array.isArray(obj[f.name])) obj[f.name] = [];
  const arr = obj[f.name];
  const box = h('div', { class: 'items' });
  const openSet = new WeakSet();
  const rerender = () => box.replaceChildren(...arr.map((item, i) => {
    const title = h('span', { class: 'title' });
    const upd = () => {
      const t = typeof f.summary === 'function' ? f.summary(item) : item[f.summary];
      title.textContent = (t && String(t).trim()) || '(başlıksız)';
      title.classList.toggle('empty', !(t && String(t).trim()));
    };
    upd(); summaries.push(upd);
    const el = h('div', { class: 'item' + (openSet.has(item) ? ' open' : '') },
      h('div', { class: 'item-head', onclick: () => { el.classList.toggle('open'); el.classList.contains('open') ? openSet.add(item) : openSet.delete(item); } },
        h('span', { class: 'chev' }, '›'), title, h('div', { class: 'tools' }, moveBtns(arr, i, rerender))),
      h('div', { class: 'item-body' }, renderFields(f.fields, item)));
    return el;
  }));
  rerender();
  return h('div', { class: 'field' }, label(f), box,
    h('button', { type: 'button', class: 'btn ghost small add', onclick: () => {
      const item = {};
      f.fields.forEach(x => { if (x.type === 'boolean') item[x.name] = false; if (x.type === 'list' || x.type === 'strings') item[x.name] = []; });
      arr.push(item); openSet.add(item); rerender(); markDirty();
      box.lastChild?.querySelector('input,textarea')?.focus();
    } }, '+ ' + B(f.addLabel || 'Ekle')));
}

// ---------------------------------------------------------------- save
function validate() {
  let first = null;
  document.querySelectorAll('#editor-form [data-required], #editor-form [data-pattern]').forEach(el => {
    const v = el.value.trim();
    let bad = el.dataset.required && !v;
    if (!bad && v && el.dataset.pattern && !new RegExp(el.dataset.pattern).test(v)) bad = true;
    el.classList.toggle('invalid', !!bad);
    if (bad && !first) first = el;
  });
  if (first) {
    first.closest('.item')?.classList.add('open');
    let p = first.closest('.item'); while (p) { p.classList.add('open'); p = p.parentElement.closest('.item'); }
    first.scrollIntoView({ block: 'center' }); first.focus();
    setStatus(first.dataset.patternMsg && first.value.trim() ? first.dataset.patternMsg : 'Kırmızı işaretli alanları doldurun.', 'err');
    return false;
  }
  return true;
}

let pollTimer = null;
$('#save').addEventListener('click', async () => {
  if (!validate()) return;
  const btn = $('#save');
  btn.disabled = true;
  setStatus('Kaydediliyor…');
  const r = await call('content', { method: 'POST', body: { file: current.file, data, sha } });
  if (r.status === 401) { setStatus('Oturum süresi doldu. Tekrar giriş yapın.', 'err'); return showView('login'); }
  if (!r.ok) { btn.disabled = false; return setStatus(r.data.error || 'Kaydedilemedi.', 'err'); }
  sha = r.data.sha; original = JSON.stringify(data); dirty = false;
  $('#discard').disabled = true;
  setStatus('Kaydedildi. Site güncelleniyor (1–2 dakika)…', 'ok');
  pollDeploy(r.data.commit);
});

function pollDeploy(commit) {
  clearInterval(pollTimer);
  const started = Date.now();
  pollTimer = setInterval(async () => {
    if (Date.now() - started > 5 * 60 * 1000) { clearInterval(pollTimer); return setStatus('Kaydedildi. Yayın durumu alınamadı; birkaç dakika içinde sitede görünür.', 'ok'); }
    const r = await call('status?sha=' + commit);
    const st = r.data.state;
    if (st === 'success') { clearInterval(pollTimer); if (!dirty) setStatus('✓ Yayında! Değişiklikler sitede görünüyor.', 'ok'); }
    else if (st === 'failure' || st === 'error') { clearInterval(pollTimer); setStatus('Kaydedildi ama site güncellenemedi. Lütfen site yöneticisine haber verin.', 'err'); }
  }, 6000);
}

// ---------------------------------------------------------------- boot
(async () => {
  const r = await call('me');
  if (r.ok) return startApp(r.data.user);
  showView('login');
  if (r.status === 503) msg(forms.login, r.data.error);
})();
