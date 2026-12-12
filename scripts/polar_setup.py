#!/usr/bin/env python3
"""One-time: upload the planner to Polar, create a downloadables benefit, product and checkout link.
Auth: Polar token is injected by the network proxy (never stored here). Run: python3 scripts/polar_setup.py"""
import base64, hashlib, json, pathlib, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILE = ROOT / "private/Home-Energy-Cost-Planner.xlsx"
API = "https://api.polar.sh/v1"
MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def call(method, path, body=None, url=None, headers=None, raw=None):
    req = urllib.request.Request(url or API + path, method=method,
                                 data=raw if raw is not None else (json.dumps(body).encode() if body is not None else None),
                                 headers={"User-Agent": "wattwise-setup/1.0", **(headers if headers is not None else
                                          {"Content-Type": "application/json", "Authorization": "Bearer proxy-injected"})})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            txt = r.read()
            return r, (json.loads(txt) if txt and r.headers.get_content_type() == "application/json" else txt)
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path or url} -> {e.code}: {e.read()[:800].decode()}")


import os
if os.environ.get("BENEFIT_ID"):
    b = {"id": os.environ["BENEFIT_ID"]}
else:
  data = FILE.read_bytes()
  sha = base64.b64encode(hashlib.sha256(data).digest()).decode()
  _, f = call("POST", "/files/", {"name": FILE.name, "mime_type": MIME, "size": len(data), "checksum_sha256_base64": sha,
                                  "service": "downloadable",
                                  "upload": {"parts": [{"number": 1, "chunk_start": 0, "chunk_end": len(data),
                                                        "checksum_sha256_base64": sha}]}})
  part = f["upload"]["parts"][0]
  r, _ = call("PUT", None, url=part["url"], raw=data, headers={**part.get("headers", {})})
  etag = r.headers.get("ETag")
  call("POST", f"/files/{f['id']}/uploaded", {"id": f["upload"]["id"], "path": f["upload"]["path"],
                                              "parts": [{"number": 1, "checksum_etag": etag, "checksum_sha256_base64": sha}]})
  print("file", f["id"])
  _, b = call("POST", "/benefits/", {"type": "downloadables", "description": "Home Energy Cost Planner (.xlsx)",
                                     "properties": {"files": [f["id"]]}})
  print("benefit", b["id"])
desc = ("A ready-made spreadsheet for your whole home: yearly running cost of every appliance, a monthly meter tracker, "
        "a savings plan with estimated savings, and an off-peak tariff check. Works in Excel, Google Sheets, Numbers and LibreOffice.")
_, p = call("POST", "/products/", {"name": "Home Energy Cost Planner", "description": desc,
                                   "prices": [{"amount_type": "fixed", "price_amount": 450, "price_currency": "eur"},
                                              {"amount_type": "fixed", "price_amount": 400, "price_currency": "gbp"}]})
print("product", p["id"])
call("POST", f"/products/{p['id']}/benefits", {"benefits": [b["id"]]})
_, cl = call("POST", "/checkout-links/", {"products": [p["id"]], "label": "website", "payment_processor": "stripe",
                                          "success_url": "https://sk3xx-1143.github.io/thetest/thanks.html"})
print("checkout", cl["url"])
