#!/usr/bin/env python3
"""Flarelax Linkvertise coin farm (one link every 5 min, +4 coins each).

Secret: FL_COOKIE = full Cookie header from console.flarelax.com (connect.sid=...)
"""
import base64, os, re, sys, time, urllib.error, urllib.request

COOKIE = os.environ.get("FL_COOKIE", "").strip()
BASE = "https://console.flarelax.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
WAIT = int(os.environ.get("WAIT_SECONDS", "95"))
ROUNDS = int(os.environ.get("ROUNDS", "10"))
GAP = int(os.environ.get("GAP_SECONDS", "305"))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def _headers():
    return {"Cookie": COOKIE, "User-Agent": UA, "Accept": "*/*"}


def get(url, no_redirect=False):
    """Return (status, headers, body_text)."""
    handlers = [NoRedirect()] if no_redirect else []
    op = urllib.request.build_opener(*handlers)
    req = urllib.request.Request(url, headers=_headers())
    try:
        r = op.open(req, timeout=30)
        return r.status, dict(r.headers), r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode("utf-8", "ignore")
        except Exception:
            pass
        return e.code, dict(e.headers), body


def balance():
    st, hdrs, body = get(BASE + "/dashboard/buy")
    m = re.search(r'"coins"\s*:\s*(\d+)', body)
    if not m and "login" in (hdrs.get("Location") or "").lower():
        print("WARN: session cookie looks expired (redirected to /login)", flush=True)
    return int(m.group(1)) if m else None


def gen_link(waited=0):
    """Generate a Linkvertise task and decode its redeem URL."""
    st, hdrs, _ = get(BASE + "/api/earn/lv/gen?from=buy", no_redirect=True)
    loc = hdrs.get("Location") or hdrs.get("location") or ""
    if "cooldown" in loc and waited < 6:
        time.sleep(60)
        return gen_link(waited + 1)
    if st not in (301, 302, 303, 307, 308):
        return None, f"gen status={st} loc={loc[:80]}"
    m = re.search(r"[?&]r=([A-Za-z0-9_\-=]+)", loc)
    if not m:
        return None, f"no r param in {loc[:80]}"
    tok = m.group(1)
    try:
        url = base64.urlsafe_b64decode(tok + "=" * (-len(tok) % 4)).decode()
    except Exception as e:
        return None, f"b64 fail: {e}"
    return url, None


def main():
    if not COOKIE:
        print("FL_COOKIE secret is empty")
        return 1
    print("start balance:", balance(), flush=True)
    ok = blocked = failed = 0
    for i in range(ROUNDS):
        t0 = time.time()
        url, err = gen_link()
        if not url:
            failed += 1
            print(f"[{i+1}/{ROUNDS}] gen failed: {err}", flush=True)
            time.sleep(GAP)
            continue
        time.sleep(WAIT)
        st, _, body = get(url)
        if "Anti-Bypass" in body:
            blocked += 1
            print(f"[{i+1}/{ROUNDS}] BLOCKED (too quick) st={st}", flush=True)
        elif st == 200:
            ok += 1
            print(f"[{i+1}/{ROUNDS}] redeemed st={st} balance={balance()}", flush=True)
        else:
            failed += 1
            print(f"[{i+1}/{ROUNDS}] redeem st={st} body={body[:120]!r}", flush=True)
        rest = GAP - (time.time() - t0)
        if rest > 0 and i < ROUNDS - 1:
            time.sleep(rest)
    print(f"done ok={ok} blocked={blocked} failed={failed} final_balance={balance()}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
