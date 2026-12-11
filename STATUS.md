# Money project: status and playbook

## Strategy (current)
**WattWise**: free UK appliance running-cost calculators + energy-saving guides, earning via affiliate links (Amazon UK first).
- Why: £0 to run (static site), evergreen search demand ("how much does X cost to run"), fully buildable by the agent, low ethical risk.
- Rejected: dropshipping on Vinted (breaks Vinted's rules for private sellers; needs stock money and customer service).

## Owner context
- Owner lives in the Netherlands, speaks English only. All content and docs stay in English.
- Site audience stays UK/English-speaking (bigger English search market). Payouts go to the owner's NL bank account.
- **Budget: €0.** Spend nothing until the project has earned money; after that, only from earnings, and ask the owner first.
- **Token budget: ~20% of a shared €20 plan.** Daily runs must be short: one small improvement, minimal file reading, no browsing unless needed, no big rewrites, no subagents.
- **Repo is PUBLIC.** Never commit: owner's personal name, private email, BSN, bank details, passwords, API keys, account logins, exact earnings. Earnings as bands only. Legal operator info lives only in `data/config.json → legal` and is shown only on legal.html (not front page).
- Owner time: max ~30 min/week. Owner wants to be hands-off; batch any requests into USER_TODO.md.

## Rules for every daily run
1. Read this file, `USER_TODO.md`, `metrics.json`.
2. Make ONE concrete, genuinely useful improvement (examples below). No filler or thin pages.
3. Edit `data/*` or `scripts/build.py`, run `python3 scripts/build.py`, check it builds.
4. Append a line to the log below; update `metrics.json → pages_by_date` if page count changed.
5. Commit and push to `main` (user authorised direct commits to `main`).
- Never: fake reviews, "we tested" claims, fabricated prices/stats, spam, anything needing user money without asking.
- Affiliate disclosure must stay on every page with links.
- If a user TODO is still unticked, just note it in the log. Don't nag.

## Improvement ideas backlog (take from the top, add new ones)
- Guide: cheapest way to heat one room (heater vs. oil radiator vs. electric blanket comparison using site data)
- Guide: tumble dryer vs. heated airer vs. dehumidifier for drying clothes
- Guide: air fryer vs. oven vs. microwave vs. slow cooker cost per meal
- Guide: Economy 7 / off-peak tariffs: when they save money
- Comparison tool: pick two appliances, see cost side by side
- Standby / vampire power page (many devices, small draws)
- Add more appliances (e.g. coffee machine, electric hob, fan, aircon, chest freezer, iron, vacuum, 3D printer, aquarium heater, hot tub)
- Add FAQ structured data (JSON-LD) to appliance pages for search snippets
- Monthly: update `default_price_per_kwh` if the UK price cap changes (cite source in log)

## Decision checkpoints
- **2027-03-11 (90 days):** if site is live and indexed but < ~300 visits/month, change content angle or niche. If never made live, remind user of TODO step 1 once in the log.
- Once earnings exist: double down on page types that bring clicks.

## Log
- 2026-12-11: Built site v1: calculator home, 25 appliance pages, 1 guide, about/disclosure, privacy, sitemap. Waiting on user TODO 1–4.
- 2026-12-11: Repo made public. Added Legal page (empty until owner fills config), .gitignore, privacy rules. Pages must be enabled by owner (API blocked).
- 2026-12-11: Schedule moved to ~07:00 Amsterdam. Budget rule (€0 until earnings) and lean-run rule added.
