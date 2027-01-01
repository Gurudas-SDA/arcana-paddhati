"""A326 (Satkirti msg 13068): the bottom bar is removed — the checks A (bars) cover the top bar only, and B / C assert that no bottom bar shows up in any frame. V44 text follows.
V44 — the bars' background is never see-through while they slide (Vraja Lila 22.10.2026; saskarnes autors, «Стандарты» 0а).

Vraja Lila (msg 6163–6168, screen recording on iPhone, en, «Maṅgalācaraṇa»): while the bottom bar slides out / back
its background is half transparent — the next verse shows through «‹ Back / Forward ›» and the line
«Maṅgalācaraṇa · 0 %». Asked: the panel's background opaque during the whole animation (transform only, no
opacity on the background; a fade, if any, only for the content); the same for the top bar and every such panel —
one master element in the design system.
Criteria (register V44): on iPhone, in no frame of sliding out / back does the book text show through a bar; both bars.

Before (live 68e9192): .reader-bar had `opacity: 0` hidden and `transition: transform 220ms, opacity 200ms` — every
frame of the movement had 0 < opacity < 1 (the whole bar, background included, see-through).
 # tehniskais slieksnis Lipikāra, nav S noteikums: frames read every animation frame (~16 ms) for 700 ms; «opaque» =
 #   effective opacity (the bar × its ancestors) ≥ 0.99 and background alpha = 1 in every frame in which any part of
 #   the bar is on screen.

Checks, per device:
  A  top / bottom bar showing and hiding (tap on the page): every frame with the bar on screen — opaque;
     the bar still moves (transform), so it is a slide, not a pop;
  B  «Содержание» opening and closing: the panel opaque in every frame; the bottom bar coming back after closing opaque.
     The panel = the sheet that carries the background (<aside> inside the sliding .sidebar-transition wrapper; the
     wrapper itself has no background — measuring it gave bgAlpha 0 on every build, live 68e9192 too).
  C  V44b (Vraja Lila msg 6218, frames 1792677436*.jpg: «с верхней панелью такой проблемы нет, только с нижней…
     подозреваю что от того, что там есть панель с % чтения»): the faint status line «… · N %» under the bottom bar —
     in every frame of the bar showing / hiding, the part of the status strip NOT yet covered by the bar is opaque
     (effective opacity ≥ 0.99, background alpha 1: no book text through it, no half-faded «Maṅgalācaraṇa · 0 %»
     doubling «‹ Back / Forward ›»); with the bar fully out, no part of the strip above the bar.
     Before (bd39c8a / live 68e9192): .reader-status faded opacity 1 → 0 (200 ms) while the bar slid over it.
usage: python s96_bars_opaque_while_moving_v44.py <base-url>
"""
import json
import os
import sys
import traceback

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
results = []

REC = """(ms) => { window.__f = []; const t0 = performance.now();
  // the browser's own record of the movement: CSS transitions run / ended on the bars (a loaded CPU draws too few frames)
  window.__tr = []; if (!window.__trOn) { window.__trOn = true;
    const tr = (kind) => (e) => { const b = e.target.closest && e.target.closest('.reader-bar-top,.reader-bar-bottom');
      if (b && e.target === b) window.__tr.push([kind, b.classList.contains('reader-bar-top') ? 'top' : 'bottom', e.propertyName,
        kind === 'run' ? getComputedStyle(b).transitionDuration : e.elapsedTime]); };
    document.addEventListener('transitionrun', tr('run'), true); document.addEventListener('transitionend', tr('end'), true);
    // the menu panel slides by CSS keyframes (ap-menu-in / ap-menu-out, transform only): start / end events
    const an = (kind) => (e) => { if (e.target.matches && e.target.matches('.mobile-menu > .sidebar-transition'))
      window.__tr.push([kind, 'panel', e.animationName, kind === 'astart' ? getComputedStyle(e.target).animationDuration : e.elapsedTime]); };
    document.addEventListener('animationstart', an('astart'), true); document.addEventListener('animationend', an('aend'), true); }
  const eff = (e) => { let o = 1; for (let x = e; x && x.nodeType === 1; x = x.parentElement) o *= +getComputedStyle(x).opacity; return o; };
  const alpha = (bg) => { const m = bg.match(/rgba?\\(([^)]*)\\)/); if (!m) return bg === 'transparent' ? 0 : 1;
    const p = m[1].split(/[ ,\\/]+/).filter(Boolean); return p.length > 3 ? +p[3] : 1; };
  const g = (s) => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e);
    const r = e.getBoundingClientRect(); const on = c.display !== 'none' && r.height > 0 && r.bottom > 0.5 && r.top < innerHeight - 0.5
      && r.right > 0.5 && r.left < innerWidth - 0.5;
    return [Math.round(r.top), +eff(e).toFixed(3), alpha(c.backgroundColor), on ? 1 : 0, Math.round(r.left)]; };
  const f = () => { window.__f.push([Math.round(performance.now() - t0), g('.reader-bar-top'), g('.reader-bar-bottom'),
      g('.mobile-menu > .sidebar-transition > aside'), g('.reader-status')]);
    if (performance.now() - t0 < ms) requestAnimationFrame(f); }; requestAnimationFrame(f); }"""


def check(dev, name, ok, evidence=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {json.dumps(evidence, ensure_ascii=False)[:900]}", flush=True)


def rec(pg, action, ms=700):
    pg.evaluate(f"({REC})({ms})")
    action()
    pg.wait_for_timeout(ms + 200)
    rec.tr = pg.evaluate("window.__tr")
    return pg.evaluate("window.__f")


def css_slide(tr, name):
    """tehniskais slieksnis Lipikāra, nav S noteikums: the browser's record shows the bar slid by a CSS transform
    transition (declared 100-450 ms, ran to its end) and no opacity transition ran on it (it stays opaque)."""
    runs = [t for t in tr if t[0] == "run" and t[1] == name and t[2] == "transform"]
    ends = [t for t in tr if t[0] == "end" and t[1] == name and t[2] == "transform"]
    declared = [float(d.strip().rstrip("s")) * 1000 for t in runs for d in t[3].split(",")[:1] if d.strip()]
    faded = [t for t in tr if t[1] == name and t[2] == "opacity"]
    return bool(runs) and bool(ends) and any(100 <= d <= 450 for d in declared) and not faded


def css_panel(tr, name):
    """Same for the contents panel: its keyframes (transform only, declared 100-450 ms) started and ran to the end."""
    st = [t for t in tr if t[0] == "astart" and t[2] == name]
    en = [t for t in tr if t[0] == "aend" and t[2] == name]
    declared = [float(d.strip().rstrip("s")) * 1000 for t in st for d in t[3].split(",")[:1] if d.strip()]
    return bool(st) and bool(en) and any(100 <= d <= 450 for d in declared)


def shown(pg):
    return pg.evaluate("!!document.querySelector('.reader-chrome[data-shown]')")


def tap_page(pg, touch):
    # the page's empty left margin, mid-height (as s071): (200, 430) hit a verse chip (button) on Pixel 7 — the bars never moved
    (pg.touchscreen.tap if touch else pg.mouse.click)(8, pg.viewport_size["height"] // 2)


def see_through(fr, k):
    """Frames (t, opacity, bg alpha) in which element k is on screen and not opaque."""
    return [[f[0], f[k][1], f[k][2]] for f in fr if f[k] and f[k][3] and (f[k][1] < 0.99 or f[k][2] < 1)]


def status_uncovered_see_through(fr):
    """Frames (t, statusTop, barTop, opacity, bg alpha) in which part of the status strip is on screen above the
    bottom bar's top edge (not covered by it) and the strip is not opaque."""
    out = []
    for f in fr:
        st, bar = f[4], f[2]
        if not (st and st[3]):
            continue
        bar_top = bar[0] if bar and bar[3] else 10 ** 6
        if st[0] < bar_top - 0.5 and (st[1] < 0.99 or st[2] < 1):
            out.append([f[0], st[0], bar_top if bar_top < 10 ** 6 else None, st[1], st[2]])
    return out


def bars_case(pg, dev, touch):
    if shown(pg):
        tap_page(pg, touch)
        pg.wait_for_timeout(700)
    fr_in = rec(pg, lambda: tap_page(pg, touch))
    tr_in = rec.tr
    fr_out = rec(pg, lambda: tap_page(pg, touch))
    tr_out = rec.tr
    for k, name in ((1, "top"),):  # A326 (Satkirti msg 13068): no bottom bar
        for fr, tr, way in ((fr_in, tr_in, "showing"), (fr_out, tr_out, "hiding")):
            bad = see_through(fr, k)
            ys = {f[k][0] for f in fr if f[k] and f[k][3]}
            onscreen = sum(1 for f in fr if f[k] and f[k][3])
            slides = len(ys) > 2 or css_slide(tr, name)   # few sampled frames on a loaded CPU -> the browser's transition record
            check(dev, f"A {name} bar {way}: opaque in every frame on screen (book text never shows through), and it slides",
                  not bad and slides and onscreen > 0,
                  {"seeThrough[t,opacity,bgAlpha]": bad[:8], "positions": len(ys), "framesOnScreen": onscreen, "css": tr[:4]})
    for fr, way in ((fr_in, "showing"), (fr_out, "hiding")):
        bad = status_uncovered_see_through(fr)
        seen = sum(1 for f in fr if f[4] and f[4][3])
        check(dev, f"C status line «… · N %» while the top bar is {way} (A326: no bottom bar, the strip is never covered): opaque in every frame "
                   "(no book text through it, no faded «… · %» doubling the bar)",
              not bad and seen > 0, {"seeThrough[t,statusTop,barTop,opacity,bgAlpha]": bad[:8], "framesWithStatus": seen})
    last = fr_in[-1]
    st, bar = last[4], last[2]
    peek = bool(st and st[3] and bar and bar[3] and st[0] < bar[0] - 0.5)
    check(dev, "C A326: no bottom bar, so no part of the status strip stands above one (the «… · %» line not doubled)",
          not peek, {"statusTop": st and st[0], "barTop": bar and bar[0]})


def menu_case(pg, dev, touch):
    """tehniskais slieksnis Lipikāra, nav S noteikums: up to 3 measurements (a loaded CPU draws too few frames of the
    220 ms slide); counted if one measurement passes both checks, otherwise the last one is reported."""
    for attempt in range(3):
        got = []
        menu_case_once(pg, dev, touch, lambda d, n, ok, ev="": got.append((d, n, ok, ev)))
        if all(g[2] for g in got):
            break
        pg.wait_for_timeout(800)
    for d, n, ok, ev in got:
        check(d, n, ok, ev)


def menu_case_once(pg, dev, touch, check):
    if not shown(pg):
        tap_page(pg, touch)
        pg.wait_for_timeout(600)
    fr_open = rec(pg, lambda: pg.locator("[data-reader-action=contents]").evaluate("b => b.click()"), 600)
    tr_open = rec.tr
    pg.wait_for_timeout(300)
    fr_close = rec(pg, lambda: pg.keyboard.press("Escape"), 900)
    tr_close = rec.tr
    bad_open, bad_close = see_through(fr_open, 3), see_through(fr_close, 3)
    xs = {f[3][4] for f in fr_open + fr_close if f[3] and f[3][3]}
    # few sampled frames on a loaded CPU -> the browser's own record of the keyframes (opening and closing both ran)
    slides = len(xs) > 2 or (css_panel(tr_open, "ap-menu-in") and css_panel(tr_close, "ap-menu-out"))
    check(dev, "B «Содержание» opening and closing: the panel opaque in every frame, and it slides",
          not bad_open and not bad_close and slides,
          {"open": bad_open[:6], "close": bad_close[:6], "positions": len(xs), "css": [tr_open[:3], tr_close[:3]]})
    bad_bar = see_through(fr_close, 2)
    check(dev, "B A326: no bottom bar comes back after «Содержание» closes (nothing see-through)", not bad_bar and not [f for f in fr_close if f[2]], bad_bar[:8])


def run(browser, dev, opts, lang, ch):
    touch = opts.get("has_touch", False)
    c = browser.new_context(service_workers="block", locale="ru-RU", **opts)
    c.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true')}catch(e){}")
    pg = c.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    tag = f"{dev} {lang or 'en'}"
    try:
        pg.goto(f"{BASE}/{lang + '/' if lang else ''}{ch}/", wait_until="networkidle")
        pg.wait_for_timeout(2000)
        qa.scroll_chapter(pg, 0.3)            # not the chapter's start (the bars stay there)
        pg.wait_for_timeout(1500)
        bars_case(pg, tag, touch)
        menu_case(pg, tag, touch)
        check(tag, "no page errors", not errors, errors[:3])
    except Exception as error:
        traceback.print_exc()
        check(tag, "scenario ran", False, str(error)[:300])
    finally:
        c.close()


with sync_playwright() as p:
    for dev, eng, opts in qa.devices(["iphone14", "pixel7", "desktop"]):
        b = getattr(p, eng).launch()
        run(b, dev, opts, "", "mangalacarana")   # Vraja Lila's recording: en, «Maṅgalācaraṇa»
        if dev == "iphone14":
            run(b, dev, opts, "ru-iast", "arcana-procedure")
        b.close()

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
