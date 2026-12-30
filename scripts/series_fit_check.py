#!/usr/bin/env python3
"""Fit-check rendered UngalSoththu series posters (poster.html + poster-ta.html).

Usage: python3 series_fit_check.py <outdir>

Opens each poster in agent-browser at 1080x1350, lets the template's FIT_JS
auto-fit run, and reports the final `--k` scale plus any overflow. The template
shrinks the .p-board board down to k=0.68; if copy still overflows, or fits only
below k=0.70, the script exits 1 and tells you to shorten facts/labels/subs.

Exit codes: 0 = FIT OK, 1 = FIT FAIL, 2 = usage / missing files.
"""
import json
import subprocess
import sys
from pathlib import Path

JS = r"""(function(){
  var q = function(s){ return document.querySelector(s); };
  var board = q('.p-board'), foot = q('.p-foot'), stats = q('.p-stats'), hero = q('.p-hero');
  var k = parseFloat(getComputedStyle(board).getPropertyValue('--k')) || 1;
  var sr = stats ? stats.getBoundingClientRect() : null;
  var fr = foot ? foot.getBoundingClientRect() : null;
  var hr = hero ? hero.getBoundingClientRect() : null;
  var br = board.getBoundingClientRect();
  var overflow = board.scrollHeight - board.clientHeight;
  if (sr && fr && sr.bottom > fr.top + 1) overflow = Math.max(overflow, sr.bottom - fr.top);
  if (hr && hr.top < br.top - 1) overflow = Math.max(overflow, br.top - hr.top);
  return JSON.stringify({
    k: k,
    overflow: Math.round(overflow),
    boardScroll: board.scrollHeight,
    boardClient: board.clientHeight,
    block: [Math.round(br.top), Math.round(br.bottom)]
  });
})()"""


def run(cmd: list[str], timeout: int = 60) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed: {r.stderr.strip() or r.stdout.strip()}")
    return r.stdout


def eval_poster(html: Path) -> dict:
    run(["agent-browser", "set", "viewport", "1080", "1350"])
    run(["agent-browser", "open", f"file://{html.resolve()}?still=1"])
    run(["agent-browser", "wait", "700"])
    out = run(["agent-browser", "eval", JS]).strip()
    data = json.loads(out)
    while isinstance(data, str):
        data = json.loads(data)
    return data


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    outdir = Path(sys.argv[1])
    bad = False
    for name in ("poster.html", "poster-ta.html"):
        html = outdir / name
        if not html.exists():
            print(f"{name}: MISSING ({html})")
            sys.exit(2)
        try:
            res = eval_poster(html)
        except Exception as e:  # browser/CLI failure
            print(f"{name}: CHECK ERROR — {e}")
            sys.exit(2)
        k = res["k"]
        overflow = res["overflow"]
        state = "OK"
        if overflow > 1:
            state, bad = "OVERFLOW", True
        elif k < 0.70:
            state, bad = "TIGHT", True
        print(f"{name}: k={k} overflow={overflow} {state}")
    if bad:
        print("FIT FAIL — shorten facts/labels/subs (or reduce copy), re-render, re-run. Do not edit CSS.")
        sys.exit(1)
    print("FIT OK")


if __name__ == "__main__":
    main()
