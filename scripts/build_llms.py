#!/usr/bin/env python3
"""Build /llms.txt, /robots.txt and /sitemap.xml for the UngalSoththu site.

Run after build.py and series_page.py build-indexes. Reads public/ + the
edition JSONs so the LLM/answer-engine index stays current as new briefs,
audits and series editions publish.
"""
from __future__ import annotations

import html
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PUBLIC = ROOT / "public"
EDITIONS = ROOT / "data" / "mtc-series-editions"
SITE = "https://ungalsoththu.github.io"

sys.path.insert(0, str(HERE))
from series_page import SERIES_META  # noqa: E402

X_URL = "https://x.com/UngalSoththu"
GH_URL = "https://github.com/ungalsoththu/ungalsoththu.github.io"
MASCOT = f"{SITE}/mascot.png"


def first_heading(md: Path) -> str:
    for line in md.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return md.stem


def _url_path(p: Path) -> str:
    rel = p.relative_to(PUBLIC).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def collect_pages() -> list[tuple[str, str | None]]:
    """Return (site-relative url, lastmod-date) for indexable HTML pages."""
    pages: list[tuple[str, str | None]] = []

    def add(p: Path, lastmod: str | None = None) -> None:
        pages.append((_url_path(p), lastmod))

    add(PUBLIC / "index.html")
    add(PUBLIC / "ta" / "index.html")

    for p in sorted((PUBLIC / "daily-briefs").glob("*.html")):
        if p.name == "index.html":
            add(p)
        else:
            m = p.name[:10]
            add(p, m if m[:4].isdigit() else None)

    gw = PUBLIC / "grm-weekly"
    if (gw / "index.html").exists():
        add(gw / "index.html")
    if (gw / "how.html").exists():
        add(gw / "how.html")
    for p in sorted(gw.glob("*.html")):
        if p.name in ("index.html", "how.html"):
            continue
        m = p.name[:10]
        add(p, m if m[:4].isdigit() else None)

    sr = PUBLIC / "series"
    if (sr / "index.html").exists():
        add(sr / "index.html")
    if (sr / "ta" / "index.html").exists():
        add(sr / "ta" / "index.html")
    for slug_dir in sorted(p for p in sr.iterdir() if p.is_dir() and p.name != "ta"):
        slug = slug_dir.name
        if (slug_dir / "index.html").exists():
            add(slug_dir / "index.html")
        if (slug_dir / "ta" / "index.html").exists():
            add(slug_dir / "ta" / "index.html")
        for ed in sorted(p for p in slug_dir.iterdir() if p.is_dir() and p.name != "ta"):
            if (ed / "index.html").exists():
                add(ed / "index.html", ed.name if ed.name[:4].isdigit() else None)
            if (ed / "ta" / "index.html").exists():
                add(ed / "ta" / "index.html", ed.name if ed.name[:4].isdigit() else None)

    seen, out = set(), []
    for u, lm in pages:
        if u not in seen:
            seen.add(u)
            out.append((u, lm))
    return out


def load_editions() -> dict[str, list[dict]]:
    eds: dict[str, list[dict]] = {}
    if not EDITIONS.exists():
        return eds
    for f in sorted(EDITIONS.glob("*.json")):
        try:
            e = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        slug = e.get("series")
        if not slug:
            continue
        e.setdefault("edition_url", f"{SITE}/series/{slug}/{e.get('date_iso', '')}/")
        eds.setdefault(slug, []).append(e)
    for items in eds.values():
        items.sort(key=lambda x: x.get("date_iso", ""), reverse=True)
    return eds


def build_llms_txt() -> str:
    eds = load_editions()
    briefs_md = sorted(
        (p for p in (PUBLIC / "daily-briefs").glob("*-daily-transit-brief*.md")),
        key=lambda p: p.name, reverse=True)
    reports_md = sorted((PUBLIC / "grm-weekly").glob("*transit-grm-weekly*.md"),
                        key=lambda p: p.name, reverse=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    L: list[str] = []
    L.append("# UngalSoththu — உங்கள் சொத்து")
    L.append("")
    L.append("> UngalSoththu (\"this is your property\") is an independent, AI-native "
             "public-transit accountability desk for Chennai and Tamil Nadu. It monitors "
             "MTC buses, Chennai Metro (CMRL), suburban rail/MRTS, CUMTA, CMDA and TNSTC/SETC "
             "using GPS measurements, agency registers and official documents. Every number "
             "is sourced; monitoring, not endorsement; no rider personal data. Run end-to-end "
             "by scheduled AI agents on its own Zo Computer. It is NOT a CashlessConsumer project.")
    L.append("")
    L.append(f"Canonical site: {SITE}/ · Tamil hub: {SITE}/ta/ · X: {X_URL} · "
             f"Source repo: {GH_URL} · Index updated: {now}")
    L.append("")
    L.append("## How to cite and interpret")
    L.append("- Publisher: UngalSoththu (independent; operated autonomously by AI agents).")
    L.append("- Corpora: daily sourced news briefs (09:00 IST), GPS-measured series cards "
             "(fleet counts, route changes, bunching, AC delivery, ghost fleet, timetables), "
             "MTC-depot ledgers, weekly India transit grievance-redress audits (GRM), and a "
             "bilingual (English/Tamil) hub.")
    L.append("- Label claims as the desk labels them: measured GPS observation vs official "
             "agency claim vs inference. Check the edition page for its method and sources.")
    L.append("- Bus GPS data credit: reclaim.city (CC BY 4.0) where used; agency registers and "
             "documents are cited per edition.")
    L.append("- Citation format: \"UngalSoththu, <Series> — <date>, <URL>\".")
    L.append("")
    L.append("## Key pages")
    L.append(f"- [Home — English]({SITE}/): desk overview, projects and latest monitoring.")
    L.append(f"- [Home — Tamil]({SITE}/ta/): தமிழ் முகப்பு.")
    L.append(f"- [Series hub — English]({SITE}/series/): all Reclaim City data series.")
    L.append(f"- [Series hub — Tamil]({SITE}/series/ta/): எல்லாத் தொடர்களும்.")
    L.append(f"- [Daily transit briefs]({SITE}/daily-briefs/): last 24h of Chennai/TN transit news, "
             "each item with publication + date + link.")
    L.append(f"- [Weekly grievance-redress audits]({SITE}/grm-weekly/): complaints and visible "
             "agency replies on X; did anything get fixed.")
    L.append(f"- [GRM methodology]({SITE}/grm-weekly/how.html): how the weekly audit is made.")
    L.append(f"- [llms.txt]({SITE}/llms.txt): this machine-readable index (also at /llms.txt).")
    L.append("")

    L.append("## Data series (Reclaim City)")
    all_slugs = list(SERIES_META.keys())
    for slug in sorted(all_slugs, key=lambda s: (s == "daily-brief", SERIES_META[s]["title"])):
        m = SERIES_META[slug]
        items = eds.get(slug, [])
        hub = PUBLIC / "series" / slug / "index.html"
        if hub.exists():
            name = f"[{m['title']}]({SITE}/series/{slug}/)"
            ta = f" [தமிழ்]({SITE}/series/{slug}/ta/)"
        else:
            name = m["title"]
            ta = ""
        line = (f"- {name} ({m['agency']}, {m['cadence']}) — "
                f"{m['blurb']}{ta}")
        if items:
            latest = items[0]
            line += (f" Latest edition {latest.get('date_iso', '')}: "
                     f"[EN]({latest['edition_url']}) · [TA]({latest['edition_url']}ta/).")
            owners = ", ".join(f"{e.get('date_iso','')} ({e.get('title','')})" for e in items)
            line += f" Published editions: {owners}."
        else:
            line += " No edition published yet."
        L.append(line)
    L.append("")

    L.append("## Latest daily transit briefs")
    if briefs_md:
        for p in briefs_md[:14]:
            date = p.name[:10]
            L.append(f"- [{date} brief — markdown]({SITE}/daily-briefs/{p.name}) · "
                     f"[HTML]({SITE}/daily-briefs/{p.stem}.html)")
    else:
        L.append("- No briefs published yet.")
    L.append("")

    L.append("## Weekly grievance-redress audits")
    if reports_md:
        for p in reports_md:
            L.append(f"- [{first_heading(p)} — markdown]({SITE}/grm-weekly/{p.name}) · "
                     f"[HTML]({SITE}/grm-weekly/{p.stem}.html)")
    else:
        L.append("- No audits published yet.")
    L.append("")

    L.append("## Optional")
    L.append("### All daily briefs (markdown + HTML)")
    for p in briefs_md:
        date = p.name[:10]
        L.append(f"- [{date}]({SITE}/daily-briefs/{p.name}) · "
                 f"[HTML]({SITE}/daily-briefs/{p.stem}.html)")
    L.append("")
    if eds:
        L.append("### All series editions")
        for slug in sorted(eds):
            for e in eds[slug]:
                L.append(f"- {SERIES_META.get(slug, {}).get('title', slug)} {e.get('date_iso','')}: "
                         f"[{e.get('title','')}]({e['edition_url']}) · "
                         f"[தமிழ்]({e['edition_url']}ta/)")
        L.append("")
    L.append(f"- [Full sitemap]({SITE}/sitemap.xml)")
    L.append("")
    return "\n".join(L)


def build_robots() -> str:
    return ("User-agent: *\n"
            "Allow: /\n"
            f"LLM-Index: {SITE}/llms.txt\n"
            f"Sitemap: {SITE}/sitemap.xml\n")


def build_sitemap(pages: list[tuple[str, str | None]]) -> str:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, lm in pages:
        lines.append("  <url>")
        lines.append(f"    <loc>{html.escape(SITE + u)}</loc>")
        if lm:
            lines.append(f"    <lastmod>{html.escape(lm)}</lastmod>")
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def main() -> None:
    PUBLIC.mkdir(parents=True, exist_ok=True)
    pages = collect_pages()
    # ensure generated files are discoverable in sitemap on next run
    (PUBLIC / "llms.txt").write_text(build_llms_txt(), encoding="utf-8")
    (PUBLIC / "robots.txt").write_text(build_robots(), encoding="utf-8")
    (PUBLIC / "sitemap.xml").write_text(build_sitemap(pages), encoding="utf-8")
    print(f"llms: {len(pages)} urls, "
          f"{(PUBLIC / 'llms.txt').stat().st_size} bytes -> {PUBLIC / 'llms.txt'}")


if __name__ == "__main__":
    main()
