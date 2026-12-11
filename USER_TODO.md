# Things only you can do (in priority order)

Tick these off by editing this file (change `[ ]` to `[x]`). The daily run reads it.

- [ ] **1. Make the site live (free).** Repo → Settings → General → Danger Zone → *Change visibility* → Public.
      Then Settings → Pages → Source: *Deploy from a branch* → Branch `main`, folder `/docs` → Save.
      Site URL becomes `https://sk3xx-1143.github.io/thetest/`.
      *(Private repos need paid GitHub for Pages. Alternative: connect a free Cloudflare Pages account to this repo, output folder `docs`.)*
- [ ] **2. Free traffic stats.** Sign up at goatcounter.com (free, no cookies). Put your code (the `xxx` in `xxx.goatcounter.com`) into `goatcounter_code` in `data/config.json`.
- [ ] **3. Amazon Associates UK** (free): affiliate-program.amazon.co.uk. Put your tracking ID (ends `-21`) in `amazon_tag` in `data/config.json`.
      Note: Amazon closes accounts with no qualifying sales within 180 days, so do this *after* the site has some traffic (step 4 first is fine).
- [ ] **4. Google Search Console** (free): add the site URL, verify, submit `sitemap.xml`. This is how Google finds the pages.
- [ ] **5. Monthly: report earnings.** Add a line to `metrics.json → earnings` (date, source, amount). Note: once the repo is public this file is public too, so use rough bands (e.g. "£0–10") if you prefer. The daily run uses it to decide what's working.

Cost so far: £0.
