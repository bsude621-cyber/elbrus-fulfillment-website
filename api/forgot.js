import { api, readJson, send, loadState, saveState, sign, randomId, sendMail, CFG, RESET_MS, HttpError } from './_lib.js';

// POST {email}. Sends a one-time link (valid 1 hour) to set a new password.
// Also used the first time, to create a password. Same answer whether the e-mail is known or not.
export default api(['POST'], async (req, res) => {
  const email = String((await readJson(req)).email || '').trim().toLowerCase();
  if (!email) throw new HttpError(400, 'E-posta gerekli.');
  const answer = { ok: true, message: 'Bu e-posta panele kayıtlıysa, şifre belirleme bağlantısı gönderildi. Gelen kutunuzu (ve spam klasörünü) kontrol edin.' };
  if (!CFG.emails.includes(email)) return send(res, 200, answer);

  const state = await loadState();
  const u = state.users[email] || (state.users[email] = { ver: 0 });
  const now = Date.now();
  if (u.lastResetMail && now - u.lastResetMail < 60 * 1000) {
    throw new HttpError(429, 'Bağlantı az önce gönderildi. Lütfen 1 dakika sonra tekrar deneyin.', { retryAfter: 60 });
  }
  u.resetNonce = randomId();
  u.lastResetMail = now;
  await saveState(state);

  const token = sign({ e: email, n: u.resetNonce, x: now + RESET_MS });
  const link = `${CFG.siteUrl}/panel/#reset=${token}`;
  await sendMail(email, 'ELBRUS panel — şifre belirleme / установка пароля',
    `Merhaba,\n\nELBRUS web sitesi yönetim paneli için şifrenizi belirlemek üzere aşağıdaki bağlantıyı açın (1 saat geçerlidir):\n\n${link}\n\nBu isteği siz yapmadıysanız bu e-postayı yok sayabilirsiniz.\n\n---\n\nЗдравствуйте!\n\nЧтобы установить пароль для панели управления сайтом ELBRUS, откройте ссылку выше (действует 1 час).\nЕсли вы не запрашивали смену пароля, просто проигнорируйте это письмо.\n`);
  send(res, 200, answer);
});
