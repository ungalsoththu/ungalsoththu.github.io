#!/usr/bin/env python3
"""UngalSoththu — Reclaim City series pages (mascot blue/white "HyperFrames-style" pages).

One edition JSON -> one archived page + one X poster + one QR.

  build-edition  <edition.json> <outdir> [--render]
      writes <outdir>/index.html    (poster canvas + full receipt, links, archive)
             <outdir>/ta/index.html (the same edition in Tamil; ta block in the JSON)
             <outdir>/poster.html   (exact 1080x1350 canvas, English)
             <outdir>/poster-ta.html (exact 1080x1350 canvas, Tamil)
             <outdir>/qrcode.png    (QR -> the archived edition URL)
             <outdir>/qrcode-ta.png (QR -> the Tamil page .../ta/)
             <outdir>/mascot.png    (desk mascot, copied next to the page)
             <outdir>/poster.png    (only with --render; English poster)
             <outdir>/poster-ta.png (only with --render; Tamil poster)

      Bilingual: X posts attach poster.png + poster-ta.png. Edition JSON carries an
      optional `ta` block (title, date_label, cadence, series_name, hero.label,
      stats[].label/sub, lede, context[], method); missing keys fall back to English.

  build-indexes  <editions-dir> <series-public-dir>
      reads every *.json edition -> writes  series/index.html       (EN hub)
                                       series/ta/index.html         (TA hub)
                                       series/<slug>/index.html     (EN series archive)
                                       series/<slug>/ta/index.html  (TA series archive)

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
    '&family=Noto+Sans+Tamil:wght@600;700;900&display=swap" rel="stylesheet">'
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
.p-board{--k:1;flex:1;display:flex;flex-direction:column;justify-content:space-around;
  min-height:0;padding:8px 0 2px}
.p-hero-num{font-family:'Anton','DejaVu Sans',sans-serif;font-size:calc(250px*var(--k,1));line-height:.82;
  color:var(--royal);letter-spacing:1px;text-shadow:8px 10px 0 var(--skypale);white-space:nowrap}
.p-hero-num .u{font-size:calc(96px*var(--k,1));color:var(--ink);margin-left:10px;letter-spacing:0}
.p-hero-label{font-weight:500;font-size:calc(34px*var(--k,1));letter-spacing:1.5px;color:var(--ink);
  margin-top:calc(22px*var(--k,1))}
/* v2 — subject hero: a route / depot / stop name, auto-fit by JS */
.p-hero-num.subj{display:block;max-height:190px;overflow:hidden;white-space:nowrap;
  font-size:170px;line-height:.92}
.p-hero.subj .p-hero-label{font-weight:600;font-size:calc(40px*var(--k,1));margin-top:calc(16px*var(--k,1));line-height:1.2;
  letter-spacing:.5px}
.p-hero.subj .p-hero-label.ta-f{letter-spacing:0;font-weight:700;font-size:calc(34px*var(--k,1));line-height:1.4}
/* v2 — public-facing facts straight from the lede */
.p-facts{display:flex;flex-direction:column;gap:calc(8px*var(--k,1));margin-top:calc(16px*var(--k,1));padding-left:18px;
  border-left:6px solid var(--orange)}
.p-facts p{font-weight:500;font-size:calc(28px*var(--k,1));line-height:1.25;color:var(--ink);letter-spacing:.2px}
.p-facts p.ta-f{font-family:'Noto Sans Tamil','Lohit Tamil',sans-serif;font-size:calc(26px*var(--k,1));
  line-height:1.4;letter-spacing:0;font-weight:600}
.p-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:calc(22px*var(--k,1));
  border-top:2px dashed #b9cfe4;padding-top:calc(18px*var(--k,1))}
.p-stat .v{font-family:'Anton','DejaVu Sans',sans-serif;font-size:calc(70px*var(--k,1));line-height:1;
  color:var(--royal);letter-spacing:1px}
.p-stat .v .u{font-size:calc(32px*var(--k,1));font-family:'Oswald';font-weight:600;color:var(--steel);
  margin-left:6px;letter-spacing:1px}
.p-stat .l{font-weight:500;font-size:calc(23px*var(--k,1));line-height:1.18;color:var(--ink);margin-top:calc(6px*var(--k,1))}
.p-stat .s{font-family:'Share Tech Mono',monospace;font-size:calc(19px*var(--k,1));color:#a1520f;
  margin-top:calc(5px*var(--k,1));letter-spacing:.3px;line-height:1.2}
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
/* --- Tamil edition (poster-ta / ta pages): Anton has no Tamil glyphs -> Noto Sans Tamil --- */
.p-title.ta-t{font-family:'Noto Sans Tamil','Lohit Tamil','DejaVu Sans',sans-serif;
  font-weight:900;line-height:1.3;letter-spacing:0;text-shadow:4px 5px 0 var(--skypale);
  max-height:348px}
.ta-f{font-family:'Noto Sans Tamil','Lohit Tamil','DejaVu Sans',sans-serif}
.p-top .ta-ser{font-family:'Noto Sans Tamil','Lohit Tamil',sans-serif;font-size:20px;
  letter-spacing:0;font-weight:700}
.p-ed.ta-f{letter-spacing:0}
.p-date.ta-f{letter-spacing:0}
.p-hero-label.ta-f{letter-spacing:0;font-weight:600;line-height:1.35}
.p-stat .l.ta-f{letter-spacing:0;line-height:1.32;font-size:calc(23px*var(--k,1));margin-top:calc(6px*var(--k,1))}
.p-k.ta-f{letter-spacing:0;font-weight:600;font-size:21px;line-height:1.3}
.p-tag.ta-f{letter-spacing:0}
.p-band .src.ta-f{letter-spacing:0}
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
.lede-fact{font-size:19px;font-weight:600;color:var(--ink);margin:0 0 8px;
  border-left:4px solid var(--orange);padding-left:12px}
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
      var cap = parseInt(getComputedStyle(t).maxHeight, 10) || 330;
      var lo = 56, hi = 210, best = lo;
      while (lo <= hi) {
        var mid = (lo + hi) >> 1;
        t.style.fontSize = mid + 'px';
        if (t.scrollWidth <= t.clientWidth + 1 && t.scrollHeight <= cap) {
          best = mid; lo = mid + 1;
        } else { hi = mid - 1; }
      }
      t.style.fontSize = best + 'px';
    }
    var hp = document.querySelector('.p-hero-num.subj');
    if (hp) {
      var hcap = parseInt(getComputedStyle(hp).maxHeight, 10) || 190;
      var hlo = 48, hhi = 230, hbest = hlo;
      while (hlo <= hhi) {
        var hmid = (hlo + hhi) >> 1;
        hp.style.fontSize = hmid + 'px';
        if (hp.scrollWidth <= hp.clientWidth + 1 && hp.scrollHeight <= hcap + 1) {
          hbest = hmid; hlo = hmid + 1;
        } else { hhi = hmid - 1; }
      }
      hp.style.fontSize = hbest + 'px';
      hp.dataset.fit = hbest;
    }
    /* v2.1 — number hero: keep "~1 lakh" / "1,404 buses" on one line, shrink to fit width */
    var hn = document.querySelector('.p-hero-num:not(.subj)');
    if (hn) {
      var nlo = 60, nhi = 250, nbest = nlo;
      while (nlo <= nhi) {
        var nmid = (nlo + nhi) >> 1;
        hn.style.fontSize = nmid + 'px';
        if (hn.scrollWidth <= hn.clientWidth + 1) { nbest = nmid; nlo = nmid + 1; }
        else { nhi = nmid - 1; }
      }
      hn.style.fontSize = nbest + 'px';
    }
    var board = document.querySelector('.p-board');
    if (board) {
      var subj = document.querySelector('.p-hero-num.subj');
      var hbase = subj ? parseFloat(subj.dataset.fit || '170') : 0;
      for (var k = 1; k >= 0.68; k = Math.round((k - 0.02) * 100) / 100) {
        board.style.setProperty('--k', k);
        if (subj) {
          subj.style.fontSize = Math.max(40, Math.floor(hbase * Math.min(1, k + 0.1))) + 'px';
          var hcap2 = (parseInt(getComputedStyle(subj).maxHeight, 10) || 190);
          if (subj.scrollHeight > hcap2 + 1) subj.style.fontSize = Math.floor(parseFloat(subj.style.fontSize) * hcap2 / subj.scrollHeight) + 'px';
        }
        var foot = document.querySelector('.p-foot');
        var st = document.querySelector('.p-stats');
        var hf = document.querySelector('.p-hero');
        var ok = board.scrollHeight <= board.clientHeight + 1;
        if (ok && foot && st) ok = st.getBoundingClientRect().bottom <= foot.getBoundingClientRect().top + 1;
        if (ok && hf) ok = hf.getBoundingClientRect().top >= board.getBoundingClientRect().top - 1;
        if (ok) break;
      }
    }
    var u = document.querySelector('.p-band .url');
    if (u) {
      for (var fs = 31; fs >= 18; fs--) {
        u.style.fontSize = fs + 'px';
        if (u.scrollWidth <= u.clientWidth + 1) break;
      }
    }
    var tg = document.querySelector('.p-tag');
    if (tg) {
      for (var tfs = 17; tfs >= 11; tfs--) {
        tg.style.fontSize = tfs + 'px';
        if (tg.scrollWidth <= tg.clientWidth + 1) break;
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


POSTER_STRINGS = {
    "en": dict(scan="SCAN FOR THE FULL RECEIPT →",
               measured='DATA: <b>MEASURED, NOT CLAIMED</b> — GPS-TRACKED, NOT OFFICIAL CLAIMS',
               band='DATA: {data_label}'
                    '<span class="ta">இது உங்கள் சொத்து</span>',
               ed="EDITION", series="MTC ACCOUNTABILITY SERIES"),
    "ta": dict(scan="முழு ரசீதுக்கு ஸ்கேன் செய்யுங்கள் →",
               measured='தரவு: <b>அளந்த எண்கள், கூற்றுகளல்ல</b> — GPS அளவீடு, அதிகாரப்பூர்வ கூற்றல்ல',
               band='தரவு: {data_label}'
                    '<span class="ta">இது உங்கள் சொத்து</span>',
               ed="பதிப்பு", series="MTC கணக்குத் தொடர்"),
}


def localized(e: dict, lang: str) -> dict:
    """Edition dict merged with its `ta` block for Tamil display (missing keys fall back to English)."""
    if lang != "ta" or not e.get("ta"):
        return e
    ta = e["ta"]
    d = {**e, **{k: v for k, v in ta.items() if k not in ("hero", "stats")}}
    d["hero"] = {**e["hero"], **ta.get("hero", {})}
    ta_stats = ta.get("stats", [])
    d["stats"] = [{**s, **(ta_stats[i] if i < len(ta_stats) else {})}
                  for i, s in enumerate(e["stats"])]
    return d


def poster_markup(e: dict, lang: str = "en", qr_src: str = "qrcode.png",
                  mascot_src: str = "mascot.png") -> str:
    d = localized(e, lang)
    data_label = esc(d.get("data_label", "reclaim.city · mtc.reclaimchennai.city (CC BY 4.0)"))
    meta = SERIES_META.get(e.get("series", ""), {})
    tagline = meta.get("tag_ta" if lang == "ta" else "tag_en")
    base_str = dict(POSTER_STRINGS[lang])
    if tagline:
        base_str["measured"] = tagline
    s = {**base_str, "band": base_str["band"].format(data_label=data_label)}
    taf = " ta-f" if lang == "ta" else ""
    hero = d["hero"]
    unit = f'<span class="u"> {esc(hero["unit"])}</span>' if hero.get("unit") else ""
    subj = hero.get("kind") == "subject"
    hero_cls = "p-hero p-anim p-d4 subj" if subj else "p-hero p-anim p-d4"
    num_cls = "p-hero-num subj" if subj else "p-hero-num"
    facts = []
    for fx in (d.get("facts") or []):
        facts.append(f'<p class="{taf.strip()}">{esc(fx)}</p>')
    facts_html = f'<div class="p-facts">{"" .join(facts)}</div>' if facts else ""
    stats = []
    for st in d["stats"]:
        su = f'<span class="u"> {esc(st["unit"])}</span>' if st.get("unit") else ""
        sub = f'<div class="s">{esc(st["sub"])}</div>' if st.get("sub") else ""
        stats.append(
            f'<div class="p-stat"><div class="v">{esc(st["value"])}{su}</div>'
            f'<div class="l{taf}">{esc(st["label"])}</div>{sub}</div>'
        )
    ed = f'{s["ed"]} {d["edition_no"]:02d}' if d.get("edition_no") else ""
    series_name = d.get("series_name") or s["series"]
    ser = esc(series_name)
    if lang == "ta":
        ser = f'<span class="ta-ser">{ser}</span>'
    title_cls = "p-title p-anim p-d2" + (" ta-t" if lang == "ta" else "")
    return f"""<div class="p-grain"></div>
<div class="p-inner">
  <div class="p-top p-anim p-d1">
    <div class="p-brand">UNGAL<b>·</b>SOTHTHU <b>//</b> {ser}</div>
    <div class="p-sched"><span class="dot">●</span> {esc(d["cadence"])}</div>
  </div>
  <div class="p-rule p-anim p-d1"></div>
  <div class="p-head">
    <div class="p-head-main">
      <div class="p-chips p-anim p-d2"><span class="p-chip">[{esc(d["agency"])}]</span><span class="p-ed{taf}">{ed}</span></div>
      <h1 class="{title_cls}">{esc(d["title"])}</h1>
      <div class="p-date p-anim p-d3{taf}">{esc(d["date_label"])} · {esc(d["time_label"])}</div>
    </div>
    <div class="p-mascot p-anim p-d3"><div class="plate"><img src="{esc(mascot_src)}" alt="UngalSoththu bus mascot"></div></div>
  </div>
  <div class="p-board">
    <div class="{hero_cls}">
      <div class="{num_cls}">{esc(hero["value"])}{unit}</div>
      <div class="p-hero-label{taf}">{esc(hero["label"])}</div>
      {facts_html}
    </div>
    <div class="p-stats p-anim p-d5">
      {''.join(stats)}
    </div>
  </div>
  <div class="p-foot p-anim p-d5">
    <div class="p-qr"><img src="{esc(qr_src)}" alt="QR code to the archived edition page"></div>
    <div class="p-links">
      <div class="p-k{taf}">{s["scan"]}</div>
      <div class="p-hash">{esc(d.get("hashtags", "#YourCommute #YourData"))}</div>
      <div class="p-tag{taf}">{s["measured"]}</div>
    </div>
  </div>
</div>
<div class="p-band">
  <div class="url">{esc(d["edition_url"].replace("https://", ""))}</div>
  <div class="src{taf}">{s["band"]}</div>
</div>"""


def build_edition(e: dict, outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)

    # QR -> the permanent edition URL (Tamil QR -> the Tamil page).
    subprocess.run(
        ["qrencode", "-o", str(outdir / "qrcode.png"), "-s", "10", "-m", "2", "-l", "M",
         "--foreground=1F2C4E", "--background=FFFFFF", e["edition_url"]],
        check=True,
    )
    subprocess.run(
        ["qrencode", "-o", str(outdir / "qrcode-ta.png"), "-s", "10", "-m", "2", "-l", "M",
         "--foreground=1F2C4E", "--background=FFFFFF", e["edition_url"] + "ta/"],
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

    # ----- Tamil poster -----
    dta = localized(e, "ta")
    poster_ta_html = f"""<!doctype html>
<html lang="ta"><head><meta charset="utf-8">
<title>{esc(dta.get("title", e["title"]))} — {esc(e["date_iso"])} · உங்கள் சொத்து</title>
{FONT_LINK}
<style>html,body{{margin:0}}{POSTER_CSS}</style></head>
<body style="margin:0;width:1080px;height:1350px;overflow:hidden">
{canvas_open}
{poster_markup(e, lang="ta", qr_src="qrcode-ta.png")}
</div>
<script>{FIT_JS}</script>
</body></html>
"""
    (outdir / "poster-ta.html").write_text(poster_ta_html, encoding="utf-8")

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
    hreflang = (f'\n<link rel="alternate" hreflang="en" href="{esc(canonical)}">'
                f'\n<link rel="alternate" hreflang="ta" href="{esc(canonical)}ta/">'
                f'\n<link rel="alternate" hreflang="x-default" href="{esc(canonical)}">')
    ld = json.dumps({
        "@context": "https://schema.org", "@type": "Article",
        "headline": f'{e["title"]} — {e["date_label"]}',
        "description": meta_desc, "datePublished": e["date_iso"],
        "url": canonical, "mainEntityOfPage": canonical, "inLanguage": "en",
        "isPartOf": {"@type": "WebSite", "name": "UngalSoththu", "url": SITE},
        "publisher": {"@type": "Organization", "name": "UngalSoththu", "url": SITE,
                      "logo": {"@type": "ImageObject", "url": f"{SITE}/mascot.png"}},
        "author": {"@type": "Organization", "name": "UngalSoththu", "url": SITE}},
        ensure_ascii=False)

    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(e["title"])} · {esc(e["date_label"])} · UngalSoththu — உங்கள் சொத்து</title>
<meta name="description" content="{esc(meta_desc)}">
<link rel="canonical" href="{esc(canonical)}">{hreflang}
<link rel="alternate" type="text/markdown" href="{SITE}/llms.txt" title="llms.txt">
<script type="application/ld+json">{ld}</script>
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
    <a href="ta/"><b>தமிழ் →</b></a>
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
  {''.join(f'<p class="lede-fact">{esc(x)}</p>' for x in (e.get("facts") or []))}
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
  <p class="method">Editions are archived here permanently, newest first, at <a href="{esc(e["series_url"])}">{esc(e["series_url"].replace("https://", ""))}</a>. Both posters (English <code>poster.png</code> · Tamil <code>poster-ta.png</code>) are attached to each @UngalSoththu post and kept beside the page. Tamil readers: this page is also in Tamil at <a href="ta/" lang="ta">ta/</a>.</p>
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

    # ----- Tamil archived page (ta/index.html) -----
    ta_dir = outdir / "ta"
    ta_dir.mkdir(parents=True, exist_ok=True)
    (ta_dir / "index.html").write_text(ta_edition_page(e, dta), encoding="utf-8")

    if "--render" in sys.argv:
        render_poster(outdir)


TA_PAGE_CSS = ("body,h1.head,h2.sec,.lede,article.receipt,nav.top,footer.site,ul.ctx,"
               "ul.links,ul.editions,p.method,table.fig td,.stage-note"
               "{font-family:'Noto Sans Tamil','Oswald','DejaVu Sans',sans-serif}\n"
               "h1.head{font-weight:900}\n"
               "table.fig td.v{font-family:'Anton','DejaVu Sans',sans-serif}\n"
               "nav.top .brand{font-family:'Share Tech Mono',monospace}")

TA_LINK_TAGS = [("தரவு", "data"), ("நேரலை வரைபடம்", "live map"), ("X பதிவு", "post"),
                ("தொடர் காப்பகம்", "series"), ("எல்லாத் தொடர்கள்", "hub")]


def ta_edition_page(e: dict, dta: dict) -> str:
    """Full Tamil edition page at <edition>/ta/index.html (asset prefix ../)."""
    rows = []
    h = dta["hero"]
    hu = f'<span class="u"> {esc(h["unit"])}</span>' if h.get("unit") else ""
    rows.append(
        f'<tr><td class="v">{esc(h["value"])}{hu}</td>'
        f'<td>{esc(h["label"])}</td><td class="f">{esc(h.get("field", ""))}</td></tr>'
    )
    for s in dta["stats"]:
        su = f'<span class="u"> {esc(s["unit"])}</span>' if s.get("unit") else ""
        lab = esc(s["label"]) + (f'<br><span style="color:var(--steel);font-size:14px">{esc(s["sub"])}</span>' if s.get("sub") else "")
        rows.append(
            f'<tr><td class="v">{esc(s["value"])}{su}</td>'
            f'<td>{lab}</td><td class="f">{esc(s.get("field", ""))}</td></tr>'
        )
    ctx = "".join(f"<li>{esc(c)}</li>" for c in dta.get("context", e.get("context", [])))
    ta_tag = {en: ta for ta, en in TA_LINK_TAGS}
    links = [(ta_tag["data"], e.get("data_label", "reclaim.city"), e["data_url"])]
    if e.get("map_url"):
        links.append((ta_tag["live map"], "mtc.reclaimchennai.city — live bus map", e["map_url"]))
    if e.get("tweet_url"):
        links.append((ta_tag["post"], "This edition on X (@UngalSoththu)", e["tweet_url"]))
    links.append((ta_tag["series"], "இத் தொடரின் எல்லாப் பதிப்புகள்", e["series_url"] + "ta/"))
    links.append((ta_tag["hub"], "UngalSoththu எல்லாத் தொடர்கள்", f"{SITE}/series/ta/"))
    link_html = "\n".join(
        f'<li><span class="tag">{esc(t)}</span><a href="{esc(u)}">{esc(l)}</a>'
        f'<br><code>{esc(u)}</code></li>'
        for t, l, u in links
    )
    ta_title_full = f'{dta.get("title", e["title"])} — {dta.get("date_label", e["date_label"])}, {e["time_label"]}'
    ta_lede = dta.get("lede", e["lede"])
    ta_method = dta.get("method", e["method"])
    ta_canonical = e["edition_url"] + "ta/"
    ta_desc = ta_lede[:300]
    ta_og = ta_canonical + "poster-ta.png"
    ta_headline = f'{dta.get("title", e["title"])} — {dta.get("date_label", e["date_label"])}'
    ta_ld = json.dumps({
        "@context": "https://schema.org", "@type": "Article",
        "headline": ta_headline, "description": ta_desc,
        "datePublished": e["date_iso"], "url": ta_canonical,
        "mainEntityOfPage": ta_canonical, "inLanguage": "ta",
        "isPartOf": {"@type": "WebSite", "name": "UngalSoththu", "url": SITE},
        "publisher": {"@type": "Organization", "name": "UngalSoththu", "url": SITE,
                      "logo": {"@type": "ImageObject", "url": f"{SITE}/mascot.png"}},
        "author": {"@type": "Organization", "name": "UngalSoththu", "url": SITE}},
        ensure_ascii=False)
    return f"""<!doctype html>
<html lang="ta"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(dta.get("title", e["title"]))} · {esc(dta.get("date_label", e["date_label"]))} · உங்கள் சொத்து</title>
<meta name="description" content="{esc(ta_desc)}">
<link rel="canonical" href="{esc(ta_canonical)}">
<link rel="alternate" hreflang="en" href="{esc(e["edition_url"])}">
<link rel="alternate" hreflang="ta" href="{esc(ta_canonical)}">
<link rel="alternate" hreflang="x-default" href="{esc(e["edition_url"])}">
<link rel="alternate" type="text/markdown" href="{SITE}/llms.txt" title="llms.txt">
<script type="application/ld+json">{ta_ld}</script>
<meta property="og:title" content="{esc(dta.get("title", e["title"]))} — {esc(dta.get("date_label", e["date_label"]))} · உங்கள் சொத்து">
<meta property="og:description" content="{esc(ta_desc)}">
<meta property="og:image" content="{esc(ta_og)}">
<meta property="og:url" content="{esc(ta_canonical)}">
<meta name="twitter:card" content="summary_large_image">
{FONT_LINK}
<style>{POSTER_CSS}</style>
<style>{PAGE_CSS}</style>
<style>{TA_PAGE_CSS}</style>
</head>
<body>
<div class="wrap">
<nav class="top">
  <a class="brand" href="{SITE}/"><img src="../mascot.png" alt="UngalSoththu mascot">UNGAL<b>·</b>SOTHTHU <b>·</b> உங்கள் சொத்து</a>
  <div class="links">
    <a href="../"><b>English →</b></a>
    <a href="../../ta/">தொடர் காப்பகம்</a>
    <a href="{SITE}/series/ta/">எல்லாத் தொடர்கள்</a>
    <a href="{SITE}/daily-briefs/">தினசரி சுருக்கம்</a>
    <a href="https://x.com/UngalSoththu">@UngalSoththu ↗</a>
  </div>
</nav>

<div class="stage" id="stage">
  <div class="canvas" id="poster-canvas" data-composition-id="{esc(e["series"])}-{esc(e["date_iso"])}-ta" data-width="1080" data-height="1350">
  {poster_markup(e, lang="ta", qr_src="../qrcode-ta.png", mascot_src="../mascot.png")}
  </div>
</div>
<div class="stage-note">&gt;&gt; ரசீது — எண்கள், களங்கள், மூலங்கள், இணைப்புகள்</div>

<article class="receipt">
  <div class="kicker">[{esc(e["agency"])}] · {esc(dta.get("title", e["title"]))} · {esc(dta.get("date_label", e["date_label"]))} · {esc(e["time_label"])}</div>
  <h1 class="head">{esc(ta_title_full)}</h1>
  {''.join(f'<p class="lede-fact">{esc(x)}</p>' for x in (dta.get("facts") or []))}
  <p class="lede">{esc(ta_lede)}</p>

  <h2 class="sec">ரசீது — ஒவ்வொரு எண்ணும் எங்கிருந்து வருகிறது</h2>
  <table class="fig">
    <tr><th>எண்</th><th>எதை அளக்கிறது</th><th>மூலத்தில் உள்ள களம்</th></tr>
    {''.join(rows)}
  </table>

  <h2 class="sec">இதைப் படிக்கும் வழி</h2>
  <ul class="ctx">{ctx}</ul>

  <h2 class="sec">முறை &amp; மூலம்</h2>
  <p class="method">{esc(ta_method)}</p>

  <h2 class="sec">இணைப்புகள்</h2>
  <ul class="links">{link_html}</ul>

  <h2 class="sec">காப்பகம்</h2>
  <ul class="editions">
    <li><span class="d">{esc(e["date_iso"])}</span><span class="cur">{esc(dta.get("title", e["title"]))} — இந்தப் பதிப்பு</span></li>
  </ul>
  <p class="method">பதிப்புகள் இங்கே நிரந்தரமாகக் காப்பகப்படுத்தப்படுகின்றன, புதியது முதலில்: <a href="{esc(e["series_url"])}ta/">{esc(e["series_url"].replace("https://", ""))}ta/</a>. இரு சுவரொட்டிகளும் (ஆங்கிலம் <code>poster.png</code> · தமிழ் <code>poster-ta.png</code>) ஒவ்வொரு @UngalSoththu பதிவிலும் இணைக்கப்படுகின்றன. ஆங்கிலத்தில்: <a href="../">../</a>.</p>
</article>

<footer class="site">
  <div><a href="{SITE}/">உங்கள் சொத்து</a> திட்டத்தின் ஒரு பகுதி · கண்காணிப்பு, ஆதரவல்ல. ஒவ்வொரு எண்ணும் மூலத்துடன். பயணிகளின் தனிப்பட்ட தரவு இல்லை.</div>
  <div>தரவு: <a href="{esc(e["data_url"])}">{esc(e.get("data_label", "reclaim.city"))}</a></div>
  <div class="ta-line">பொதுப் போக்குவரத்து ஒரு பொதுச் சொத்து. இது உங்கள் சொத்து.</div>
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


def render_poster(outdir: Path) -> None:
    for src, png_name in (("poster.html", "poster.png"), ("poster-ta.html", "poster-ta.png")):
        poster_html = (outdir / src).resolve()
        png = (outdir / png_name).resolve()
        url = f"file://{poster_html}?still=1"
        subprocess.run(["agent-browser", "set", "viewport", "1080", "1350"], check=False)
        subprocess.run(["agent-browser", "open", url], check=True)
        subprocess.run(["agent-browser", "wait", "700"], check=True)
        subprocess.run(["agent-browser", "screenshot", "#poster-canvas", str(png)], check=True)
        print(f"poster: {png}")


# ---------------------------------------------------------------------- indexes

SERIES_META = {
    "fleet-card": dict(agency="MTC", title="FLEET CARD", cadence="08:15 DAILY",
                       blurb="Buses on the road vs buses claimed — GPS-measured every morning.",
                       ta_title="பேருந்து கணக்குச் சீட்டு",
                       ta_blurb="சாலையில் ஓடும் பேருந்துகள் vs கூறப்படும் பேருந்துகள் — தினமும் காலை GPS அளவீடு."),
    "route-watch": dict(agency="MTC", title="ROUTE WATCH", cadence="19:00 DAILY",
                        blurb="Route changes MTC didn't announce, caught from GPS.",
                        ta_title="வழித்தடக் கண்காணிப்பு",
                        ta_blurb="MTC அறிவிக்காத வழித்தட மாற்றங்கள் — GPS-இல் பிடிபட்டவை."),
    "slowest-corridor": dict(agency="MTC", title="SLOWEST CORRIDOR", cadence="MON 09:45",
                             blurb="Worst stretch and bunching of the week.",
                             ta_title="மிக மெதுவான பாதை",
                             ta_blurb="இந்த வாரத்தின் மோசமான பிரிவும், பேருந்துகள் ஒன்றுசேரும் நிலையும்."),
    "ac-promise": dict(agency="MTC", title="AC PROMISE vs DELIVERY", cadence="FRI 18:30",
                       blurb="Scheduled AC departures vs buses that showed.",
                       ta_title="AC உறுதி vs நிறைவேற்றம்",
                       ta_blurb="அட்டவணையில் இருந்த AC பேருந்துகள் vs உண்மையில் வந்தவை."),
    "ghost-fleet": dict(agency="MTC", title="GHOST FLEET", cadence="20:30 DAILY",
                        blurb="Idle buses at termini — posts when they spike.",
                        ta_title="ஆவி கூட்டம்",
                        ta_blurb="முனையங்களில் ஓய்வாக நிற்கும் பேருந்துகள் — அதிகரிக்கும்போது மட்டும் பதிவு."),
    "diversions": dict(agency="MTC", title="DIVERSIONS", cadence="AS IT HAPPENS",
                       blurb="Police route changes and their MTC service impact.",
                       ta_title="திருப்புதல்கள்",
                       ta_blurb="காவல்துறை வழி மாற்றங்களும், அதன் MTC சேவைத் தாக்கமும்."),
    "since-1972": dict(agency="MTC", title="SINCE 1972", cadence="1st, MONTHLY",
                       blurb="One number from MTC's own 54-year record.",
                       ta_title="1972 முதல்",
                       ta_blurb="MTC-யின் சொந்த 54 ஆண்டு பதிவேட்டிலிருந்து ஒரு எண்."),
    "rail-reach": dict(agency="CMRL · SR", title="RAIL REACH", cadence="WED 08:30",
                       blurb="How much of Chennai reaches a metro / MRTS / suburban departure in 15 min.",
                       ta_title="ரயில் எட்டம்",
                       ta_blurb="15 நிமிடத்தில் மெட்ரோ / MRTS / புறநகர் ரயில் எவ்வளவு சென்னையை எட்டுகிறது."),
    "tender-watch": dict(agency="CUMTA · MTC · CMRL · CMDA", title="TENDER WATCH", cadence="18:45 DAILY",
                         blurb="New tenders from the four Chennai transport agencies.",
                         ta_title="ஒப்பந்தக் கண்காணிப்பு",
                         ta_blurb="சென்னையின் நான்கு போக்குவரத்து நிறுவனங்களின் புதிய ஒப்பந்தங்கள்."),
    "service-changes": dict(agency="MTC", title="SERVICE CHANGES", cadence="13:00 DAILY",
                            blurb="MTC's service-change board: new routes, stop changes, depot swaps, routes gone dark.",
                            ta_title="சேவை மாற்றங்கள்",
                            ta_blurb="புதிய வழித்தடங்கள், நிறுத்த மாற்றங்கள், கேஜ் மாற்றங்கள் — MTC-யின் தினசரி சேவை மாற்றப் பலகை."),
    "route-roll-call": dict(agency="MTC", title="ROUTE ROLL CALL", cadence="09:15 DAILY",
                            blurb="One MTC route a day — span, frequency, measured reliability.",
                            ta_title="இன்றைய வழித்தடம்",
                            ta_blurb="தினமும் ஒரு MTC வழித்தடம் — நேரம், இடைவெளி, அளந்த நம்பகத்தன்மை."),
    "depot-ledger": dict(agency="MTC", title="DEPOT LEDGER", cadence="12:45 DAILY",
                         blurb="One MTC depot a day, from MTC's own fleet register.",
                         ta_title="பணிமனைக் கணக்கு",
                         ta_blurb="தினமும் ஒரு MTC பணிமனை — MTC-யின் சொந்த பேருந்து பதிவேட்டிலிருந்து."),
    "timetable-truth": dict(agency="MTC", title="TIMETABLE TRUTH", cadence="MON 20:00",
                            blurb="How many MTC buses actually ran on time — GPS vs the timetable.",
                            ta_title="அட்டவணை உண்மை",
                            ta_blurb="எத்தனை MTC பேருந்துகள் சரியான நேரத்தில் ஓடின — GPS vs அட்டவணை."),
    "one-way-street": dict(agency="MTC", title="ONE-WAY STREET", cadence="SUN 19:30",
                           blurb="The week's lopsided route — buses one way while the timetable promised both.",
                           ta_title="ஒருவழிப் பாதை",
                           ta_blurb="வாரத்தின் ஒருதிசை வழித்தடம் — அட்டவணை இருபுறமும் கூறியும் பேருந்துகள் ஒரே பக்கம்."),
    "bunching-capital": dict(agency="MTC", title="BUNCHING CAPITAL", cadence="WED 20:00",
                             blurb="Where MTC buses catch each other — bunched pairs by stop.",
                             ta_title="குவியும் பேருந்துகள்",
                             ta_blurb="MTC பேருந்துகள் ஒன்றை ஒன்று முந்தும் இடங்கள் — நிறுத்தங்கள் வாரியாக ஜோடிக் குவியல்."),
    "mtc-register": dict(agency="MTC", title="MTC REGISTER", cadence="THU 13:15",
                         blurb="One number from MTC's own service register.",
                         ta_title="MTC பதிவேடு",
                         ta_blurb="MTC-யின் சொந்த சேவைப் பதிவேட்டிலிருந்து ஒரு எண்."),
    "depot-league": dict(agency="MTC", title="DEPOT LEAGUE", cadence="1st, MONTHLY 13:30",
                         blurb="All 35 depots ranked: scheduled buses vs fleet held.",
                         ta_title="பணிமனைத் தரவரிசை",
                         ta_blurb="35 பணிமனைகளின் தரவரிசை: பேருந்து இருப்பு vs அட்டவணையில் ஓடுவது."),
    "daily-brief": dict(agency="CHENNAI TRANSIT", title="DAILY TRANSIT BRIEF", cadence="09:00 DAILY",
                        blurb="The last 24 hours of Chennai / Tamil Nadu transit news — one sourced round-up, summarised on a poster.",
                        ta_title="தினசரி போக்குவரத்துச் சுருக்கம்",
                        ta_blurb="சென்னை / தமிழ்நாடு போக்குவரத்துச் செய்திகள் — கடந்த 24 மணி நேரத்தின் மூல-இணைப்புச் சுருக்கம், ஒரு சுவரொட்டியில்.",
                        credit="Every item sourced: publication + date + link.",
                        ta_credit="ஒவ்வொரு செய்தியும் மூலத்துடன்: பத்திரிகை + தேதி + இணைப்பு.",
                        tag_en='DATA: <b>SOURCED NEWS, NOT CLAIMS</b> — SOURCE + DATE + LINK PER ITEM',
                        tag_ta='தரவு: <b>மூலச் செய்தி, கூற்றுகளல்ல</b> — ஒவ்வொன்றும்: மூலம் + தேதி + இணைப்பு'),
}


def _hub_template(title: str, body: str, desc: str, lang: str = "en", pfx: str = "") -> str:
    alt = (f'<a href="{pfx}ta/"><b>தமிழ் →</b></a>' if lang == "en"
           else '<a href="../"><b>English →</b></a>')
    if lang == "ta":
        extra_css = TA_PAGE_CSS
        links = (f'<a href="{SITE}/series/ta/">எல்லாத் தொடர்கள்</a>'
                 f'<a href="{SITE}/daily-briefs/">தினசரி சுருக்கம்</a>')
        foot = (f'<div>Part of the <a href="{SITE}/">UngalSoththu desk</a> (உங்கள் சொத்து) · கண்காணிப்பு, '
                'ஆதரவல்ல. ஒவ்வொரு எண்ணும் மூலத்துடன். பயணிகளின் தனிப்பட்ட தரவு இல்லை.</div>'
                '<div class="ta-line">பொதுப் போக்குவரத்து ஒரு பொதுச் சொத்து. இது உங்கள் சொத்து.</div>')
    else:
        extra_css = ""
        links = (f'<a href="{SITE}/series/">All series</a>'
                 f'<a href="{SITE}/daily-briefs/">Daily briefs</a>')
        foot = (f'<div>Part of the <a href="{SITE}/">UngalSoththu desk</a> · Monitoring, not endorsement. '
                'Every number sourced. No rider personal data.</div>'
                '<div class="ta-line">Public transit is a public asset. இது உங்கள் சொத்து.</div>')
    hub_ld = json.dumps({
        "@context": "https://schema.org", "@type": "CollectionPage",
        "name": title, "description": desc, "inLanguage": lang,
        "isPartOf": {"@type": "WebSite", "name": "UngalSoththu", "url": SITE},
        "publisher": {"@type": "Organization", "name": "UngalSoththu", "url": SITE,
                      "logo": {"@type": "ImageObject", "url": f"{SITE}/mascot.png"}},
    }, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · UngalSoththu — உங்கள் சொத்து</title>
<meta name="description" content="{esc(desc)}">
<link rel="alternate" type="text/markdown" href="{SITE}/llms.txt" title="llms.txt">
<script type="application/ld+json">{hub_ld}</script>
{FONT_LINK}
<style>{POSTER_CSS}</style>
<style>{PAGE_CSS}</style>
<style>{extra_css}</style>
</head><body><div class="wrap">
<nav class="top">
  <a class="brand" href="/"><img src="{pfx}mascot.png" alt="UngalSoththu mascot">UNGAL<b>·</b>SOTHTHU <b>·</b> உங்கள் சொத்து</a>
  <div class="links">{alt}{links}
  <a href="https://x.com/UngalSoththu">@UngalSoththu ↗</a></div>
</nav>
{body}
<footer class="site">
  {foot}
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

    cards, ta_cards = [], []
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
        ta_cards.append(f"""<a class="hub-card" href="{esc(latest['series_url'])}ta/">
  <span class="tag">[{esc(latest['agency'])}] · {esc(meta.get('cadence', ''))}</span>
  <h3>{esc(meta.get('ta_title', latest['title']))}</h3>
  <p>{esc(meta.get('ta_blurb', ''))}</p>
  <div class="meta">சமீபத்தியது {esc(latest['date_iso'])} · {len(items)} பதிப்புகள்</div>
</a>""")
    body = f"""<div class="kicker" style="margin-top:26px">UNGALSOTHTHU · RECLAIM CITY SERIES</div>
<h1 class="head">Chennai transit, measured — the series</h1>
<div class="hub-mascot"><img src="mascot.png" alt="UngalSoththu bus mascot"></div>
<p class="lede">Bus and rail series are measured on Reclaim City's open GPS data (reclaim.city, CC BY 4.0); the Daily Transit Brief is the day's sourced news round-up. Each edition is a poster, a page, and a receipt with the source behind every number.</p>
<div class="hub-list">{''.join(cards)}</div>"""
    (series_root / "index.html").write_text(
        _hub_template("Reclaim City series — archive", body,
                      "UngalSoththu series archive — GPS-measured Chennai bus and rail data, one page per edition."),
        encoding="utf-8")

    ta_body = f"""<div class="kicker" style="margin-top:26px">உங்கள் சொத்து · RECLAIM CITY தொடர்கள்</div>
<h1 class="head">சென்னை போக்குவரத்து, அளந்து காட்டப்பட்டது — தொடர்கள்</h1>
<div class="hub-mascot"><img src="../mascot.png" alt="UngalSoththu bus mascot"></div>
<p class="lede">பேருந்து, ரயில் தொடர்கள் Reclaim City-யின் திறந்த GPS தரவில் அளக்கப்படுகின்றன (reclaim.city, CC BY 4.0); தினசரி போக்குவரத்துச் சுருக்கம் அன்றைய மூல-இணைப்புச் செய்திச் சுருக்கம். ஒவ்வொரு பதிப்பும் ஒரு சுவரொட்டி, ஒரு பக்கம், ஒவ்வொரு எண்ணுக்கும் மூலத்துடன் ஒரு ரசீது.</p>
<div class="hub-list">{''.join(ta_cards)}</div>"""
    ta_root = series_root / "ta"
    ta_root.mkdir(parents=True, exist_ok=True)
    (ta_root / "index.html").write_text(
        _hub_template("சென்னை போக்குவரத்து தொடர்கள் — காப்பகம்", ta_body,
                      "UngalSoththu தொடர் காப்பகம் — GPS-அளந்த சென்னை பேருந்து, ரயில் தரவு, ஒரு பதிப்புக்கு ஒரு பக்கம்.",
                      lang="ta", pfx="../"),
        encoding="utf-8")

    for slug, items in eds.items():
        items.sort(key=lambda x: x["date_iso"], reverse=True)
        rows, ta_rows = [], []
        for it in items:
            ita = localized(it, "ta")
            rows.append(
                f'<li><span class="d">{esc(it["date_iso"])} · {esc(it["time_label"])}</span>'
                f'<a href="{esc(it["edition_url"])}">{esc(it["title"])} — {esc(it["hero"]["value"])} {esc(it["hero"]["label"])}</a></li>'
            )
            ta_rows.append(
                f'<li><span class="d">{esc(it["date_iso"])} · {esc(it["time_label"])}</span>'
                f'<a href="{esc(it["edition_url"])}ta/">{esc(ita.get("title", it["title"]))} — {esc(it["hero"]["value"])} {esc(ita["hero"].get("label", it["hero"]["label"]))}</a></li>'
            )
        latest = items[0]
        meta = SERIES_META.get(slug, {})
        b = f"""<div class="kicker" style="margin-top:26px">[{esc(latest["agency"])}] · {esc(latest.get("cadence", ""))}</div>
<h1 class="head">{esc(latest["title"])}</h1>
<p class="lede">{esc(meta.get("blurb", ""))}</p>
<h2 class="sec">Editions — newest first</h2>
<ul class="editions">{''.join(rows)}</ul>
<p class="method">Every edition is built from <a href="{esc(latest["data_url"])}">{esc(latest.get("data_label", "reclaim.city"))}</a>. {esc(meta.get("credit", "Credit: reclaim.city (CC BY 4.0)."))}</p>"""
        d = series_root / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(
            _hub_template(f"{latest['title']} — series archive", b,
                          f"Archive of the {latest['title']} series — UngalSoththu."),
            encoding="utf-8")
        ta_b = f"""<div class="kicker" style="margin-top:26px">[{esc(latest["agency"])}] · {esc(latest.get("cadence", ""))}</div>
<h1 class="head">{esc(meta.get("ta_title", latest["title"]))}</h1>
<p class="lede">{esc(meta.get("ta_blurb", ""))}</p>
<h2 class="sec">பதிப்புகள் — புதியது முதலில்</h2>
<ul class="editions">{''.join(ta_rows)}</ul>
<p class="method">ஒவ்வொரு பதிப்பும் <a href="{esc(latest["data_url"])}">{esc(latest.get("data_label", "reclaim.city"))}</a> தரவிலிருந்து உருவாக்கப்படுகிறது. {esc(meta.get("ta_credit", "மூலம்: reclaim.city (CC BY 4.0)."))}</p>"""
        ta_d = d / "ta"
        ta_d.mkdir(parents=True, exist_ok=True)
        (ta_d / "index.html").write_text(
            _hub_template(f"{meta.get('ta_title', latest['title'])} — தொடர் காப்பகம்", ta_b,
                          f"{meta.get('ta_title', latest['title'])} தொடரின் காப்பகம் — உங்கள் சொத்து.",
                          lang="ta", pfx="../../"),
            encoding="utf-8")
    print(f"indexes: {len(eds)} series (en+ta) -> {series_root}")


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
