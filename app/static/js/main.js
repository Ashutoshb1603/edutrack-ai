// ─── Token Management ────────────────────────────────────────────────────────
const Auth = {
  getToken: () => localStorage.getItem('et_token'),
  getUser:  () => JSON.parse(localStorage.getItem('et_user') || 'null'),
  getRole:  () => localStorage.getItem('et_role'),
  setSession(token, role, full_name) {
    localStorage.setItem('et_token', token);
    localStorage.setItem('et_role', role);
    localStorage.setItem('et_user', JSON.stringify({ full_name, role }));
  },
  clear() {
    ['et_token', 'et_role', 'et_user'].forEach(k => localStorage.removeItem(k));
  },
  isLoggedIn: () => !!localStorage.getItem('et_token'),
  redirectIfNotAuth() {
    if (!this.isLoggedIn()) { window.location.href = '/login'; }
  },
  redirectIfNotRole(role) {
    if (this.getRole() !== role) { window.location.href = '/login'; }
  },
};

// ─── API Helper ──────────────────────────────────────────────────────────────
async function api(method, path, body = null) {
  const headers = { 'Content-Type': 'application/json' };
  const token = Auth.getToken();
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const opts = { method, headers };
  if (body) opts.body = JSON.stringify(body);

  const res = await fetch(path, opts);
  if (res.status === 401) { Auth.clear(); window.location.href = '/login'; return; }

  const data = res.headers.get('content-type')?.includes('application/json')
    ? await res.json()
    : {};

  if (!res.ok) throw new Error(data.detail || 'Something went wrong');
  return data;
}

// ─── Toast ───────────────────────────────────────────────────────────────────
function toast(msg, type = 'success') {
  const container = document.getElementById('toast-container')
    || (() => {
      const c = document.createElement('div');
      c.id = 'toast-container';
      c.className = 'toast-container';
      document.body.appendChild(c);
      return c;
    })();

  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.textContent = msg;
  container.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}

// ─── Loading button helper ───────────────────────────────────────────────────
function setLoading(btn, loading) {
  if (loading) {
    btn.dataset.originalText = btn.innerHTML;
    btn.textContent = '···';
    btn.disabled = true;
  } else {
    btn.innerHTML = btn.dataset.originalText || btn.innerHTML;
    btn.disabled = false;
  }
}

// ─── Render sidebar user info ────────────────────────────────────────────────
function renderSidebarUser() {
  const user = Auth.getUser();
  if (!user) return;
  const nameEl = document.getElementById('sidebar-name');
  const roleEl = document.getElementById('sidebar-role');
  const avatarEl = document.getElementById('sidebar-avatar');
  if (nameEl) nameEl.textContent = user.full_name;
  if (roleEl) roleEl.textContent = user.role;
  if (avatarEl) avatarEl.textContent = user.full_name?.[0]?.toUpperCase() || 'U';
}

// ─── Logout ──────────────────────────────────────────────────────────────────
function logout() {
  Auth.clear();
  window.location.href = '/';
}

// ─── Format date ─────────────────────────────────────────────────────────────
function fmtDate(iso) {
  if (!iso) return '—';
  return new Date(iso).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

// ─── Mark active sidebar link ─────────────────────────────────────────────────
function markActiveNav() {
  const path = window.location.pathname;
  document.querySelectorAll('.sidebar-nav a').forEach(link => {
    if (link.getAttribute('href') === path) link.classList.add('active');
  });
}

document.addEventListener('DOMContentLoaded', () => {
  renderSidebarUser();
  markActiveNav();
});
