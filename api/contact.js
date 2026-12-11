import { api, readJson, send, sendMail, readVar, HttpError } from './_lib.js';

// POST from the public quote form on /tr/iletisim.html and /ru/kontakty.html.
// Body: {lang, name, phone, email, items: [[label, value], ...], website}
// The request is e-mailed to CONTACT_TO (Vercel env var, or else the GitHub repo variable CONTACT_TO)
// with Reply-To set to the visitor.
const hits = new Map(); // best-effort per-IP throttle (per serverless instance)
const LIMIT = 5, WINDOW_MS = 10 * 60 * 1000;

const clip = (v, n) => String(v ?? '').replace(/\r/g, '').trim().slice(0, n);

export default api(['POST'], async (req, res) => {
  const b = await readJson(req);
  const ru = b.lang === 'ru';
  const ok = { ok: true };

  // honeypot: real visitors never see or fill this field
  if (clip(b.website, 200)) return send(res, 200, ok);

  const ip = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim() || 'unknown';
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter(t => now - t < WINDOW_MS);
  if (recent.length >= LIMIT) {
    throw new HttpError(429, ru ? 'Слишком много заявок. Попробуйте позже или напишите нам в WhatsApp.'
                                : 'Çok fazla başvuru gönderildi. Lütfen biraz sonra tekrar deneyin veya WhatsApp\'tan yazın.');
  }

  const name = clip(b.name, 120), phone = clip(b.phone, 40), email = clip(b.email, 160);
  if (!name || phone.replace(/\D/g, '').length < 7 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    throw new HttpError(400, ru ? 'Пожалуйста, заполните имя, телефон и e-mail.' : 'Lütfen ad, telefon ve e-posta alanlarını doldurun.');
  }
  const items = (Array.isArray(b.items) ? b.items : []).slice(0, 12)
    .map(p => [clip(p?.[0], 60), clip(p?.[1], 2000)]).filter(([k, v]) => k && v);

  const to = process.env.CONTACT_TO || await readVar('CONTACT_TO');
  if (!to) throw new HttpError(503, ru ? 'Форма временно не работает. Напишите нам в WhatsApp.' : 'Form şu an çalışmıyor. Lütfen WhatsApp\'tan yazın.');

  recent.push(now); hits.set(ip, recent);
  const body = [
    ru ? 'Новая заявка с сайта (русская версия)' : 'Siteden yeni teklif talebi (Türkçe sayfa)', '',
    ...items.map(([k, v]) => `${k}: ${v}`), '',
    '---', 'Bu e-postayı yanıtlarsanız cevabınız doğrudan başvuru sahibine gider.',
    'Ответ на это письмо уйдёт напрямую автору заявки.',
  ].join('\n');
  await sendMail(to, `${ru ? 'Заявка с сайта' : 'Siteden teklif talebi'} — ${name}`, body, { replyTo: email });
  send(res, 200, ok);
});
