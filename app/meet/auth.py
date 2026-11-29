import hashlib
import hmac
import os
import secrets
import time
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, Request

from ..db import connect

COOKIE = "vo_session"
SESSION_HOURS = 12
_fails: dict[str, list[float]] = {}


def hash_pw(pw: str) -> str:
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return f"scrypt${salt.hex()}${h.hex()}"


def check_pw(pw: str, stored: str) -> bool:
    try:
        _, salt, h = stored.split("$")
        got = hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1, dklen=32)
        return hmac.compare_digest(got.hex(), h)
    except Exception:
        return False


def _sb_headers():
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_ANON_KEY")
    if not key:
        return None, None
    url = (os.getenv("SUPABASE_URL") or "https://gudydqlpmuesbjbcpdtx.supabase.co").rstrip("/")
    return url, {"apikey": key, "Authorization": f"Bearer {key}", "Content-Type": "application/json"}


def sync_user_to_supabase(uid: str, email: str, name: str, role: str, pw_hash: str, must_change: int, created_utc: str):
    url, hdrs = _sb_headers()
    if not url:
        return
    try:
        import httpx
        r = httpx.post(
            f"{url}/rest/v1/users",
            headers={**hdrs, "Prefer": "resolution=merge-duplicates"},
            json={"id": uid, "email": email.lower().strip(), "name": name, "role": role, "pw_hash": pw_hash, "must_change": must_change, "created_utc": created_utc},
            timeout=8,
        )
        if r.status_code >= 300:
            print(f"[Supabase] sync_user failed ({r.status_code}): {r.text}", flush=True)
    except Exception as e:
        print(f"[Supabase] sync_user error: {e}", flush=True)


def create_user(email: str, name: str, role: str, password: str, must_change: bool = False) -> str:
    uid = str(uuid.uuid4())
    em = email.lower().strip()
    pwh = hash_pw(password)
    now = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.execute("INSERT INTO users VALUES (?,?,?,?,?,?,?)",
                  (uid, em, name, role, pwh, int(must_change), now))
    sync_user_to_supabase(uid, em, name, role, pwh, int(must_change), now)
    return uid


def get_user_by_email(email: str):
    em = email.lower().strip()
    with connect() as c:
        row = c.execute("SELECT * FROM users WHERE email=?", (em,)).fetchone()
    if row:
        return row
    url, hdrs = _sb_headers()
    if not url:
        return None
    try:
        import httpx
        r = httpx.get(f"{url}/rest/v1/users", headers=hdrs, params={"email": f"eq.{em}", "limit": "1"}, timeout=8)
        if r.status_code == 200 and r.json():
            u = r.json()[0]
            with connect() as c:
                c.execute(
                    "INSERT OR IGNORE INTO users VALUES (?,?,?,?,?,?,?)",
                    (u["id"], u["email"], u["name"], u["role"], u["pw_hash"], int(u.get("must_change", 0)), u["created_utc"]),
                )
                return c.execute("SELECT * FROM users WHERE email=?", (em,)).fetchone()
    except Exception:
        pass
    return None


def _throttle(key: str):
    now = time.time()
    recent = [t for t in _fails.get(key, []) if now - t < 60]
    _fails[key] = recent
    if len(recent) >= 5:
        raise HTTPException(429, "Too many failed attempts. Wait a minute.")


def login(email: str, password: str, ip: str):
    key = f"{ip}|{email.lower()}"
    _throttle(key)
    u = get_user_by_email(email)
    # Always run a hash so response time doesn't reveal whether the account exists.
    ok = check_pw(password, u["pw_hash"] if u else hash_pw("x"))
    if not (u and ok):
        _fails.setdefault(key, []).append(time.time())
        raise HTTPException(401, "Invalid email or password")
    token = secrets.token_urlsafe(32)
    exp = (datetime.now(timezone.utc) + timedelta(hours=SESSION_HOURS)).isoformat()
    with connect() as c:
        c.execute("INSERT INTO sessions VALUES (?,?,?)", (hashlib.sha256(token.encode()).hexdigest(), u["id"], exp))
    return token, u


def user_from_token(token: str | None):
    if not token:
        return None
    with connect() as c:
        r = c.execute("SELECT u.*, s.expires_utc FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=?",
                      (hashlib.sha256(token.encode()).hexdigest(),)).fetchone()
    if not r or r["expires_utc"] < datetime.now(timezone.utc).isoformat():
        return None
    return r


def logout(token: str | None):
    if token:
        with connect() as c:
            c.execute("DELETE FROM sessions WHERE token_hash=?", (hashlib.sha256(token.encode()).hexdigest(),))


def current_user(request: Request):
    u = user_from_token(request.cookies.get(COOKIE))
    if not u:
        raise HTTPException(401, "Not logged in")
    return u


def require_hr(request: Request):
    u = current_user(request)
    if u["role"] != "hr":
        raise HTTPException(403, "HR only")
    return u


def same_origin(request: Request):
    """CSRF guard for state-changing calls: Origin (when sent) must match Host (accounting for reverse proxies/tunnels)."""
    origin = request.headers.get("origin")
    if not origin:
        return
    origin_host = origin.split("://", 1)[-1].split(":", 1)[0]
    req_host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or "").split(":", 1)[0]
    if origin_host and req_host and origin_host != req_host:
        raise HTTPException(403, "Cross-origin request blocked")
