# UngalSoththu automation backup

Snapshot of the 21 Zo scheduled automations that run the UngalSoththu desk
(site pipeline + X series + GRM audit + Vetri Payanam watch), kept inside the
public site repo so the desk's operating state is not only in Zo.

- `automations.json` — full `get_automation` objects for all 21 automations
  (**including complete instruction text**, rrule, model, active state, IDs),
  taken **2026-12-30T05:22Z** via Zo `get_automation` (source: live Zo state).
- `PRODUCTION-RULES-v2.md` — binding production rules for the X series
  (identity, poster rule, edition JSON v2 schema, Tamil fields, ledger).
- `state/` — automation state files copied from `UngalSoththu/data/mtc-series-state/`,
  plus the daily punctuality CSV and `mtc_punctuality_snapshot.py` (06:00 IST ledger job).
- `reference-editions/` — 9 test edition JSONs (18-series v2 kit) from
  `assets/2026-12-30-mtc-series-v2-test/editions/`.

## What's in the snapshot (21, all active at snapshot time)

| IST schedule | Automation | ID |
| --- | --- | --- |
| 06:00 daily | MTC Punctuality Snapshot Ledger (no X post) | `abf3e193-1883-48f7-8839-8f1b980b5b14` |
| 08:15 daily | MTC Fleet Card | `d5160848-3e29-499a-a6f7-fc9713320f25` |
| 08:30 Wed | Chennai Rail Reach | `e2f251f2-dc65-4deb-b2e8-de735384bae6` |
| 09:00 daily | Daily Chennai Transit News Brief (Telegram; posts X + publishes) | `f51e7d64-fb4c-4c34-8b47-9dccc875455f` |
| 09:15 daily | Route Roll Call | `b7738b76-613d-4de9-8024-be0905a96af3` |
| 09:30 1st monthly | Since 1972 | `64fca00f-426f-490a-8e1a-6bf4dd45f838` |
| 09:45 Mon | Slowest Corridor | `aa774ec5-ab30-4ec7-a407-22e667aa6bd3` |
| 12:45 daily | Depot Ledger | `96eaea60-0606-4066-bf9e-a43dfbc76928` |
| 13:00 daily | Service Changes | `94dd068b-7b3b-407c-8ca4-efce452d34f3` |
| 13:15 Thu | MTC Register | `50c540bd-5ed0-42b2-95d2-634d37a47a0b` |
| 13:30 1st monthly | Depot League | `5065496b-7dd1-4da5-bae6-41817f8350d6` |
| 18:30 Fri | AC Promise vs Delivery | `059d46af-0e4c-47f5-aa7d-7f06d76346e1` |
| 18:45 daily | Tender Watch | `1a442b26-193c-4d27-aeeb-4fbe3641af06` |
| 19:00 daily | Route Watch | `59f462cb-9091-4cfe-a03d-3b79887be35d` |
| 19:30 Sun | One-Way Street | `9f803559-af4f-4664-a9f5-cfcad3352380` |
| 20:00 Mon | Timetable Truth | `1976d544-2f1b-466c-a4a5-8f1edfdd1990` |
| 20:00 Wed | Bunching Capital | `a78fcc0c-db2a-4257-9ae3-33edddef1aba` |
| 20:30 daily | Ghost Fleet | `fc33167c-5214-4bb0-bb80-8ed7a8f9fb7f` |
| hourly 06–23 | Diversions (GCTP alerts) | `b59c1d4c-bb20-4d84-a2f5-81a5255157c7` |
| Sat 09:00 | Weekly India Transit GRM Audit (Telegram) | `79713598-fffa-4302-8834-d3b356a08068` |
| 19:30 daily | Vetri Payanam Watch (Discord) | `f6920822-aec4-4878-bb6a-03fcdbb4170b` |

## Not in this backup

- Workspace source notes (`UngalSoththu/notes/*.md`) — living research notes;
  their published outputs are mirrored in `public/daily-briefs/` and
  `public/grm-weekly/` in this repo.
- Fleet-wide automation backup (`LogicIncZo/zo-agents`) is separate and was
  last refreshed 2026-12-18; its backup automation is currently inactive.

## Restore

Automations cannot be recreated from JSON by a script in Zo. To restore:
create/edit each automation in Zo with the same `rrule`, `model` and
`instruction` from `automations.json`, reusing the fixed IDs/state files where
the tool allows. State files in `state/` go back to
`UngalSoththu/data/mtc-series-state/` (and CSV/scripts to `UngalSoththu/data/`
and `UngalSoththu/scripts/`).
