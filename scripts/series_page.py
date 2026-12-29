#!/usr/bin/env python3
"""UngalSoththu — Reclaim City series pages (mascot blue/white "HyperFrames-style" pages).

One edition JSON -> one archived page + one X poster + one QR.

  build-edition  <edition.json> <outdir> [--render]
      writes <outdir>/index.html   (poster canvas + full receipt, links, archive)
             <outdir>/poster.html  (exact 1080x1350 canvas, for screenshotting)
             <outdir>/qrcode.png   (QR -> the archived edition URL)
             <outdir>/mascot.png   (desk mascot, copied next to the page)
             <outdir>/poster.png   (only with --render; agent-browser screenshot)

  build-indexes  <editions-dir> <series-public-dir>
      reads every *.json edition -> writes  series/index.html  (hub)
                                       series/<slug>/index.html (series archive)

URLs (fixed): https://ungalsoththu.github.io/series/<slug>/<YYYY-MM-DD>/

Design language v2 — "Mascot blueprint" (white + blue, from the UngalSoththu
bus mascot): paper #ffffff, ink #1f2c4e, royal #2f4d95, sky #58b7d8,
cheek orange #d9772b, deep navy footer #1c2a4a. Anton / Oswald / Share Tech
Mono / Noto Sans Tamil. Poster: mascot on the side, URLs in the footer band.
"""
from __future__ import annotations

import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

SITE = "https://ungalsoththu.github.io"
MASCOT = Path(__file__).resolve().parent / "mascot.png"
FONT_LINK = (
    '<link href="https://fonts.googleapis.com/css2?family=Anton'
    "&family=Oswald:wght@500;600;700&family=Share+Tech+Mono"
    '&family=Noto+Sans+Tamil:wght@600;700&display=swap" rel="stylesheet">'
)

# --------------------------------------------------------------------------- CSS

POSTER_CSS = """
:root{--paper:#ffffff;--ink:#1f2c4e;--royal:#2f4d95;--sky:#58b7d8;--skypale:#d9ecf6;
  --orange:#d9772b;--steel:#5f6e8f;--line:#d5e0ee;--deep:#1c2a4a}
*{margin:0;padding:0;box-sizing:border-box}
html,body{background:#e9eef5}
.canvas{width:1080px;height:1350px;position:relative;overflow:hidden;
  background:var(--paper);color:var(--ink);font-family:'Oswald','DejaVu Sans',sans-serif;
  outline:3px solid var(--royal);outline-offset:-14px}
.p-grain{position:absolute;inset:0;pointer-events:none;z-index:60;opacity:.5;
  background-image:radial-gradient(rgba(47,77,149,.05) 1px,transparent 1px);
  background-size:4px 4px}
.p-inner{position:absolute;inset:0 0 122px 0;padding:44px 54px 0;display:flex;flex-direction:column}
.p-top{display:flex;justify-content:space-between;align-items:baseline;
  font-family:'Share Tech Mono',monospace;font-size:22px;letter-spacing:5px;color:var(--steel)}
.p-top b{color:var(--royal);font-weight:400}
.p-sched{color:var(--royal);letter-spacing:3px;font-size:22px}
.p-sched .dot{color:var(--orange)}
.p-rule{height:3px;background:var(--royal);margin-top:14px}
.p-head{margin-top:20px;display:flex;gap:26px;align-items:flex-start}
.p-head-main{flex:1;min-width:0}
.p-mascot{flex:0 0 auto;width:236px;position:relative;z-index:5;margin-top:-6px}
.p-mascot img{display:block;width:236px;height:236px}
.p-mascot .plate{border:4px solid var(--sky);border-radius:30px;background:#fff;
  padding:6px;box-shadow:8px 10px 0 var(--skypale)}
.p-chips{display:flex;justify-content:space-between;align-items:center}
.p-chip{font-weight:700;font-size:24px;letter-spacing:3px;color:#fff;
  background:var(--royal);padding:3px 16px;border-radius:6px}
.p-ed{font-family:'Share Tech Mono',monospace;font-size:21px;letter-spacing:3px;color:var(--steel)}
.p-title{font-family:'Anton','DejaVu Sans',sans-serif;font-weight:400;line-height:.87;
  letter-spacing:1px;color:var(--royal);margin-top:8px;max-height:330px;overflow:hidden;
  text-shadow:5px 6px 0 var(--skypale)}
.p-date{font-family:'Share Tech Mono',monospace;font-size:27px;letter-spacing:2px;
  color:var(--orange);margin-top:12px}
.p-board{flex:1;display:flex;flex-direction:column;justify-content:space-around;
  min-height:0;padding:8px 0 2px}
.p-hero-num{font-family:'Anton','DejaVu Sans',sans-serif;font-size:250px;line-height:.82;
  color:var(--royal);letter-spacing:1px;text-shadow:8px 10px 0 var(--skypale)}
.p-hero-num .u{font-size:96px;color:var(--ink);margin-left:10px;letter-spacing:0}
.p-hero-label{font-weight:500;font-size:34px;letter-spacing:1.5px;color:var(--ink);
  margin-top:22px}
.p-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;
  border-top:2px dashed #b9cfe4;padding-top:18px}
.p-stat .v{font-family:'Anton','DejaVu Sans',sans-serif;font-size:70px;line-height:1;
  color:var(--royal);letter-spacing:1px}
.p-stat .v .u{font-size:32px;font-family:'Oswald';font-weight:600;color:var(--steel);
  margin-left:6px;letter-spacing:1px}
.p-stat .l{font-weight:500;font-size:23px;line-height:1.18;color:var(--ink);margin-top:6px}
.p-stat .s{font-family:'Share Tech Mono',monospace;font-size:17px;color:var(--orange);
  margin-top:4px;letter-spacing:.5px}
.p-foot{display:flex;align-items:center;gap:24px;margin-top:14px}
.p-qr{border:4px solid var(--royal);border-radius:14px;padding:10px;line-height:0;
  flex:0 0 auto;background:#fff}
.p-qr img{width:182px;height:182px;display:block;image-rendering:pixelated}
.p-links{flex:1;min-width:0}
.p-k{font-family:'Share Tech Mono',monospace;font-size:19px;letter-spacing:3px;color:var(--steel)}
.p-hash{font-family:'Share Tech Mono',monospace;font-size:26px;letter-spacing:2px;
  color:var(--royal);margin-top:8px}
.p-tag{font-family:'Share Tech Mono',monospace;font-size:17px;letter-spacing:2px;
  color:var(--steel);margin-top:10px}
.p-tag b{color:var(--orange);font-weight:400}
.p-band{position:absolute;left:0;right:0;bottom:0;height:118px;background:var(--deep);
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:9px;
  z-index:20;text-align:center;padding:0 30px}
.p-band .url{font-weight:600;font-size:31px;line-height:1;color:#fff;letter-spacing:.5px;
  word-break:break-all;white-space:nowrap}
.p-band .src{font-family:'Share Tech Mono',monospace;font-size:18px;letter-spacing:.6px;
  color:#9fc3e8;white-space:nowrap}
.p-band .src b{color:#fff;font-weight:400}
.p-band .src .ta{font-family:'Noto Sans Tamil','Lohit Tamil',sans-serif;font-size:19px;
  color:var(--sky);font-weight:700;margin-left:14px}
.p-anim{animation:p-rise .55s cubic-bezier(.2,.7,.2,1) both}
.p-d1{animation-delay:.04s}.p-d2{animation-delay:.10s}.p-d3{animation-delay:.16s}
.p-d4{animation-delay:.24s}.p-d5{animation-delay:.32s}
@keyframes p-rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
html.still .p-anim{animation:none !important}
@media (prefers-reduced-motion:reduce){.p-anim{animation:none !important}}
"""

PAGE_CSS = """
:root{--paper:#ffffff;--ink:#1f2c4e;--royal:#2f4d95;--sky:#58b7d8;--skypale:#d9ecf6;
  --orange:#d9772b;--steel:#5f6e8f;--line:#d5e0ee;--deep:#1c2a4a}
*{margin:0;padding:0;box-sizing:border-box}
body{background:#eef3f9;color:var(--ink);
  font-family:'Oswald','DejaVu Sans',sans-serif;line-height:1.55}
a{color:var(--royal)}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px 64px}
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
.stage{width:100%;max-width:1080px;margin:26px auto 0;position:relative;overflow:hidden;filter:drop-shadow(0 14px 30px rgba(31,44,78,.18))}
.stage .canvas{transform-origin:top left}
.stage-note{max-width:1080px;margin:12px auto 0;font-family:'Share Tech Mono',monospace;
  font-size:13px;letter-spacing:1px;color:var(--steel);text-align:center}
article.receipt{max-width:820px;margin:46px auto 0;background:var(--paper);
  border:1px solid var(--line);border-radius:14px;padding:30px 34px 34px}
.kicker{font-family:'Share Tech Mono',monospace;font-size:14px;letter-spacing:3px;
  color:var(--orange);text-transform:uppercase}
h1.head{font-family:'Anton','DejaVu Sans',sans-serif;font-weight:400;font-size:46px;
  line-height:1.05;color:var(--royal);margin:10px 0 14px;letter-spacing:.5px;
  text-shadow:3px 4px 0 var(--skypale)}
.lede{font-size:22px;font-weight:500;color:var(--ink);margin:0 0 8px}
h2.sec{font-family:'Share Tech Mono',monospace;font-size:14px;letter-spacing:3px;
  text-transform:uppercase;color:var(--orange);margin:36px 0 10px;
  border-top:1px solid var(--line);padding-top:16px}
table.fig{width:100%;border-collapse:collapse;margin-top:6px;font-size:17px}
table.fig th{text-align:left;font-family:'Share Tech Mono',monospace;font-size:12px;
  letter-spacing:1.5px;color:var(--steel);font-weight:400;text-transform:uppercase;
  padding:6px 10px 6px 0;border-bottom:2px solid var(--sky)}
table.fig td{padding:10px 10px 10px 0;border-bottom:1px solid var(--line);
  vertical-align:top;font-weight:500}
table.fig td.v{font-family:'Anton','DejaVu Sans',sans-serif;font-size:30px;color:var(--royal);
  white-space:nowrap;letter-spacing:.5px}
table.fig td.v .u{font-family:'Oswald';font-size:15px;color:var(--steel);margin-left:4px}
table.fig td.f{font-family:'Share Tech Mono',monospace;font-size:13px;color:var(--steel);
  word-break:break-word}
ul.ctx{padding-left:20px;margin:8px 0 0;font-weight:500;font-size:17px}
ul.ctx li{padding:4px 0}
p.method{font-size:16px;color:var(--steel);font-weight:400;max-width:70ch}
ul.links{list-style:none;margin:8px 0 0;padding:0}
ul.links li{padding:7px 0;border-bottom:1px solid var(--line);font-size:17px}
ul.links li a{word-break:break-all}
ul.links .tag{font-family:'Share Tech Mono',monospace;font-size:12px;letter-spacing:1.5px;
  color:var(--steel);display:inline-block;min-width:120px;text-transform:uppercase}
ul.links code{font-family:'Share Tech Mono',monospace;font-size:13px;color:var(--steel);
  word-break:break-all}
ul.editions{list-style:none;margin:8px 0 0;padding:0}
ul.editions li{padding:8px 0;border-bottom:1px solid var(--line);font-size:17px;
  display:flex;gap:14px;align-items:baseline}
ul.editions .d{font-family:'Share Tech Mono',monospace;color:var(--steel);font-size:14px;
  min-width:120px}
ul.editions a{text-decoration:none}
ul.editions a:hover{text-decoration:underline}
ul.editions .cur{color:var(--ink);font-weight:600}
footer.site{margin-top:56px;background:var(--deep);border-radius:14px;padding:22px 26px;
  font-size:14px;color:#9fc3e8;font-weight:400}
footer.site a{color:#fff}
footer.site .ta-line{color:var(--sky);font-weight:700;margin-top:6px}
/* --- hub / series index pages --- */
.hub-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px;
  margin-top:26px}
.hub-card{background:var(--paper);border:1px solid var(--line);border-radius:12px;
  padding:16px 18px;text-decoration:none;display:block;border-top:5px solid var(--sky)}
.hub-card:hover{border-color:var(--royal)}
.hub-card .tag{font-family:'Share Tech Mono',monospace;font-size:12px;letter-spacing:2px;
  color:var(--orange)}
.hub-card h3{font-family:'Anton','DejaVu Sans',sans-serif;font-weight:400;font-size:28px;
  color:var(--royal);letter-spacing:.5px;margin:6px 0 4px;text-shadow:2px 3px 0 var(--skypale)}
.hub-card p{font-size:14px;color:var(--steel);margin:0}
.hub-card .meta{font-family:'Share Tech Mono',monospace;font-size:12px;color:var(--steel);
  margin-top:10px;letter-spacing:1px}
.hub-mascot{display:flex;justify-content:flex-end;margin-top:-8px}
.hub-mascot img{width:120px;height:120px;border-radius:24px;border:3px solid var(--sky);
  background:#fff;box-shadow:6px 8px 0 var(--skypale)}
"""

# ----------------------------------------------------------------------- markup

FIT_JS = """
(function(){
  var q = new URLSearchParams(location.search);
  if (q.has('still') || matchMedia('(prefers-reduced-motion: reduce)').matches)
    document.documentElement.classList.add('still');
  function fitAll(){
    var t = document.querySelector('.p-title');
    if (t) {
      var lo = 56, hi = 210, best = lo;
      while (lo <= hi) {
        var mid = (lo + hi) >> 1;
        t.style.fontSize = mid + 'px';
        if (t.scrollWidth <= t.clientWidth + 1 && t.scrollHeight <= 330) {
          best = mid; lo = mid + 1;
        } else { hi = mid - 1; }
      }
      t.style.fontSize = best + 'px';
    }
    var u = document.querySelector('.p-band .url');
    if (u) {
      for (var fs = 31; fs >= 18; fs--) {
        u.style.fontSize = fs + 'px';
        if (u.scrollWidth <= u.clientWidth + 1) break;
      }
    }
  }
  fitAll();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitAll);
  addEventListener('load', fitAll);
})();
"""


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def poster_markup(e: dict, qr_src: str = "qrcode.png", mascot_src: str = "mascot.png") -> str:
    hero = e["hero"]
    unit = f'<span class="u"> {esc(hero["unit"])}</span>' if hero.get("unit") else ""
    stats = []
    for s in e["stats"]:
        su = f'<span class="u"> {esc(s["unit"])}</span>' if s.get("unit") else ""
        sub = f'<div class="s">{esc(s["sub"])}</div>' if s.get("sub") else ""
        stats.append(
            f'<div class="p-stat"><div class="v">{esc(s["value"])}{su}</div>'
            f'<div class="l">{esc(s["label"])}</div>{sub}</div>'
        )
    ed = f'EDITION {e["edition_no"]:02d}' if e.get("edition_no") else ""
    return f"""<div class="p-grain"></div>
<div class="p-inner">
  <div class="p-top p-anim p-d1">
    <div class="p-brand">UNGAL<b>·</b>SOTHTHU <b>//</b> {esc(e.get("series_name", "MTC ACCOUNTABILITY SERIES"))}</div>
    <div class="p-sched"><span class="dot">●</span> {esc(e["cadence"])}</div>
  </div>
  <div class="p-rule p-anim p-d1"></div>
  <div class="p-head">
    <div class="p-head-main">
      <div class="p-chips p-anim p-d2"><span class="p-chip">[{esc(e["agency"])}]</span><span class="p-ed">{ed}</span></div>
      <h1 class="p-title p-anim p-d2">{esc(e["title"])}</h1>
      <div class="p-date p-anim p-d3">{esc(e["date_label"])} · {esc(e["time_label"])}</div>
    </div>
    <div class="p-mascot p-anim p-d3"><div class="plate"><img src="{esc(mascot_src)}" alt="UngalSoththu bus mascot"></div></div>
  </div>
  <div class="p-board">
    <div class="p-hero p-anim p-d4">
      <div class="p-hero-num">{esc(hero["value"])}{unit}</div>
      <div class="p-hero-label">{esc(hero["label"])}</div>
    </div>
    <div class="p-stats p-anim p-d5">
      {''.join(stats)}
    </div>
  </div>
  <div class="p-foot p-anim p-d5">
    <div class="p-qr"><img src="{esc(qr_src)}" alt="QR code to the archived edition page"></div>
    <div class="p-links">
      <div class="p-k">SCAN FOR THE FULL RECEIPT →</div>
      <div class="p-hash">{esc(e.get("hashtags", "#YourCommute #YourData"))}</div>
      <div class="p-tag">DATA: <b>MEASURED, NOT CLAIMED</b> — GPS-TRACKED, NOT OFFICIAL CLAIMS</div>
    </div>
  </div>
</div>
<div class="p-band">
  <div class="url">{esc(e["edition_url"].replace("https://", ""))}</div>
  <div class="src">DATA: reclaim.city · mtc.reclaimchennai.city <b>(CC BY 4.0)</b><span class="ta">இது உங்கள் சொத்து</span></div>
</div>"""


def build_edition(e: dict, outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)

    # QR -> the permanent edition URL.
    subprocess.run(
        ["qrencode", "-o", str(outdir / "qrcode.png"), "-s", "10", "-m", "2", "-l", "M",
         "--foreground=1F2C4E", "--background=FFFFFF", e["edition_url"]],
        check=True,
    )
    if MASCOT.exists():
        shutil.copyfile(MASCOT, outdir / "mascot.png")

    canvas_open = (
        f'<div class="canvas" id="poster-canvas" data-composition-id="{esc(e["series"])}-{esc(e["date_iso"])}" '
        f'data-width="1080" data-height="1350">'
    )

    poster_html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{esc(e["title"])} — {esc(e["date_iso"])} · UngalSoththu</title>
{FONT_LINK}
<style>html,body{{margin:0}}{POSTER_CSS}</style></head>
<body style="margin:0;width:1080px;height:1350px;overflow:hidden">
{canvas_open}
{poster_markup(e)}
</div>
<script>{FIT_JS}</script>
</body></html>
"""
    (outdir / "poster.html").write_text(poster_html, encoding="utf-8")

    # ----- full archived page -----
    rows = []
    h = e["hero"]
    hu = f'<span class="u"> {esc(h["unit"])}</span>' if h.get("unit") else ""
    rows.append(
        f'<tr><td class="v">{esc(h["value"])}{hu}</td>'
        f'<td>{esc(h["label"])}</td><td class="f">{esc(h.get("field", ""))}</td></tr>'
    )
    for s in e["stats"]:
        su = f'<span class="u"> {esc(s["unit"])}</span>' if s.get("unit") else ""
        lab = esc(s["label"]) + (f'<br><span style="color:var(--steel);font-size:14px">{esc(s["sub"])}</span>' if s.get("sub") else "")
        rows.append(
            f'<tr><td class="v">{esc(s["value"])}{su}</td>'
            f'<td>{lab}</td><td class="f">{esc(s.get("field", ""))}</td></tr>'
        )
    ctx = "".join(f"<li>{esc(c)}</li>" for c in e.get("context", []))
    links = [("data", e.get("data_label", "reclaim.city"), e["data_url"])]
    if e.get("map_url"):
        links.append(("live map", "mtc.reclaimchennai.city — live bus map", e["map_url"]))
    if e.get("tweet_url"):
        links.append(("post", "This edition on X (@UngalSoththu)", e["tweet_url"]))
    links.append(("series", "All editions of this series", e["series_url"]))
    links.append(("hub", "All UngalSoththu series", f"{SITE}/series/"))
    link_html = "\n".join(
        f'<li><span class="tag">{esc(t)}</span><a href="{esc(u)}">{esc(l)}</a>'
        f'<br><code>{esc(u)}</code></li>'
        for t, l, u in links
    )

    title_full = f'{e["title"]} — {e["date_label"].title()}, {e["time_label"]}'
    meta_desc = e["lede"][:300]
    canonical = e["edition_url"]
    og_img = e["edition_url"] + "poster.png"

    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(e["title"])} · {esc(e["date_label"])} · UngalSoththu — உங்கள் சொத்து</title>
<meta name="description" content="{esc(meta_desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(e["title"])} — {esc(e["date_label"])} · UngalSoththu">
<meta property="og:description" content="{esc(meta_desc)}">
<meta property="og:image" content="{esc(og_img)}">
<meta property="og:url" content="{esc(canonical)}">
<meta name="twitter:card" content="summary_large_image">
{FONT_LINK}
<style>{POSTER_CSS}</style>
<style>{PAGE_CSS}</style>
</head>
<body>
<div class="wrap">
<nav class="top">
  <a class="brand" href="/"><img src="mascot.png" alt="UngalSoththu mascot">UNGAL<b>·</b>SOTHTHU <b>·</b> உங்கள் சொத்து</a>
  <div class="links">
    <a href="{esc(e["series_url"])}">Series archive</a>
    <a href="{SITE}/series/">All series</a>
    <a href="{SITE}/daily-briefs/">Daily briefs</a>
    <a href="https://x.com/UngalSoththu">@UngalSoththu ↗</a>
  </div>
</nav>

<div class="stage" id="stage">
  {canvas_open}
  {poster_markup(e)}
  </div>
</div>
<div class="stage-note">&gt;&gt; THE RECEIPT — FIGURES, FIELDS, SOURCES, LINKS</div>

<article class="receipt">
  <div class="kicker">[{esc(e["agency"])}] · {esc(e["title"])} · {esc(e["date_label"])} · {esc(e["time_label"])}</div>
  <h1 class="head">{esc(title_full)}</h1>
  <p class="lede">{esc(e["lede"])}</p>

  <h2 class="sec">The receipt — where every number comes from</h2>
  <table class="fig">
    <tr><th>Figure</th><th>What it measures</th><th>Field in the source</th></tr>
    {''.join(rows)}
  </table>

  <h2 class="sec">How to read it</h2>
  <ul class="ctx">{ctx}</ul>

  <h2 class="sec">Method &amp; source</h2>
  <p class="method">{esc(e["method"])}</p>

  <h2 class="sec">Links</h2>
  <ul class="links">{link_html}</ul>

  <h2 class="sec">Archive</h2>
  <ul class="editions">
    <li><span class="d">{esc(e["date_iso"])}</span><span class="cur">{esc(e["title"])} — this edition</span></li>
  </ul>
  <p class="method">Editions are archived here permanently, newest first, at <a href="{esc(e["series_url"])}">{esc(e["series_url"].replace("https://", ""))}</a>. Posters are attached to each @UngalSoththu post and kept beside the page as <code>poster.png</code>.</p>
</article>

<footer class="site">
  <div>Part of the <a href="{SITE}/">UngalSoththu desk</a> · Monitoring, not endorsement. Every number sourced. No rider personal data.</div>
  <div>Data: <a href="{esc(e["data_url"])}">{esc(e.get("data_label", "reclaim.city"))}</a></div>
  <div class="ta-line">Public transit is a public asset. இது உங்கள் சொத்து.</div>
</footer>
</div>
<script>
(function(){{
  var stage = document.getElementById('stage');
  function fit(){{
    var s = stage.clientWidth / 1080;
    var c = stage.querySelector('.canvas');
    c.style.transform = 'scale(' + s + ')';
    stage.style.height = (1350 * s) + 'px';
  }}
  addEventListener('resize', fit); fit();
}})();
{FIT_JS}
</script>
</body></html>
"""
    (outdir / "index.html").write_text(page, encoding="utf-8")

    if "--render" in sys.argv:
        render_poster(outdir)


def render_poster(outdir: Path) -> None:
    poster_html = (outdir / "poster.html").resolve()
    png = (outdir / "poster.png").resolve()
    url = f"file://{poster_html}?still=1"
    subprocess.run(["agent-browser", "set", "viewport", "1080", "1350"], check=False)
    subprocess.run(["agent-browser", "open", url], check=True)
    subprocess.run(["agent-browser", "wait", "700"], check=True)
    subprocess.run(["agent-browser", "screenshot", "#poster-canvas", str(png)], check=True)
    print(f"poster: {png}")


# ---------------------------------------------------------------------- indexes

SERIES_META = {
    "fleet-card": dict(agency="MTC", title="FLEET CARD", cadence="07:45 DAILY",
                       blurb="Buses on the road vs buses claimed — GPS-measured every morning."),
    "route-watch": dict(agency="MTC", title="ROUTE WATCH", cadence="19:00 DAILY",
                        blurb="Route changes MTC didn't announce, caught from GPS."),
    "slowest-corridor": dict(agency="MTC", title="SLOWEST CORRIDOR", cadence="MON 09:30",
                             blurb="Worst stretch and bunching of the week."),
    "ac-promise": dict(agency="MTC", title="AC PROMISE vs DELIVERY", cadence="FRI 18:30",
                       blurb="Scheduled AC departures vs buses that showed."),
    "ghost-fleet": dict(agency="MTC", title="GHOST FLEET", cadence="20:30 DAILY",
                        blurb="Idle buses at termini — posts when they spike."),
    "diversions": dict(agency="MTC", title="DIVERSIONS", cadence="AS IT HAPPENS",
                       blurb="Police route changes and their MTC service impact."),
    "since-1972": dict(agency="MTC", title="SINCE 1972", cadence="1st, MONTHLY",
                       blurb="One number from MTC's own 54-year record."),
    "rail-reach": dict(agency="CMRL · SR", title="RAIL REACH", cadence="WED 08:30",
                       blurb="How much of Chennai reaches a metro / MRTS / suburban departure in 15 min."),
    "tender-watch": dict(agency="CUMTA · MTC · CMRL · CMDA", title="TENDER WATCH", cadence="18:45 DAILY",
                         blurb="New tenders from the four Chennai transport agencies."),
}


def _hub_template(title: str, body: str, desc: str) -> str:
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · UngalSoththu — உங்கள் சொத்து</title>
<meta name="description" content="{esc(desc)}">
{FONT_LINK}
<style>{POSTER_CSS}</style>
<style>{PAGE_CSS}</style>
</head><body><div class="wrap">
<nav class="top">
  <a class="brand" href="/"><img src="mascot.png" alt="UngalSoththu mascot">UNGAL<b>·</b>SOTHTHU <b>·</b> உங்கள் சொத்து</a>
  <div class="links"><a href="{SITE}/series/">All series</a>
  <a href="{SITE}/daily-briefs/">Daily briefs</a>
  <a href="https://x.com/UngalSoththu">@UngalSoththu ↗</a></div>
</nav>
{body}
<footer class="site">
  <div>Part of the <a href="{SITE}/">UngalSoththu desk</a> · Monitoring, not endorsement. Every number sourced. No rider personal data.</div>
  <div class="ta-line">Public transit is a public asset. இது உங்கள் சொத்து.</div>
</footer></div></body></html>
"""


def build_indexes(editions_dir: Path, series_root: Path) -> None:
    eds: dict[str, list[dict]] = {}
    for f in sorted(editions_dir.glob("*.json")):
        e = _resolve_urls(json.loads(f.read_text(encoding="utf-8")))
        eds.setdefault(e["series"], []).append(e)
    series_root.mkdir(parents=True, exist_ok=True)
    if MASCOT.exists():
        shutil.copyfile(MASCOT, series_root / "mascot.png")

    cards = []
    for slug, items in sorted(eds.items()):
        items.sort(key=lambda x: x["date_iso"], reverse=True)
        meta = SERIES_META.get(slug, {})
        latest = items[0]
        cards.append(f"""<a class="hub-card" href="{esc(latest['series_url'])}">
  <span class="tag">[{esc(latest['agency'])}] · {esc(latest.get('cadence', meta.get('cadence','')))}</span>
  <h3>{esc(latest['title'])}</h3>
  <p>{esc(meta.get('blurb', ''))}</p>
  <div class="meta">LATEST {esc(latest['date_label'])} · {len(items)} EDITION{'S' if len(items)>1 else ''}</div>
</a>""")
    body = f"""<div class="kicker" style="margin-top:26px">UNGALSOTHTHU · RECLAIM CITY SERIES</div>
<h1 class="head">Chennai transit, measured — the series</h1>
<div class="hub-mascot"><img src="mascot.png" alt="UngalSoththu bus mascot"></div>
<p class="lede">Every series runs on Reclaim City's open bus/GPS data (reclaim.city, CC BY 4.0). Each edition is a poster, a page, and a receipt with the field behind every number.</p>
<div class="hub-list">{''.join(cards)}</div>"""
    (series_root / "index.html").write_text(
        _hub_template("Reclaim City series — archive", body,
                      "UngalSoththu series archive — GPS-measured Chennai bus and rail data, one page per edition."),
        encoding="utf-8")

    for slug, items in eds.items():
        items.sort(key=lambda x: x["date_iso"], reverse=True)
        rows = []
        for it in items:
            rows.append(
                f'<li><span class="d">{esc(it["date_iso"])} · {esc(it["time_label"])}</span>'
                f'<a href="{esc(it["edition_url"])}">{esc(it["title"])} — {esc(it["hero"]["value"])} {esc(it["hero"]["label"])}</a></li>'
            )
        latest = items[0]
        meta = SERIES_META.get(slug, {})
        b = f"""<div class="kicker" style="margin-top:26px">[{esc(latest["agency"])}] · {esc(latest.get("cadence", ""))}</div>
<h1 class="head">{esc(latest["title"])}</h1>
<p class="lede">{esc(meta.get("blurb", ""))}</p>
<h2 class="sec">Editions — newest first</h2>
<ul class="editions">{''.join(rows)}</ul>
<p class="method">Every edition is built from <a href="{esc(latest["data_url"])}">{esc(latest.get("data_label", "reclaim.city"))}</a>. Credit: reclaim.city (CC BY 4.0).</p>"""
        d = series_root / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(
            _hub_template(f"{latest['title']} — series archive", b,
                          f"Archive of the {latest['title']} series — UngalSoththu."),
            encoding="utf-8")
    print(f"indexes: {len(eds)} series -> {series_root}")


def _resolve_urls(e: dict) -> dict:
    e.setdefault("series_url", f"{SITE}/series/{e['series']}/")
    e.setdefault("edition_url", f"{e['series_url']}{e['date_iso']}/")
    return e


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    cmd = args[0]
    if cmd == "build-edition":
        e = _resolve_urls(json.loads(Path(args[1]).read_text(encoding="utf-8")))
        build_edition(e, Path(args[2]))
    elif cmd == "build-indexes":
        build_indexes(Path(args[1]), Path(args[2]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
