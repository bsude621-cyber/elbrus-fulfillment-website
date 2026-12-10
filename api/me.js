import { api, send, requireUser } from './_lib.js';

export default api(['GET'], async (req, res) => {
  const email = await requireUser(req);
  send(res, 200, { email });
});
