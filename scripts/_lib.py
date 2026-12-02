"""Shared helpers: JSON over HTTPS, Google OAuth (installed app, stdlib only), Telegram alert.

Secrets never go in the repo or on screen:
- Google: GOOGLE_OAUTH_CLIENT = path to the OAuth client JSON (type "Desktop app") downloaded from Google Cloud.
  The refresh token is cached at ~/.seo-geo-audit/google-token.json (outside any repo).
- Keys are read from environment variables by name; values are never printed.
"""
import base64, hashlib, http.server, json, os, pathlib, secrets, ssl, sys, threading, time, urllib.error, urllib.parse, urllib.request, webbrowser

TOKEN_DIR = pathlib.Path.home() / ".seo-geo-audit"
SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly", "https://www.googleapis.com/auth/analytics.readonly"]


def use_system_ca_if_missing():
    """python.org Python on macOS has no CA certificates until "Install Certificates.command" is run, so every
    HTTPS request fails with CERTIFICATE_VERIFY_FAILED. Fall back to the OS bundle. Never turns verification off."""
    if sys.platform == "win32" or os.environ.get("SSL_CERT_FILE") or os.environ.get("SSL_CERT_DIR"):
        return None
    p = ssl.get_default_verify_paths()
    if p.cafile or p.capath:  # None when the configured file or folder does not exist
        return None
    for f in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt"):
        if os.path.isfile(f):
            os.environ["SSL_CERT_FILE"] = f  # OpenSSL reads it each time a default context is created
            return f
    return None


use_system_ca_if_missing()  # same as audit_seo_geo.py; keep the two copies in sync


def http_json(url, data=None, headers=None, method=None, timeout=60):
    """Return (status, parsed JSON or text). Never raises on HTTP errors; never echoes the URL (it may hold a key)."""
    h = {"User-Agent": "seo-geo-audit/1.0", **(headers or {})}
    body = None
    if data is not None:
        if isinstance(data, (dict, list)):
            body, h["Content-Type"] = json.dumps(data).encode(), "application/json"
        else:
            body = data if isinstance(data, bytes) else str(data).encode()
    req = urllib.request.Request(url, data=body, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw, code = r.read(), r.status
    except urllib.error.HTTPError as e:
        raw, code = e.read(), e.code
    except Exception as e:
        return None, f"{type(e).__name__}: {str(e)[:200]}"
    try:
        return code, json.loads(raw)
    except ValueError:
        return code, raw.decode("utf-8", "replace")[:2000]


def _client():
    p = os.environ.get("GOOGLE_OAUTH_CLIENT")
    if not p or not pathlib.Path(p).is_file():
        sys.exit("Chưa có GOOGLE_OAUTH_CLIENT (đường dẫn file OAuth client JSON loại Desktop app). Xem data-sources.md mục Google.")
    j = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    return j.get("installed") or j.get("web")


def _login(c):
    """Loopback OAuth with PKCE: opens the browser once, user approves read-only scopes."""
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state, got = secrets.token_urlsafe(16), {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
            if q.get("state", [""])[0] == state:
                got.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("Xong. Đóng tab này và quay lại terminal.".encode())

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    redirect = f"http://127.0.0.1:{srv.server_port}"
    url = c["auth_uri"] + "?" + urllib.parse.urlencode({
        "client_id": c["client_id"], "redirect_uri": redirect, "response_type": "code", "scope": " ".join(SCOPES),
        "access_type": "offline", "prompt": "consent", "state": state, "code_challenge": challenge, "code_challenge_method": "S256"})
    print("Mở trình duyệt để cấp quyền CHỈ ĐỌC Search Console + GA4...")
    webbrowser.open(url)
    t = threading.Thread(target=srv.handle_request, daemon=True)
    t.start()
    t.join(300)
    srv.server_close()
    if "code" not in got:
        sys.exit("Không nhận được mã cấp quyền (hết 5 phút hoặc bị từ chối).")
    code, tok = http_json(c["token_uri"], urllib.parse.urlencode({
        "code": got["code"], "client_id": c["client_id"], "client_secret": c.get("client_secret", ""),
        "redirect_uri": redirect, "grant_type": "authorization_code", "code_verifier": verifier}),
        {"Content-Type": "application/x-www-form-urlencoded"})
    if code != 200 or "refresh_token" not in tok:
        sys.exit(f"Đổi mã lấy token lỗi: HTTP {code}")
    return tok


def google_token():
    """Return a fresh access token for Search Console + GA4 (read-only)."""
    c = _client()
    TOKEN_DIR.mkdir(exist_ok=True)
    f = TOKEN_DIR / "google-token.json"
    tok = json.loads(f.read_text()) if f.is_file() else None
    if tok and tok.get("expires_at", 0) > time.time() + 60:
        return tok["access_token"]
    if tok and tok.get("refresh_token"):
        code, new = http_json(c["token_uri"], urllib.parse.urlencode({
            "client_id": c["client_id"], "client_secret": c.get("client_secret", ""),
            "refresh_token": tok["refresh_token"], "grant_type": "refresh_token"}),
            {"Content-Type": "application/x-www-form-urlencoded"})
        if code == 200:
            tok.update(access_token=new["access_token"], expires_at=time.time() + new.get("expires_in", 3600))
        else:
            tok = None
    if not tok or "access_token" not in tok:
        new = _login(c)
        tok = {"refresh_token": new["refresh_token"], "access_token": new["access_token"],
               "expires_at": time.time() + new.get("expires_in", 3600)}
    f.write_text(json.dumps(tok))
    try:
        os.chmod(f, 0o600)
    except OSError:
        pass
    return tok["access_token"]


def gsc_query(site, start, end, dims, filters=None, limit=25000):
    """Search Console searchAnalytics, all rows (paged). site = 'sc-domain:example.com' or 'https://example.com/'."""
    tok, rows, start_row = google_token(), [], 0
    url = "https://www.googleapis.com/webmasters/v3/sites/" + urllib.parse.quote(site, safe="") + "/searchAnalytics/query"
    while True:
        body = {"startDate": start, "endDate": end, "dimensions": dims, "rowLimit": limit, "startRow": start_row, "dataState": "final"}
        if filters:
            body["dimensionFilterGroups"] = [{"filters": filters}]
        code, j = http_json(url, body, {"Authorization": "Bearer " + tok})
        if code != 200:
            sys.exit(f"Search Console trả HTTP {code}: {str(j)[:300]}")
        batch = j.get("rows", [])
        rows += [dict(zip(dims, r["keys"]), clicks=r["clicks"], impressions=r["impressions"], ctr=r["ctr"], position=r["position"]) for r in batch]
        if len(batch) < limit:
            return rows
        start_row += limit


def ga4_landing(prop, start, end):
    """GA4 sessions + revenue per landing page. prop = numeric property id."""
    tok = google_token()
    code, j = http_json(f"https://analyticsdata.googleapis.com/v1beta/properties/{prop}:runReport", {
        "dateRanges": [{"startDate": start, "endDate": end}], "dimensions": [{"name": "landingPage"}],
        "metrics": [{"name": "sessions"}, {"name": "totalRevenue"}, {"name": "conversions"}], "limit": 100000},
        {"Authorization": "Bearer " + tok})
    if code != 200:
        sys.exit(f"GA4 trả HTTP {code}: {str(j)[:300]}")
    out = {}
    for r in j.get("rows", []):
        v = [float(m["value"] or 0) for m in r["metricValues"]]
        out[r["dimensionValues"][0]["value"]] = {"sessions": v[0], "revenue": v[1], "conversions": v[2]}
    return out


def telegram(text):
    """Send an alert if SEO_TELEGRAM_BOT_TOKEN and SEO_TELEGRAM_CHAT_ID are set. Returns True when sent."""
    tok, chat = os.environ.get("SEO_TELEGRAM_BOT_TOKEN"), os.environ.get("SEO_TELEGRAM_CHAT_ID")
    if not tok or not chat:
        return False
    code, _ = http_json(f"https://api.telegram.org/bot{tok}/sendMessage", {"chat_id": chat, "text": text[:4000], "disable_web_page_preview": True})
    return code == 200
