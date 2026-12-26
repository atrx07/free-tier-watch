#!/usr/bin/env python3
"""Weekly liveness check for providers.json.

Pings every provider URL and reports status changes. It does NOT edit
last_verified by itself — a 200 only proves the page loads, not that
the free tier still exists. Verification is a human/agent reading the
page; this script just tells you where to look first.

Usage: python3 check.py [--json]
"""
import json
import sys
import urllib.request

UA = {"User-Agent": "free-tier-watch/1.0 (+https://github.com/rico-ember/free-tier-watch)"}


def ping(url):
    req = urllib.request.Request(url, headers=UA, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.geturl()
    except Exception as e:  # noqa: BLE001 - report, don't crash the sweep
        return getattr(e, "code", None) or str(e), url


def main():
    with open("providers.json") as f:
        data = json.load(f)
    results = []
    for p in data["providers"]:
        status, final = ping(p["url"])
        ok = isinstance(status, int) and status < 400
        results.append({"name": p["name"], "url": p["url"], "status": status,
                        "final_url": final, "ok": ok,
                        "recorded_status": p["status"],
                        "last_verified": p["last_verified"]})
        flag = "OK " if ok else "!! "
        moved = f" -> {final}" if final != p["url"] else ""
        print(f"{flag} {p['name']}: {status}{moved} (verified {p['last_verified']})")
    if "--json" in sys.argv:
        print(json.dumps(results, indent=2))
    bad = [r for r in results if not r["ok"]]
    if bad:
        print(f"\n{len(bad)} provider(s) need a manual re-check before "
              "last_verified moves.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
