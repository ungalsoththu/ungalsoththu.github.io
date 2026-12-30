# UngalSoththu — MTC series production rules v2

Effective 2026-12-30. Applies to every UngalSoththu Reclaim City series automation
(MTC accountability series + Rail Reach + Tender Watch). If a series instruction
conflicts with this file on poster/edition format, pipeline order, or times,
this file wins. Read this file at the start of every run.

## 1. Identity & X posting (binding)

- Account: @UngalSoththu only. Post via `use_app_x(tool_name="x-post-tweet",
  configured_props={"text": ..., "media_files": [...], "reply_to_tweet_id": ...},
  username="ungalsoththu")` — `username` is the TOP-LEVEL argument. NEVER use
  `@logic` or `@cashlesscnsmr`. No quote tweets. Never mention CashlessConsumer.
- Voice: sharp, data-forward, riders' advocate. `[MTC]` tag first (rail/tender
  series keep their existing tags). Number-led, English with an occasional Tamil
  phrase. Never corporate, never party-political, no personal data.
- X-weighted length ≤ 280 (URL = 23; Tamil combining marks = 0; emoji = 2).
  Check with python before posting. The receipt line
  `Receipt: https://ungalsoththu.github.io/series/<slug>/<YYYY-MM-DD>/`
  is mandatory. Never drop the Receipt line, the numbers, or the credit to fit.
- Credit `reclaim.city (CC BY 4.0)` and the source link on every post / poster.
  Say "GPS-measured" / "GPS-detected" / "as reported in MTC's register" — never
  "MTC says" and never "alleged" for measured data.
- Attach BOTH posters to the main tweet: `media_files = ["<build>/poster.png",
  "<build>/poster-ta.png"]` (English first, Tamil second). Replies stay text.
- Fetch with `bash curl -s --max-time 30` (add `-A "Mozilla/5.0"` where the
  series instruction says so) + `python3`. Fetch fails twice: do NOT post; write
  the skip note and stop.
- One edition per day for daily/weekly/monthly series: if
  `/home/workspace/UngalSoththu/site/data/mtc-series-editions/<slug>-<today>.json`
  already exists, the post already ran — exit silently (no duplicate post).
  Event-gated series can also stay silent by their own gate rules.
- State files: touch ONLY your series' rotation state file
  (`data/mtc-series-state/<slug>-rotation.json`). NEVER edit watch-owned state
  (`route-watch-seen.json`, `service-changes-seen.json`, `diversions-seen.json`,
  `tender-watch-seen.json`, `tender-watch-state.json`, `ghost-fleet-history.json`,
  `since-1972-state.json`). Do not overwrite JSONs of editions already published.

## 2. Poster v2 — public fact leads

The v2 template (site/scripts/series_page.py, "Mascot blueprint") takes a
**subject hero** or a numeric hero, plus a `facts` list that prints directly
under the hero. Public-facing information must lead; pipeline bookkeeping
("days tracked", "rows", "snapshots", "coverage", "this becomes a rolling
ledger") never goes in the hero, facts, or stat labels — if needed at all, put
it in a stat `sub`, `context`, or `method`.

- `hero`: one of
  - numeric: `{"value": "28.3%", "label": "of GPS-followed MTC trips ran 20+ min late (23–30 Dec)", "field": "db/data.json → directions.city.late"}`
  - subject: `{"kind": "subject", "value": "29A", "label": "runs every ~7 min — Anna Square ↔ Perambur", "field": "db/route/29A.json → ends, freq"}`
    Subject = the named route / depot / stop / stretch / place at the centre of
    the story. `label` is the public-facing sentence that completes it.
  - Optional `unit` for numeric heroes (e.g. "km/h").
  - Keep `label` ≤ ~85 characters. It is a fact, not a slogan.
- `facts`: array of 1–2 plain sentences, each ≤ ~90 characters, carrying the
  most newsworthy measured numbers from the story. These are the lines riders
  repeat. No procedure or "what we will do" text.
- `stats`: exactly 3 objects `{"value", "unit"?, "label", "sub"?, "field"}`.
  `value` short (number / % / short name); `label` ≤ ~50 characters;
  `sub` ≤ ~55 characters; every number has a `field` string naming the exact
  source path/filter.
- `lede`: 2–4 English sentences with the same numbers and the data window.
- `context`: 3–5 English bullets — definitions, the rule behind the metric,
  caveats, what is NOT claimed, data window. Label inference as inference.
- `method`: source URL(s), rollup/generated timestamp (or register date), the
  attribution ("GPS-measured, not MTC claims" / "as published in MTC's own
  register"), and "Data CC BY 4.0". For the depot fleet register state its
  `updated_on` date because the register is not live.
- `data_url`, `data_label` ("mtc.reclaimchennai.city (reclaim.city, CC BY 4.0)" or
  the series' own), `map_url`.
- Numbers: real, computed, never estimated. If a field is missing, drop that
  fact/stat and choose the next real one; do not guess. Period labels must
  match the data window on the JSON (e.g. `directions.days[0]–[-1]`).
- Auto-fit: typography scales via `--k` from 1.00 down to 0.68. Do not edit the
  CSS/JS or template. If `series_fit_check.py` fails or reports TIGHT, shorten
  facts / labels / subs and re-render.

## 3. Edition JSON v2 schema

Path: `/home/workspace/UngalSoththu/site/data/mtc-series-editions/<slug>-<YYYY-MM-DD>.json`

Top-level fields (fixed + per-edition):

```json
{
  "series": "route-roll-call", "agency": "MTC", "title": "ROUTE ROLL CALL",
  "edition_no": 1, "date_iso": "2026-12-30", "date_label": "WED 30 DEC 2026",
  "time_label": "09:15 IST", "cadence": "09:15 DAILY",
  "series_name": "MTC ACCOUNTABILITY SERIES", "hashtags": "#MTC #YourCommute",
  "hero": {"kind": "subject", "value": "29A", "label": "...", "field": "..."},
  "facts": ["...", "..."],
  "stats": [{"value": "...", "label": "...", "sub": "...", "field": "..."}, {}, {}],
  "lede": "...", "context": ["...", "...", "..."], "method": "...",
  "data_url": "https://mtc.reclaimchennai.city/db/data.json",
  "data_label": "mtc.reclaimchennai.city (reclaim.city, CC BY 4.0)",
  "map_url": "https://mtc.reclaimchennai.city/",
  "ta": { }
}
```

- `edition_no` = newest existing `<slug>-*.json` edition_no + 1, else 1.
- `date_label`: `"DDD DD MMM YYYY"` (e.g. "WED 30 DEC 2026").
- `tweet_url` is added after posting (step 7 below).
- Reference editions with real v2 content (read one before writing):
  `/home/workspace/UngalSoththu/assets/2026-12-30-mtc-series-v2-test/editions/`
  — fleet-card-2026-12-30.json, route-watch-2026-12-29.json,
  route-roll-call-2026-12-30.json, depot-ledger-2026-12-30.json,
  timetable-truth-2026-12-28.json, one-way-street-2026-12-27.json,
  bunching-capital-2026-12-30.json, mtc-register-2026-12-31.json,
  depot-league-2027-01-01.json.

### Tamil `ta` block (mandatory, EN + TA posters)

Natural Tamil, never transliteration. Route numbers, bus ids, place/stop names,
years and digits stay Latin inside Tamil sentences ("29A வழித்தடம்",
"Island Ground", "2026"). Validate the whole file with `python3 -m json.tool`.

Required keys inside `ta`: `title`, `date_label`, `cadence`, `series_name`,
`hero.label`, `facts` (same count as EN), `stats` (list of 3 objects with
`label` + `sub` — no values/fields needed), `lede`, `context`, `method`.
`hero.value` stays as in EN.

- `date_label`: `<வாரநாள்> <DD> <மாதம்> <YYYY>` — weekdays: திங்கள் செவ்வாய்
  புதன் வியாழன் வெள்ளி சனி ஞாயிறு; months: ஜனவரி பிப்ரவரி மார்ச் ஏப்ரல் மே
  ஜூன் ஜூலை ஆகஸ்ட் செப்டம்பர் அக்டோபர் நவம்பர் டிசம்பர்.
- `series_name` "MTC கணக்குத் தொடர்" (rail-reach: "சென்னை ரயில் தொடர்";
  tender-watch: "ஒப்பந்தக் கண்காணிப்புத் தொடர்").
- `ta.title` = the series' Tamil title from this table (matches SERIES_META):

| slug | EN title | cadence (EN) | time_label | ta.title | ta.cadence |
| --- | --- | --- | --- | --- | --- |
| fleet-card | FLEET CARD | 08:15 DAILY | 08:15 IST | பேருந்து கணக்குச் சீட்டு | தினம் 08:15 |
| route-watch | ROUTE WATCH | 19:00 DAILY | 19:00 IST | வழித்தடக் கண்காணிப்பு | தினம் 19:00 |
| slowest-corridor | SLOWEST CORRIDOR | MON 09:45 | 09:45 IST | மிக மெதுவான பாதை | திங்கள் 09:45 |
| ac-promise | AC PROMISE vs DELIVERY | FRI 18:30 | 18:30 IST | AC உறுதி vs நிறைவேற்றம் | வெள்ளி 18:30 |
| ghost-fleet | GHOST FLEET | 20:30 DAILY | 20:30 IST | ஆவி கூட்டம் | தினம் 20:30 |
| diversions | DIVERSIONS | AS IT HAPPENS | HH:MM IST | திருப்புதல்கள் | நிகழும்போது |
| since-1972 | SINCE 1972 | 1st, MONTHLY | 09:30 IST | 1972 முதல் | மாதம் ஒருமுறை, 1-ஆம் தேதி |
| rail-reach | RAIL REACH | WED 08:30 | 08:30 IST | ரயில் எட்டம் | புதன் 08:30 |
| tender-watch | TENDER WATCH | 18:45 DAILY | 18:45 IST | ஒப்பந்தக் கண்காணிப்பு | தினம் 18:45 |
| service-changes | SERVICE CHANGES | 13:00 DAILY | 13:00 IST | சேவை மாற்றங்கள் | தினம் 13:00 |
| route-roll-call | ROUTE ROLL CALL | 09:15 DAILY | 09:15 IST | இன்றைய வழித்தடம் | தினம் 09:15 |
| depot-ledger | DEPOT LEDGER | 12:45 DAILY | 12:45 IST | பணிமனைக் கணக்கு | தினம் 12:45 |
| timetable-truth | TIMETABLE TRUTH | MON 20:00 | 20:00 IST | அட்டவணை உண்மை | திங்கள் 20:00 |
| one-way-street | ONE-WAY STREET | SUN 19:30 | 19:30 IST | ஒருவழிப் பாதை | ஞாயிறு 19:30 |
| bunching-capital | BUNCHING CAPITAL | WED 20:00 | 20:00 IST | குவியும் பேருந்துகள் | புதன் 20:00 |
| mtc-register | MTC REGISTER | THU 13:15 | 13:15 IST | MTC பதிவேடு | வியாழன் 13:15 |
| depot-league | DEPOT LEAGUE | 1st, MONTHLY 13:30 | 13:30 IST | பணிமனைத் தரவரிசை | மாதம் ஒருமுறை, 1-ஆம் தேதி 13:30 |

Slot spacing is deliberate: no two series publish inside the same 15-minute window,
because each edition ends in `publish.sh` (one git push) and simultaneous pushes
race. Keep the times in this table when writing `cadence` / `time_label` / `ta.cadence`.

## 4. Build → check → post → publish (every edition)

1. Write the JSON. Run `python3 -m json.tool <json> > /dev/null`.
2. Render both posters:
   `python3 /home/workspace/UngalSoththu/site/scripts/series_page.py build-edition <json> /tmp/series-build --render`
   → /tmp/series-build/poster.png, poster-ta.png, qrcode.png, qrcode-ta.png.
3. Fit-check: `python3 /home/workspace/UngalSoththu/site/scripts/series_fit_check.py /tmp/series-build`
   must print `FIT OK`. If `FIT FAIL` (OVERFLOW or TIGHT), shorten facts /
   labels / subs, re-render, re-run. Never edit the template CSS.
4. QR check: `zbarimg --raw /tmp/series-build/qrcode.png` must print
   `https://ungalsoththu.github.io/series/<slug>/<YYYY-MM-DD>/` and
   `qrcode-ta.png` the same URL + `ta/`.
5. Compose the tweet(s) ≤ 280 weighted incl. Receipt line and credit; post with
   `use_app_x(username="ungalsoththu")` and BOTH posters; capture the tweet URL.
6. Archive page: add `"tweet_url"` to the JSON, then
   `python3 /home/workspace/UngalSoththu/site/scripts/series_page.py build-edition <json> /home/workspace/UngalSoththu/site/public/series/<slug>/<YYYY-MM-DD>/`
   (no `--render`).
7. Rebuild the series hub so the new slug/edition appears:
   `python3 /home/workspace/UngalSoththu/site/scripts/series_page.py build-indexes /home/workspace/UngalSoththu/site/data/mtc-series-editions /home/workspace/UngalSoththu/site/public/series`
8. Publish: `bash /home/workspace/UngalSoththu/site/scripts/publish.sh "series: <slug> <YYYY-MM-DD> (en+ta)"`.
   The script pushes as ungalsoththu and must print `publish: pushed`. If it
   fails, record the failure (and that the local commit exists) in the note.
9. Archive note: `/home/workspace/UngalSoththu/notes/YYYY-MM-DD-mtc-<note-slug>.md`
   with date/time IST, figures used, source URL, exact tweet(s), tweet URL,
   edition JSON path, edition URL, both poster paths. Do not modify other
   files besides your own edition JSON, your rotation state and the note.
   (rail-reach note: `YYYY-MM-DD-rail-reach.md`; tender-watch:
   `YYYY-MM-DD-tender-watch.md`; diversions: `YYYY-MM-DD-mtc-diversion.md`.)

Rotation convention (Route Roll Call, Depot Ledger): state file
`/home/workspace/UngalSoththu/data/mtc-series-state/<slug>-rotation.json` =
`{"used": ["..."]}`. Candidate list comes from the live data (deterministic
order stated in the series instruction). Pick the first candidate not in
`used`; if all are used, reset `used` to `[]`. Append the posted candidate to
`used` after posting. If a candidate's detail file is missing/broken, skip it
(do not mark it used) and try the next candidate.

## 5. Snapshot ledger

`/home/workspace/UngalSoththu/data/mtc-punctuality-daily.csv` is written daily
at 06:00 IST by `/home/workspace/UngalSoththu/scripts/mtc_punctuality_snapshot.py`
(no X post). One city row + one row per route per snapshot_date, holding the
rollup's trailing-window figure as of that snapshot. Use it only for
week-over-week comparisons of the trailing-window metric; it is not a
disjoint 30-day trip ledger. Timetable Truth is the only series that reads it.
