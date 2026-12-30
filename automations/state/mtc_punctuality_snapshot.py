#!/usr/bin/env python3
"""Daily MTC punctuality snapshot ledger.

Reads https://mtc.reclaimchennai.city/db/data.json -> directions (trailing
window rollup) and appends one city row + one row per route to
/home/workspace/UngalSoththu/data/mtc-punctuality-daily.csv, keyed by the
snapshot_date (IST date of the rollup's `generated` timestamp). Re-running on
the same day replaces that day's rows (idempotent).

Silent on success. On fetch/parse failure writes a skip note to
notes/YYYY-MM-DD-mtc-punctuality-snapshot-skip.md and exits 0 (no post, no
partial rows).
"""
import csv
import datetime as dt
import io
import json
import os
import sys
import tempfile
import time
import urllib.request

BASE = "/home/workspace/UngalSoththu"
DATA_URL = "https://mtc.reclaimchennai.city/db/data.json"
CSV_PATH = os.path.join(BASE, "data", "mtc-punctuality-daily.csv")
NOTES_DIR = os.path.join(BASE, "notes")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

COLUMNS = [
    "snapshot_date", "generated", "window_start", "window_end", "window_days",
    "kind", "route", "a", "b", "trips", "late", "early", "median_off",
    "slots", "days", "against",
]


def fetch():
    last = None
    for attempt in (1, 2):
        try:
            req = urllib.request.Request(DATA_URL, headers={"User-Agent": "UngalSoththu snapshot/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            last = e
            if attempt == 1:
                time.sleep(5)
    raise last


def write_skip_note(today, err):
    os.makedirs(NOTES_DIR, exist_ok=True)
    path = os.path.join(NOTES_DIR, f"{today}-mtc-punctuality-snapshot-skip.md")
    ts = dt.datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# [MTC] Punctuality snapshot skipped — {today}\n\n")
        f.write(f"- Run: {ts}\n- Source: {DATA_URL}\n- Error: {err!r}\n")
        f.write("- Action: no rows written today; rerun `python3 /home/workspace/UngalSoththu/scripts/mtc_punctuality_snapshot.py` after the source recovers.\n")


def parse_rows(data):
    dirs = data.get("directions") or {}
    gen = data.get("generated")
    if not gen or not dirs.get("city") or not dirs.get("routes"):
        raise ValueError("data.json missing generated/directions")
    gdt = dt.datetime.fromisoformat(gen)
    if gdt.tzinfo is None:
        gdt = gdt.replace(tzinfo=IST)
    snap = gdt.astimezone(IST).date().isoformat()
    days = dirs.get("days") or []
    win_start = days[0] if days else ""
    win_end = days[-1] if days else ""
    win_days = len(days)
    city = dirs["city"]
    rows = [{
        "snapshot_date": snap, "generated": gen, "window_start": win_start,
        "window_end": win_end, "window_days": win_days, "kind": "city",
        "route": "CITY", "a": "", "b": "", "trips": city.get("trips", ""),
        "late": city.get("late", ""), "early": city.get("early", ""),
        "median_off": "", "slots": "", "days": "", "against": "",
    }]
    for r in dirs["routes"]:
        rows.append({
            "snapshot_date": snap, "generated": gen, "window_start": win_start,
            "window_end": win_end, "window_days": win_days, "kind": "route",
            "route": r.get("r", ""), "a": r.get("a", ""), "b": r.get("b", ""),
            "trips": r.get("trips", ""), "late": r.get("late", ""),
            "early": r.get("early", ""), "median_off": r.get("median_off", ""),
            "slots": r.get("slots", ""), "days": r.get("days", ""),
            "against": r.get("against", ""),
        })
    return snap, rows


def write_csv(snap, rows):
    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    existing = []
    if os.path.exists(CSV_PATH):
        with open(CSV_PATH, newline="", encoding="utf-8") as f:
            existing = list(csv.DictReader(f))
    kept = [r for r in existing if r.get("snapshot_date") != snap]
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=COLUMNS, lineterminator="\n")
    w.writeheader()
    for r in kept + rows:
        w.writerow({k: r.get(k, "") for k in COLUMNS})
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(CSV_PATH), prefix=".snap-", suffix=".csv")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(out.getvalue())
    os.replace(tmp, CSV_PATH)


def main():
    today = dt.datetime.now(IST).date().isoformat()
    try:
        data = fetch()
        snap, rows = parse_rows(data)
        write_csv(snap, rows)
    except Exception as e:  # noqa: BLE001
        write_skip_note(today, e)
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
