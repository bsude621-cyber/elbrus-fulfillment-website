import { api, send, clearCookie } from './_lib.js';

export default api(['POST'], async (req, res) => {
  send(res, 200, { ok: true }, { 'Set-Cookie': clearCookie });
});
