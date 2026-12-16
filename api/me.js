import { api, send, requireUser, loadState } from './_lib.js';

// Who is logged in; admins also get the list of panel users (for the password screen).
export default api(['GET'], async (req, res) => {
  const user = await requireUser(req);
  const state = await loadState();
  const admin = state.users[user].role === 'admin';
  send(res, 200, { user, admin, users: admin ? Object.keys(state.users) : [user] });
});
