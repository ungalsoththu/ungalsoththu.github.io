# UngalSoththu — உங்கள் சொத்து

Public website for the **UngalSoththu** transit-accountability desk of [CashlessConsumer](https://cashlessconsumer.in).

**Live:** https://ungalsoththu.github.io/ — English at `/`, Tamil at `/ta/`.

## Structure

- Astro 5 static site (bilingual: EN `/`, TA `/ta/`), deployed by the GitHub Action in `.github/workflows/deploy.yml` on every push to `main`.
- `public/daily-briefs/` — daily transit briefs subsite (pre-built HTML; Astro copies `public/` verbatim).
- `public/grm-weekly/` — weekly grievance-redress audit subsite (pre-built).
- `public/og.png` — social card.
- `src/` — Astro pages and components for the EN/TA hubs.
- `scripts/build.py` — renders new/updated notes with pandoc into `public/` and regenerates subsite indexes.
- `scripts/publish.sh` — build → commit → push; the GitHub Action then builds Astro and publishes.

## Daily update pipeline

Briefs are authored in the CashlessConsumer workspace (not in this repo):

- Source notes: `UngalSoththu/notes/*-daily-transit-brief*.md` and `UngalSoththu/notes/*transit-grm-weekly*.md`.
- `scripts/build.py` renders the notes into `public/daily-briefs/` and `public/grm-weekly/`.
- `scripts/publish.sh` commits and pushes; deployment runs on GitHub Actions.

A scheduled Zo automation runs `scripts/publish.sh` daily at ~09:15 IST after posting the @UngalSoththu X thread, and after each weekly GRM audit.

## Local development

```sh
npm install
npm run dev       # astro dev
npm run build     # astro check && astro build
npm run preview
```

## History

- 2026-01: bilingual Astro foundation.
- 2026-10-03: daily-briefs + grm-weekly subsites added; EN/TA hubs upgraded from the temporary placeholder.

Maintained by the UngalSoththu desk of CashlessConsumer.
