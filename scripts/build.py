#!/usr/bin/env python3
"""Build the UngalSoththu daily-briefs + GRM-weekly subsites from workspace notes.

Sources (read-only):
  ../../notes/*-daily-transit-brief*.md   -> public/daily-briefs/
  ../../notes/*transit-grm-weekly*.md     -> public/grm-weekly/

Outputs (pre-built static HTML; Astro copies public/ verbatim into dist/):
  public/daily-briefs/index.html + <name>.html
  public/grm-weekly/index.html + <name>.html
  public/og.png (copied from repo root public/ if missing — managed via git)

The Astro hub (src/pages/index.astro, /ta/) links to these subsites.

Zero-dep besides pandoc (system). Deterministic; safe to re-run.
"""
import html
import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
NOTES = SITE.parent / "notes"
PUBLIC = SITE / "public"
BRIEFS = PUBLIC / "daily-briefs"
REPORTS = PUBLIC / "grm-weekly"
SITE_URL = "https://ungalsoththu.github.io"
DETECTION = SITE / "detection"

FONT_LINK = (
    '<link href="https://fonts.googleapis.com/css2?family=Anton'
    "&family=Oswald:wght@500;600;700&family=Share+Tech+Mono"
    '&family=Noto+Sans+Tamil:wght@600;700;900&display=swap" rel="stylesheet">'
)

# v1.1 "Mascot blueprint" design tokens — canonical source: scripts/series_page.py PAGE_CSS
CSS = """
:root{--paper:#ffffff;--ink:#1f2c4e;--royal:#2f4d95;--sky:#58b7d8;--skypale:#d9ecf6;
  --orange:#d9772b;--steel:#5f6e8f;--line:#d5e0ee;--deep:#1c2a4a}
*{margin:0;padding:0;box-sizing:border-box}
body{background:#eef3f9;color:var(--ink);
  font-family:'Oswald','DejaVu Sans',sans-serif;line-height:1.6;font-weight:500}
a{color:var(--royal);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:900px;margin:0 auto;padding:0 20px 64px}
nav.top{display:flex;justify-content:space-between;align-items:center;gap:16px;
  padding:20px 0 16px;border-bottom:2px solid var(--royal);flex-wrap:wrap;
  font-family:'Share Tech Mono',monospace;font-size:15px;letter-spacing:2px}
nav.top .brand{color:var(--ink);text-decoration:none;display:flex;align-items:center;gap:12px}
nav.top .brand img{width:44px;height:44px;border-radius:10px;border:2px solid var(--sky);
  background:#fff;display:block}
nav.top .brand b{color:var(--royal);font-weight:400}
nav.top .links{display:flex;gap:18px;flex-wrap:wrap}
nav.top .links a{text-decoration:none}
nav.top .links a:hover{text-decoration:underline}
.kicker{font-family:'Share Tech Mono',monospace;font-size:14px;letter-spacing:3px;
  color:var(--orange);text-transform:uppercase;margin-top:26px}
h1{font-family:'Anton','DejaVu Sans',sans-serif;font-weight:400;font-size:44px;
  line-height:1.08;color:var(--royal);margin:8px 0 10px;letter-spacing:.5px;
  text-shadow:3px 4px 0 var(--skypale)}
h2{font-family:'Share Tech Mono',monospace;font-size:14px;letter-spacing:3px;
  text-transform:uppercase;color:var(--orange);margin:30px 0 10px;
  border-top:1px solid var(--line);padding-top:16px}
h3{font-family:'Oswald',sans-serif;font-weight:600;font-size:20px;color:var(--royal)}
.updated{font-family:'Share Tech Mono',monospace;font-size:13px;letter-spacing:.5px;
  color:var(--steel);line-height:1.7;margin-top:4px}
.updated a{text-decoration:underline}
.hub-mascot{display:flex;justify-content:flex-end;margin-top:-8px}
.hub-mascot img{width:120px;height:120px;border-radius:24px;border:3px solid var(--sky);
  background:#fff;box-shadow:6px 8px 0 var(--skypale)}
section.brief-list{margin-top:22px;background:var(--paper);border:1px solid var(--line);
  border-radius:14px;padding:6px 26px}
.brief-row{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;
  padding:12px 0;border-bottom:1px solid var(--line)}
.brief-row:last-child{border-bottom:none}
.brief-row .date{min-width:170px;font-family:'Share Tech Mono',monospace;font-size:13px;
  letter-spacing:1px;color:var(--steel)}
.brief-row a{font-weight:600}
.brief-row .meta{color:var(--steel);font-size:14px}
.brief-row .thread{margin-left:auto;font-family:'Share Tech Mono',monospace;font-size:12px;
  letter-spacing:1px;white-space:nowrap}
.brief-row .thread a{font-weight:400}
.card{background:var(--paper);border:1px solid var(--line);border-radius:12px;
  padding:16px 20px;margin:20px 0;border-top:5px solid var(--sky)}
article{background:var(--paper);border:1px solid var(--line);border-radius:14px;
  margin-top:24px;padding:30px 34px 34px}
article h1{font-size:36px;margin:0 0 14px;text-shadow:2px 3px 0 var(--skypale)}
article h2{font-family:'Share Tech Mono',monospace;font-size:13px;letter-spacing:2.5px;
  margin:30px 0 10px}
article h3{margin:20px 0 6px}
article p{margin:10px 0}
article ul,article ol{margin:10px 0 10px 22px}
article li{padding:3px 0}
article strong{font-weight:600}
article a{word-break:break-word;text-decoration:underline}
article blockquote{border-left:3px solid var(--sky);background:#f5f9fd;
  margin:14px 0;padding:8px 16px;border-radius:0 8px 8px 0}
article hr{border:none;border-top:1px solid var(--line);margin:22px 0}
code{font-family:'Share Tech Mono',monospace;font-size:.88em;background:#f2f6fb;
  border:1px solid var(--line);border-radius:4px;padding:1px 5px;color:var(--steel)}
table{width:100%;border-collapse:collapse;margin:14px 0;font-size:16px}
table th{text-align:left;font-family:'Share Tech Mono',monospace;font-size:12px;
  letter-spacing:1.5px;color:var(--steel);font-weight:400;text-transform:uppercase;
  padding:6px 10px 6px 0;border-bottom:2px solid var(--sky)}
table td{padding:9px 10px 9px 0;border-bottom:1px solid var(--line);
  vertical-align:top;font-weight:500}
table .dim{font-weight:400}
.crumb{font-family:'Share Tech Mono',monospace;font-size:13px;letter-spacing:1px;
  color:var(--steel);margin-top:26px}
.crumb a{text-decoration:none}
.cols{display:flex;gap:24px;flex-wrap:wrap}
.cols>div{flex:1;min-width:260px}
.cols ul{padding-left:20px;margin:6px 0}
.dim{color:var(--steel);font-size:.92em;font-weight:400}
footer.site{margin-top:56px;background:var(--deep);border-radius:14px;padding:22px 26px;
  font-size:14px;color:#9fc3e8;font-weight:400;line-height:1.6}
footer.site a{color:#fff;text-decoration:underline}
footer.site .ta-line{color:var(--sky);font-weight:700;margin-top:6px}
"""

HEADER = """<nav class="top">
  <a class="brand" href="/"><img src="/mascot.png" alt="UngalSoththu mascot">UNGAL<b>·</b>SOTHTHU <b>·</b> உங்கள் சொத்து</a>
  <div class="links">
    <a href="/">Home</a>
    <a href="/series/">Series</a>
    <a href="/daily-briefs/">Daily briefs</a>
    <a href="/grm-weekly/">GRM weeklies</a>
    <a href="https://x.com/UngalSoththu">@UngalSoththu ↗</a>
  </div>
</nav>"""

FOOTER = """<footer class="site">
  <div>Part of the <a href="https://ungalsoththu.github.io/">UngalSoththu desk</a> — an <b>AI-native</b> transit &amp; public-assets desk, run on Zo Computer. Monitoring, not endorsement. Every number sourced; sources are linked reports and agency replies, as reported on the cited date. No rider personal data.</div>
  <div class="ta-line">Public transit is a public asset. இது உங்கள் சொத்து.</div>
</footer>"""


def article_jsonld(headline: str, date_iso: str, url: str) -> str:
    data = {"@context": "https://schema.org", "@type": "Article",
            "headline": headline, "url": url, "inLanguage": "en",
            "datePublished": date_iso, "mainEntityOfPage": url,
            "publisher": {"@type": "Organization", "name": "UngalSoththu",
                          "url": SITE_URL, "logo": {"@type": "ImageObject",
                          "url": f"{SITE_URL}/mascot.png"}},
            "author": {"@type": "Organization", "name": "UngalSoththu",
                       "url": SITE_URL}}
    return json.dumps(data, ensure_ascii=False)


def page(title: str, desc: str, body: str, url: str = "", jsonld: str = "") -> str:
    canonical = (f'\n<link rel="canonical" href="{html.escape(url)}">'
                 f'\n<meta property="og:url" content="{html.escape(url)}">') if url else ""
    ld = f'\n<script type="application/ld+json">{jsonld}</script>' if jsonld else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">{canonical}
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE_URL}/og.png">
<link rel="alternate" type="text/markdown" href="{SITE_URL}/llms.txt" title="llms.txt">
<link rel="preconnect" href="https://fonts.googleapis.com">
{FONT_LINK}
<style>{CSS}</style>{ld}
</head>
<body>
<div class="wrap">
{HEADER}
{body}
{FOOTER}
</div>
</body>
</html>
"""


def render_md(md_path: Path) -> str:
    return subprocess.run(
        ["pandoc", "-f", "gfm", "-t", "html5", str(md_path)],
        check=True, capture_output=True, text=True,
    ).stdout

def build_method() -> None:
    """Render public/grm-weekly/how.html from detection/ and publish raw configs."""
    import json
    cfg = json.loads((DETECTION / "grm-detection.json").read_text(encoding="utf-8"))
    evals = json.loads((DETECTION / "eval-set.json").read_text(encoding="utf-8"))

    watch_rows = []
    search_terms = cfg.get("search_terms_by_agency", {})
    for a in cfg["agencies"]:
        hist = ""
        if a.get("handle_history"):
            olds = ", ".join("@" + h["handle"] for h in a["handle_history"])
            hist = f'<div class="dim">was: {html.escape(olds)}</div>'
        terms = ", ".join(search_terms.get(a["id"], []))
        watch_rows.append(
            f'<tr><td>{html.escape(a["name"])}</td><td>@{html.escape(a["handle"])}{hist}</td>'
            f'<td>{html.escape(a["city"])}</td><td>{html.escape(terms)}</td></tr>')
    watch_html = "\n".join(watch_rows)

    inc = "".join(f"<li>{html.escape(x)}</li>" for x in cfg["include"])
    exc = "".join(f"<li>{html.escape(x)}</li>" for x in cfg["exclude"])
    shared_dedupe = (
        f'<li><strong>Shared accounts.</strong> {html.escape(cfg["cross_agency_dedupe_rule"])}</li>'
        if cfg.get("cross_agency_dedupe_rule") else ""
    )
    cats = ", ".join(cfg["categories"])
    n_cases = len(evals["complaint_cases"])
    n_drills = len(evals["known_miss_drills"])
    n_replied = sum(1 for c in evals["complaint_cases"] if c.get("replied"))
    changelog_html = render_md(DETECTION / "CHANGELOG.md")

    body = f"""
<div class="crumb"><a href="index.html">← All audits</a></div>
<h1>How this audit is made — and how it improves</h1>
<div class="updated">The weekly grievance-redress audit is produced by a scheduled agent
running against the watchlist and rules on this page. The configuration is versioned,
published in full, and changes only through a logged decision (see the changelog below).
Config version <strong>{html.escape(cfg['version'])}</strong>, updated {html.escape(cfg['updated'])}.</div>

<h2>The pipeline</h2>
<ol>
<li><strong>Watchlist.</strong> Search the agencies below on X, over the past 7 days, using
the patterns in <code>grm-detection.json</code>: current/history handle mentions and replies,
plus the configured broad-name searches, all date-filtered.</li>
<li><strong>Classify.</strong> Keep passenger grievances about a specific service failure.
Exclude praise, feature requests and official announcements — the full include/exclude
rules are published with the config.</li>
<li><strong>Dedupe.</strong> One incident = one complaint, however many posts; follow-ups
merge into the original.</li>
{shared_dedupe}
<li><strong>Replies.</strong> Detect any visible reply from the agency handle. A reply may be
just a forward or a docket number — acknowledged is explicitly not resolved, and each
report says which.</li>
<li><strong>Measure.</strong> Response rate, category counts, approximate response times
decoded from post IDs.</li>
<li><strong>Publish.</strong> Report goes live here, to the archive index, and a summary to
Telegram the same morning.</li>
<li><strong>Review &amp; improve.</strong> After every run the agent reviews what it may have
missed; watchlist or rule changes land as a new config version with a changelog entry,
and the labeled eval set below is re-checked.</li>
</ol>

<h2>The watchlist</h2>
<table>
<tr><th>Agency</th><th>X handle</th><th>City</th><th>Broad search terms</th></tr>
{watch_html}
</table>
<div class="dim">Handles go stale when agencies rename accounts — a silent week of zero
complaints is treated as a stale-handle smell, not a finding. Previous handles are kept
in the config because riders still tag old names.</div>

<h2>What counts, what doesn't</h2>
<div class="cols">
<div><strong>Included</strong>
<ul>{inc}</ul></div>
<div><strong>Excluded</strong>
<ul>{exc}</ul></div>
</div>
<div class="dim">Categories: {html.escape(cats)}.</div>

<h2>Known limits</h2>
<div class="card">{html.escape(cfg['limits'])}</div>

<h2>The self-improvement loop</h2>
<p>Detection improves through three published artifacts, all in the
<a href="https://github.com/ungalsoththu/ungalsoththu.github.io/tree/main/detection">repo's <code>detection/</code> folder</a>:</p>
<ul>
<li><strong>Config</strong> — <a href="grm-detection.json"><code>grm-detection.json</code></a>: the watchlist,
search patterns, include/exclude and reply rules the agent actually executes.</li>
<li><strong>Changelog</strong> — <a href="CHANGELOG.md"><code>CHANGELOG.md</code></a>: every config change
with the lesson that triggered it.</li>
<li><strong>Eval set</strong> — <a href="eval-set.json"><code>eval-set.json</code></a>: {n_cases} labeled
complaint posts ({n_replied} with known agency replies) plus {n_drills} known-miss drills,
seeded from past audits. After any config change, these must still be detected correctly
before the change ships.</li>
</ul>
{changelog_html}
"""
    (REPORTS / "how.html").write_text(
        page("How the weekly GRM audit is made · UngalSoththu — உங்கள் சொத்து",
             "Methodology of the weekly India transit grievance-redressal audit: "
             "watchlist, detection rules, changelog and labeled eval set.",
             body, url=f"{SITE_URL}/grm-weekly/how.html"),
        encoding="utf-8")
    for name in ("grm-detection.json", "eval-set.json", "CHANGELOG.md"):
        shutil.copyfile(DETECTION / name, REPORTS / name)


def fmt_date(iso: str) -> str:
    d = datetime.strptime(iso, "%Y-%m-%d")
    return d.strftime("%-d %b %Y (%a)")


def brief_meta(md_path: Path) -> dict:
    text = md_path.read_text(encoding="utf-8")
    iso = md_path.stem[:10]
    items = len(re.findall(r"^\d+\.\s+\*\*\[", text, re.M))
    m = re.search(r"## Thread URL\s*\n+\s*(https://\S+)", text)
    thread = m.group(1) if m else None
    skipped = "skipped" in md_path.stem
    return {"iso": iso, "date": fmt_date(iso), "items": items,
            "thread": thread, "skipped": skipped, "name": md_path.stem}


def report_title(md_path: Path) -> str:
    first = md_path.read_text(encoding="utf-8").splitlines()[0]
    return first.lstrip("# ").strip()


def sync_and_render() -> tuple[list[dict], list[dict]]:
    BRIEFS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    briefs: list[dict] = []
    reports: list[dict] = []

    for src in sorted(NOTES.glob("*-daily-transit-brief*.md")):
        dest_md = BRIEFS / src.name
        shutil.copyfile(src, dest_md)
        meta = brief_meta(dest_md)
        meta["href"] = f"{src.stem}.html"
        body = render_md(dest_md)
        title = f"Daily Transit Brief — {meta['iso']} · UngalSoththu"
        (BRIEFS / f"{src.stem}.html").write_text(
            page(title,
                 f"Chennai/Tamil Nadu transit news brief for {meta['date']}, "
                 f"with sources — the UngalSoththu desk.",
                 f'<div class="crumb"><a href="index.html">← All briefs</a></div>'
                 f"<article>{body}</article>",
                 url=f"{SITE_URL}/daily-briefs/{src.stem}.html",
                 jsonld=article_jsonld(title, meta['iso'],
                                       f"{SITE_URL}/daily-briefs/{src.stem}.html")),
            encoding="utf-8")
        briefs.append(meta)

    for src in sorted(NOTES.glob("*transit-grm-weekly*.md")):
        dest_md = REPORTS / src.name
        shutil.copyfile(src, dest_md)
        title = f"{report_title(dest_md)} · UngalSoththu"
        body = render_md(dest_md)
        (REPORTS / f"{src.stem}.html").write_text(
            page(title,
                 "Weekly India transit grievance-redressal audit from the "
                 "UngalSoththu desk — complaints, agency replies, fixes shown.",
                 f'<div class="crumb"><a href="index.html">← All audits</a></div>'
                 f"<article>{body}</article>",
                 url=f"{SITE_URL}/grm-weekly/{src.stem}.html",
                 jsonld=article_jsonld(title, src.stem[:10],
                                       f"{SITE_URL}/grm-weekly/{src.stem}.html")),
            encoding="utf-8")
        reports.append({"iso": src.stem[:10], "name": src.stem,
                        "title": title, "href": f"{src.stem}.html"})

    briefs.sort(key=lambda b: b["iso"], reverse=True)
    reports.sort(key=lambda r: r["iso"], reverse=True)
    return briefs, reports


def build_briefs_index(briefs: list[dict]) -> None:
    rows = []
    for b in briefs:
        if b["skipped"]:
            rows.append(f'<div class="brief-row"><span class="date">{b["date"]}</span>'
                        f'<span class="meta">no brief (fewer than 2 items found)</span></div>')
            continue
        thread = (f'<a href="{b["thread"]}">thread ↗</a>' if b["thread"] else "")
        rows.append(
            f'<div class="brief-row"><span class="date">{b["date"]}</span>'
            f'<span class="meta">{b["items"]} items</span>'
            f'<a href="{b["href"]}">read</a>'
            f'<span class="thread">{thread}</span></div>')
    brief_html = "\n".join(rows) or "<p>No briefs yet.</p>"

    latest = briefs[0]["date"] if briefs and not briefs[0]["skipped"] else "—"
    total_items = sum(b["items"] for b in briefs)
    n = len([b for b in briefs if not b["skipped"]])
    body = f"""
<div class="kicker">UNGALSOTHTHU · DAILY TRANSIT BRIEFS</div>
<h1>Daily transit briefs</h1>
<div class="hub-mascot"><img src="/mascot.png" alt="UngalSoththu bus mascot"></div>
<div class="updated">{n} briefs · {total_items} sourced items · latest {latest}. Each brief rounds up the last 24 hours of Chennai/Tamil Nadu transit news, every item with publication + date + link — the same thread posted daily to <a href="https://x.com/UngalSoththu">@UngalSoththu</a>.</div>
<section class="brief-list">
{brief_html}
</section>

<div class="card">
<strong>About this desk.</strong> "Ithu Ungal Soththu" — this is YOUR property.
Chennai's buses, metros, suburban trains and the agencies that run them are public
assets. UngalSoththu tracks their operations, plans, budgets and the accountability
gaps in between: service changes, fares, fleet, ridership, project progress, audits —
number-led, source-linked, never party-political.
</div>
"""
    (BRIEFS / "index.html").write_text(
        page("Daily Transit Briefs · UngalSoththu — உங்கள் சொத்து",
             "Daily Chennai/Tamil Nadu transit news briefs — sourced, "
             "number-led, riders-first. An AI-native desk.",
             body),
        encoding="utf-8")


def build_reports_index(reports: list[dict]) -> None:
    rep_rows = []
    for r in reports:
        rep_rows.append(
            f'<div class="brief-row"><span class="date">{r["iso"]}</span>'
            f'<a href="{r["href"]}">{html.escape(r["title"])}</a></div>')
    rep_html = "\n".join(rep_rows) or "<p>No weekly reports yet.</p>"

    body = f"""
<div class="kicker">UNGALSOTHTHU · WEEKLY GRIEVANCE-REDRESS AUDITS</div>
<h1>Weekly grievance-redress audits</h1>
<div class="hub-mascot"><img src="/mascot.png" alt="UngalSoththu bus mascot"></div>
<div class="updated">India-wide weekly audit of passenger complaints and visible agency replies on X — acknowledgement is not a fix; we track whether anything was actually resolved.</div>
<div class="card"><strong>How is this made?</strong> A scheduled agent searches a published watchlist, and improves its own detection through a versioned, reviewed process. <a href="how.html">Read the methodology →</a></div>
<section class="brief-list">
{rep_html}
</section>
"""
    (REPORTS / "index.html").write_text(
        page("Weekly Grievance-Redress Audits · UngalSoththu — உங்கள் சொத்து",
             "India-wide weekly transit grievance-redressal audit — "
             "complaints, agency replies, fixes shown.",
             body, url=f"{SITE_URL}/grm-weekly/"),
        encoding="utf-8")


def sync_mascot() -> None:
    """Keep public/mascot.png in step with scripts/mascot.png (nav brand logo)."""
    src = Path(__file__).resolve().parent / "mascot.png"
    if src.exists():
        shutil.copyfile(src, PUBLIC / "mascot.png")


def main() -> None:
    PUBLIC.mkdir(parents=True, exist_ok=True)
    sync_mascot()
    briefs, reports = sync_and_render()
    build_briefs_index(briefs)
    build_reports_index(reports)
    build_method()
    print(f"built: {len(briefs)} briefs, {len(reports)} reports, method page -> {PUBLIC}")


if __name__ == "__main__":
    main()
