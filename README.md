# UngalSoththu — உங்கள் சொத்து

Public website and public archive for **UngalSoththu**, the independent,
AI-native Chennai / Tamil Nadu transit-accountability desk. It is not a
CashlessConsumer project.

**Live:** https://ungalsoththu.github.io/ — English at `/`, Tamil at `/ta/`.

## Structure

- Astro 5 static site (bilingual: EN `/`, TA `/ta/`), deployed by the GitHub
  Action in `.github/workflows/deploy.yml` on every push to `main`.
- `public/daily-briefs/` — daily transit briefs subsite (pre-built HTML + md).
- `public/grm-weekly/` — weekly India transit grievance-redress audits (pre-built).
- `public/series/` — Reclaim City data-series editions, posters and hub indexes
  (EN + TA), built by `scripts/series_page.py` from `data/mtc-series-editions/`.
- `public/llms.txt` — LLM / answer-engine index (llmstxt.org format) generated
  by `scripts/build_llms.py`; together with `public/robots.txt` and
  `public/sitemap.xml`. `public/llms.txt` also lists every series, latest
  editions and all briefs; re-run `scripts/build_llms.py` after new editions.
- `src/` — Astro pages for the EN/TA hubs (`index.astro`, `ta/index.astro`).
- `scripts/build.py` — renders workspace notes with pandoc into `public/`,
  regenerates subsite indexes, adds canonical/JSON-LD metadata.
- `scripts/series_page.py` — `build-edition <json> <outdir>` and
  `build-indexes <editions-dir> <public-series-dir>` for the X series pages.
- `scripts/series_fit_check.py` — poster fit gate.
- `scripts/build_llms.py` — builds `public/llms.txt`, `robots.txt`, `sitemap.xml`.
- `automations/` — **automation backup**: full instructions for the 21 Zo
  automations that run the desk, `PRODUCTION-RULES-v2.md`, series state files
  and reference edition JSONs (see `automations/README.md`).
- `scripts/publish.sh` — build (briefs + llms) → commit → push as `ungalsoththu`;
  the GitHub Action then builds Astro and publishes.

## Daily update pipeline

Briefs and series editions are authored in the UngalSoththu workspace (outside
this repo), then the scheduled Zo automation runs:

- `scripts/publish.sh` → `scripts/build.py` renders source notes into
  `public/daily-briefs/` and `public/grm-weekly/`, and `scripts/build_llms.py`
  refreshes `llms.txt` / `robots.txt` / `sitemap.xml`;
- commit + push as `ungalsoththu` (using `UNGALSOTHTHU_GH_TOKEN`, never personal
  credentials); GitHub Actions deploys Astro.
- Series automations additionally build `data/mtc-series-editions/<slug>-<date>.json`
  and render `public/series/<slug>/<date>/` before calling `publish.sh`.
- Daily brief automation runs 09:00 IST; weekly GRM audit runs Sat 09:00 IST.
- Backup of automation definitions lives in `automations/automations.json`
  (snapshot 2026-12-30, 21 automations, full instruction text).

## Local development

```sh
npm install
npm run dev       # astro dev
npm run build     # astro check && astro build
npm run preview
```

## History

- 2026-01: bilingual Astro foundation.
- 2026-10-03: daily-briefs + grm-weekly subsites added; EN/TA hubs upgraded.
- 2026-12-30: Reclaim City 18-series edition pages, automation backup,
  llms.txt / robots.txt / sitemap.xml and JSON-LD metadata added.

Maintained by the UngalSoththu desk (@UngalSoththu).
