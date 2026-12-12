#!/usr/bin/env python3
"""Tell Bing/Yandex/etc. (via IndexNow) about every URL in docs/sitemap.xml. No account needed.
Run after the site has deployed: python3 scripts/indexnow.py"""
import json, pathlib, re, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = json.loads((ROOT / "data/config.json").read_text())
base = cfg["base_url"].rstrip("/")
urls = re.findall(r"<loc>(.*?)</loc>", (ROOT / "docs/sitemap.xml").read_text())
body = {"host": urllib.parse.urlparse(base).hostname, "key": cfg["indexnow_key"],
        "keyLocation": f"{base}/{cfg['indexnow_key']}.txt", "urlList": urls}
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(body).encode(),
                             headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print("IndexNow", r.status, f"({len(urls)} URLs)")
except urllib.error.HTTPError as e:
    print("IndexNow error", e.code, e.read()[:300])
