// Exosoma dash — shared service-layer client.
// Best practice: the token lives in the Authorization header only; it is never
// put in the URL (avoids leakage via logs/referrer). We keep it in memory and
// persist in sessionStorage (cleared when the tab closes), never localStorage.
//
// The service layer is locked down (see backend). This client is strict:
//  * 401 -> clears session + prompts login
//  * every error surfaces a safe message (never raw internals)

const API_BASE = (window.localStorage.getItem("EXO_API_BASE") || "http://127.0.0.1:8000");

class ApiClient {
  constructor(base = API_BASE) {
    this.base = base.replace(/\/$/, "");
    this.token = sessionStorage.getItem("exo_token") || "";
    this.role = sessionStorage.getItem("exo_role") || "";
  }

  _authHeaders(extra = {}) {
    const h = { "Content-Type": "application/json", ...extra };
    if (this.token) h["Authorization"] = `Bearer ${this.token}`;
    return h;
  }

  async _request(method, path, body) {
    const opts = { method, headers: this._authHeaders() };
    if (body !== undefined) opts.body = JSON.stringify(body);

    let res;
    try {
      res = await fetch(`${this.base}${path}`, opts);
    } catch {
      throw { status: 0, detail: "Cannot reach the service layer. Is the backend running?" };
    }

    // 401 => token invalid/expired -> force re-login.
    if (res.status === 401) {
      this.clear();
      throw { status: 401, detail: "Session expired. Please sign in again." };
    }
    if (res.status === 429) {
      throw { status: 429, detail: "Too many requests. Try again shortly." };
    }

    const isJson = (res.headers.get("content-type") || "").includes("json");
    const data = isJson ? await res.json().catch(() => ({})) : null;
    if (!res.ok) {
      const detail = data?.detail || `Request failed (${res.status})`;
      throw { status: res.status, detail };
    }
    return data;
  }

  async login(email, password) {
    const data = await this._request("POST", "/auth/login", { email, password });
    this.token = data.access_token;
    this.role = data.role;
    sessionStorage.setItem("exo_token", this.token);
    sessionStorage.setItem("exo_role", this.role);
    return data;
  }

  clear() {
    this.token = "";
    this.role = "";
    sessionStorage.removeItem("exo_token");
    sessionStorage.removeItem("exo_role");
  }

  get isAuthed() { return !!this.token; }

  // -- endpoints --------------------------------------------------- //
  health() { return this._request("GET", "/health"); }
  me() { return this._request("GET", "/me"); }
  updateMe(body) { return this._request("PATCH", "/me", body); }

  // admin only
  listUsers() { return this._request("GET", "/users"); }
  getUser(id) { return this._request("GET", `/users/${encodeURIComponent(id)}`); }
  updateUser(id, body) { return this._request("PATCH", `/users/${encodeURIComponent(id)}`, body); }
}

// Single shared instance.
window.ExoApi = new ApiClient();
