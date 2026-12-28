"""«Содержание» slides out and back; the top menus close as smoothly as they open (Vraja Lila, 20.10.2026).

Task (ДА msg 5520, mockup «2026.10.20_Содержание — выдвижение и задвижение, iPhone/desktop.gif»): the contents
panel slides out from the left (translateX −100 % → 0) with the dimming fading in; a chosen chapter's row lights
up (#F5E6C8, 150 ms) → the new page → the panel slides back with the dimming fading out → removed from the DOM;
the A65 order stays (the panel goes only after the new page is shown); reduced motion — no animation.
Addition msg 5521: both ways with the SAME easing and duration as the top menu (top bar: transform 220ms ease);
the top menu («Аа» panel, language list) opened smoothly but vanished at once — it now closes the same way back.
# tehniskais slieksnis Lipikāra, nav S noteikums: A250e — the slide / fade is proved by getAnimations() read by a MutationObserver the moment the
#   element appears (CSSAnimation.animationName + effect.getTiming().duration = the full 220 ms; «Аа» closing copy reader-pop 160 ms), which needs no
#   drawn frame (iPhone 14 WebKit on this server draws 2–20 frames in 700 ms, and animationstart/animationend come only with a drawn frame);
#   the animation events are supporting evidence (an animationend, if it comes, must report the full run). Times on the DOM-mutation clock relative
#   to the tap, best of 3 attempts: closed for the page ≤ 100 ms, removed from the DOM ≤ 600 ms (reduced motion ≤ 100 ms); picked-row colour
#   read within 100 ms of the tap.
usage: python s65_menu_slide.py <base-url>
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
DEVICES = qa.devices(["iphone14", "pixel7", "desktop"])
PAGE = "vigraha-tattva"
PICK = "Гуру-парампара"
results = []


def check(dev, name, ok, evidence=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {json.dumps(evidence, ensure_ascii=False)}", flush=True)


# Every animation frame for `ms`: [t, panel x / width (null = no panel), menus in DOM, open menus, ghost opacity]
REC = """(ms) => { window.__fr = []; window.__ev = []; window.__dom = []; window.__tc = null; const t0 = performance.now(); window.__t0 = t0;
  for (const k of ['__evh']) if (window[k]) for (const n of ['animationstart', 'animationend', 'animationcancel']) document.removeEventListener(n, window[k], true);
  window.__evh = e => window.__ev.push([e.type, e.animationName, +e.elapsedTime.toFixed(3), Math.round(performance.now() - t0), (e.target.className || '').toString().slice(0, 160), getComputedStyle(e.target).animationDuration]);
  for (const n of ['animationstart', 'animationend', 'animationcancel']) document.addEventListener(n, window.__evh, true);
  if (window.__mo) window.__mo.disconnect();
  const snap = () => window.__dom.push([Math.round(performance.now() - t0), document.querySelectorAll('.mobile-menu').length, document.querySelectorAll('.mobile-menu[data-open]').length,
    location.pathname.split('/').filter(Boolean).pop(), document.querySelectorAll('.reader-panel-out, .lang-card-out').length]);
  // getAnimations() forces a style calculation: it sees the animation the moment the element appears / changes state, with or without a drawn frame
  window.__an = []; const seen = new Map();
  const look = () => { for (const el of document.querySelectorAll('.mobile-menu > .sidebar-transition, .mobile-menu > .sidebar-backdrop, .reader-panel-out, .lang-card-out')) {
    if (!seen.has(el)) seen.set(el, new Set());
    for (const a of el.getAnimations()) { if (!a.animationName || seen.get(el).has(a.animationName)) continue; seen.get(el).add(a.animationName); const tm = a.effect.getTiming();
      window.__an.push(['anim', a.animationName, tm.duration, Math.round(performance.now() - t0), el.className.toString().slice(0, 160), tm.direction]); } } };
  // A250f pulse: a tick every ~10 ms; a gap > 50 ms between two ticks = the main thread was frozen (a stalled server, or the page itself blocking it)
  window.__pg = (window.__pg || 0) + 1; const gen = window.__pg; window.__stall = []; let last = performance.now();
  const tick = () => { if (window.__pg !== gen) return; const n = performance.now(); if (n - last > 50) window.__stall.push([Math.round(last - t0), Math.round(n - t0)]); last = n; setTimeout(tick, 10); };
  setTimeout(tick, 10);
  snap(); look(); window.__mo = new MutationObserver(() => { snap(); look(); }); window.__mo.observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ['data-open', 'class', 'data-closing', 'data-closing-run']});
  const f = () => {
  const a = document.querySelector('.mobile-menu > .sidebar-transition');
  const r = a && a.getBoundingClientRect();
  const g = document.querySelector('.reader-panel-out, .lang-card-out');
  window.__fr.push([Math.round(performance.now() - t0), r ? Math.round(r.left / r.width * 1000) / 1000 : null,
    document.querySelectorAll('.mobile-menu').length, document.querySelectorAll('.mobile-menu[data-open]').length,
    g ? +(+getComputedStyle(g).opacity).toFixed(3) : null, location.pathname.split('/').filter(Boolean).pop(),
    a ? a.getAnimations().filter(x => x.playState === 'running').map(x => x.animationName + ':' + x.effect.getTiming().duration + ':' + x.effect.getTiming().direction).join() : '',
    (() => { const k = document.querySelector('.mobile-menu [data-menu-picked]'); return k ? getComputedStyle(k).backgroundColor : null; })(),
    g ? g.getAnimations().filter(x => x.playState === 'running').map(x => x.animationName).join() : '']);
  if (performance.now() - t0 < ms) requestAnimationFrame(f); }; requestAnimationFrame(f); }"""
# the tap itself, stamped on the same clock as the events and DOM records (ms after REC start)
TAP = """(js) => { window.__tc = Math.round(performance.now() - window.__t0); (new Function(js))(); }"""

TIMING = """() => { const a = document.querySelector('.mobile-menu > .sidebar-transition'), d = document.querySelector('.mobile-menu > .sidebar-backdrop');
  const bar = getComputedStyle(document.querySelector('.reader-bar-top'));
  const props = bar.transitionProperty.split(',').map(s => s.trim()); const i = Math.max(0, props.indexOf('transform'));
  const pick = (v, k) => v.split(',').map(s => s.trim())[k] || v.split(',')[0].trim();
  const ca = a && getComputedStyle(a), cd = d && getComputedStyle(d);
  return {bar: [pick(bar.transitionDuration, i), pick(bar.transitionTimingFunction, i)],
          panel: ca && [ca.animationName, ca.animationDuration, ca.animationTimingFunction],
          dim: cd && [cd.animationName, cd.animationDuration, cd.animationTimingFunction]}; }"""


def stalls_in(pg, a, b):
    """Freezes (> 50 ms between two pulse ticks) of the main thread that overlap the window [a, b] (ms on the REC clock)."""
    return [x for x in pg.evaluate("window.__stall || []") if x[0] < b and x[1] > a]


def frames(pg, ms):
    pg.wait_for_timeout(ms + 150)
    return pg.evaluate("window.__fr || []")


def evs(pg):
    """[type, animationName, elapsedTime, ms after REC start, target class], DOM records [ms, menus, open menus, page, ghosts], tap time."""
    return pg.evaluate("[[...(window.__ev || []), ...(window.__an || [])], window.__dom || [], window.__tc]")


def started(ev, name, target, dur_ms, since=0):
    """The animation `name` is on `target` (read with getAnimations() when the element appears — needs no drawn frame) with the FULL duration `dur_ms`
    (CSSAnimation.animationName + effect.getTiming().duration). The animationstart / animationend events are only supporting evidence: if an animationend
    comes it must report the full run."""
    st = [e for e in ev if e[0] == "anim" and e[1] == name and e[3] >= since and target in e[4] and abs(float(e[2]) - dur_ms) < 1]
    short_end = [e for e in ev if e[0] == "animationend" and e[1] == name and e[3] >= since and target in e[4] and e[2] < dur_ms / 1000 - 0.001]
    return bool(st) and not short_end


def ran(ev, name, min_elapsed, since=0, target=""):
    """Any start / end event of `name` after `since` (reduced motion: must be none)."""
    return any(e[0] != "anim" and e[1] == name and e[3] >= since and target in e[4] for e in ev) or any(e[0] == "anim" and e[1] == name and e[3] >= since and target in e[4] for e in ev)


def removed_after_slide(ev, gone_abs, since=0):
    """The panel leaves the DOM AFTER its slide-out started (not before: it is not cut off) and within the observed window (not stuck). The app removes the
    wrapper on its own timer, so no tighter upper bound is asked of a server that may stall for seconds (tehniskais slieksnis Lipikāra, nav S noteikums)."""
    st = next((e[3] for e in ev if e[0] == "anim" and e[1] == "ap-menu-out" and e[3] >= since and "sidebar-transition" in e[4]), None)
    return st is not None and gone_abs is not None and gone_abs >= st


def between(fr):
    return [f for f in fr if f[1] is not None and -0.95 < f[1] < -0.05]


def slides(ev, direction, since=0):
    """Proved by the animation events of the slide on the panel (ap-menu-in / ap-menu-out, 220 ms), not by sampled frames.
    V43 (Vraja Lila 22.10.2026): closing is its own animation ap-menu-out played forwards with the same ease
    (before: ap-menu-in in reverse, which also reversed the ease — slow start, abrupt end)."""
    return started(ev, "ap-menu-in" if direction == "normal" else "ap-menu-out", "sidebar-transition", 220, since)


def show_bars(pg):
    for _ in range(3):
        if pg.evaluate("!!document.querySelector('.reader-chrome[data-shown]')"):
            return
        pg.mouse.click(200, 430)
        pg.wait_for_timeout(450)


def open_contents(pg):
    show_bars(pg)
    pg.evaluate(f"({REC})(700)")
    pg.evaluate(TAP, "document.querySelector('[data-reader-action=contents]').click()")
    return frames(pg, 700)


with sync_playwright() as p:
    for dev, eng, opts in DEVICES:
        b = getattr(p, eng).launch()
        for reduce in (False, True):
            tag = "reduced motion: " if reduce else ""
            c = b.new_context(service_workers="block", locale="ru-RU", reduced_motion="reduce" if reduce else "no-preference", **opts)
            c.add_init_script("localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true');")
            pg = c.new_page()
            pg.goto(f"{BASE}/ru-iast/{PAGE}/", wait_until="networkidle")
            pg.wait_for_timeout(900)

            # 1. contents slides out
            fr = open_contents(pg)
            tm = pg.evaluate(TIMING)
            if not reduce:
                ev, dom, tc = evs(pg)
                try:  # state wait with an explicit upper bound (5 s): the slide has ended and the panel stands at its place
                    pg.wait_for_function("(() => { const a = document.querySelector('.mobile-menu > .sidebar-transition'); return !!a && Math.round(a.getBoundingClientRect().left) === 0; })()", timeout=5000)
                except Exception:
                    pass
                px = pg.evaluate("(() => { const a = document.querySelector('.mobile-menu > .sidebar-transition'); const r = a && a.getBoundingClientRect(); return r ? Math.round(r.left / r.width * 1000) / 1000 : null; })()")
                check(dev, "contents opens sliding from the left (animation ap-menu-in started, 220 ms), ends in place",
                      slides(ev, "normal") and px == 0, {"events": [e for e in ev if "sidebar" in e[4]][:4], "panelX": px, "frames": len(fr)})
                bar = tm["bar"]
                check(dev, "slide-out = the top bar's easing and duration (panel and dimming)",
                      tm["panel"] and tm["panel"][1:] == bar and tm["dim"] and tm["dim"][1:] == bar and tm["panel"][0] != "none", tm)
            else:
                check(dev, f"{tag}contents opens without sliding", not between(fr) and tm["panel"] and tm["panel"][0] == "none", {"fr": fr[:3], "t": tm})

            # 2. ✕ / backdrop: slides back, then removed; closed for the page at once
            # tehniskais slieksnis Lipikāra, nav S noteikums: up to 3 measurements, each from a clean state (menu open, settled);
            # a loaded CPU can stall the page for 300+ ms between the tap and the first frame (V72e)
            # A250f (tehniskais slieksnis Lipikāra, nav S noteikums): a freeze only LENGTHENS the times, so an attempt inside the limits (≤ 100 ms, ≤ 600 ms,
            # state right) PASSES whatever the pulse says. An attempt that FAILED while the main thread froze for > 50 ms between the tap and the removal
            # (pulse, see REC) is INVALID (a stalled server, not the app) and is repeated, up to 12 attempts. The check FAILS after 3 valid failed attempts,
            # or when none of 12 attempts passed (a page that blocks the thread itself never passes). The limits stay 100 / 600 ms.
            tries = []
            valid = []
            invalid = 0
            ok_shut = ok_slide = False
            for attempt in range(12):
                if attempt:
                    pg.wait_for_timeout(800)
                    if pg.evaluate("document.querySelectorAll('.mobile-menu[data-open]').length") == 0:
                        open_contents(pg)
                pg.evaluate(f"({REC})(700)")
                pg.evaluate(TAP, "document.querySelector('.mobile-menu[data-open] > .sidebar-backdrop').click()")
                fr = frames(pg, 700)
                ev, dom, tc = evs(pg)
                # times from the DOM-mutation clock (not frame-bound), relative to the tap; best of 3 attempts as before
                # tehniskais slieksnis Lipikāra, nav S noteikums: closed for the page ≤ 100 ms after the tap; removed from the DOM ≤ 600 ms after the tap
                # (reduced motion: removed ≤ 100 ms)
                shut = next((i for i, d in enumerate(dom) if d[0] >= tc and d[2] == 0), None)
                shut_t = dom[shut][0] if shut is not None else None
                gone_t = next((d[0] for d in dom if d[0] >= tc and d[1] == 0), None)
                gone = gone_t - tc if gone_t is not None else None
                ok_shut = shut is not None and shut_t - tc <= 100 and all(d[2] == 0 for d in dom[shut:])
                ok_slide = (slides(ev, "reverse") and removed_after_slide(ev, gone_t) and gone <= 600) if not reduce else (not ran(ev, "ap-menu-out", 0.0, 0, "sidebar-transition") and gone is not None and gone <= 100)
                end_w = gone_t if gone_t is not None else tc + 700
                fz = stalls_in(pg, tc, end_w)
                passed = ok_shut and ok_slide
                tries.append({"tapToShutMs": shut_t - tc if shut_t is not None else None, "removedMsAfterTap": gone, "shutOk": ok_shut, "slideOk": ok_slide, "freezes": fz[:3], "valid": passed or not fz})
                if not passed and fz:
                    invalid += 1
                    continue
                valid.append((ok_shut, ok_slide, gone, ev))
                if passed or len(valid) >= 3:
                    break
            print(f"  [info] {dev} {tag}closing: {invalid} invalid measurement(s) (failed while the main thread froze > 50 ms between the tap and the removal), {len(valid)} valid, {len(tries)} attempts", flush=True)
            best = next((v for v in valid if v[0] and v[1]), None)
            if best is None:  # no passed attempt: FAIL (3 valid failed, or 12 attempts without a pass)
                ok_shut, ok_slide = False, False
                if valid:
                    ok_shut, ok_slide, gone, ev = valid[-1]
            else:
                ok_shut, ok_slide, gone, ev = best
            nv = {"invalid": invalid, "valid": len(valid)}
            check(dev, f"{tag}closing: no open menu within 100 ms of the tap, and it stays closed", ok_shut, {"attempts": tries, **nv})
            if not reduce:
                check(dev, "closing (backdrop): slides back (animation ap-menu-out started, 220 ms), then removed from the DOM",
                      ok_slide, {"events": [e for e in ev if "sidebar" in e[4]][:4], "attempts": tries, **nv})
            else:
                check(dev, f"{tag}closing: removed at once, no sliding", ok_slide, {"removedAt": gone, "events": ev[:3], **nv})

            # 3. a chapter picked: row lights up, page changes first, then the panel slides back
            open_contents(pg)
            row = pg.locator(".mobile-menu[data-open] aside nav a").filter(has_text=PICK).first
            pg.evaluate(f"({REC})(1800)")
            # CI runners are slow: with reduced motion the panel can be picked and removed between two animation frames,
            # so the per-frame sampling misses the lit row; a MutationObserver reads the row's colour the moment it is marked
            pg.evaluate("""() => { window.__lit = []; const rd = (k) => { if (k && k.matches && k.matches('[data-menu-picked]')) { k.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} }); window.__lit.push(getComputedStyle(k).backgroundColor); } };
              new MutationObserver(ms => { for (const m of ms) { if (m.type === 'attributes') rd(m.target); else m.addedNodes.forEach(n => { rd(n); n.querySelectorAll && n.querySelectorAll('[data-menu-picked]').forEach(rd); }); } })
                .observe(document.body, {subtree: true, attributes: true, attributeFilter: ['data-menu-picked'], childList: true}); }""")
            pg.evaluate("""(t) => { window.__pick = null; const a = [...document.querySelectorAll('.mobile-menu[data-open] aside nav a')].find(x => x.textContent.includes(t));
              a.click(); setTimeout(() => { window.__pick = getComputedStyle(a).backgroundColor; }, %d); }""" % (10 if reduce else 160), PICK)
            # state wait with an explicit upper bound (10 s): the new page is shown and the menu has left the DOM (a slow server may take seconds)
            # tehniskais slieksnis Lipikāra, nav S noteikums: 10 s
            try:
                pg.wait_for_function("(p) => location.pathname.split('/').filter(Boolean).pop() !== p && !document.querySelector('.mobile-menu')", arg=PAGE, timeout=10000)
            except Exception:
                pass
            pg.wait_for_timeout(300)
            fr = pg.evaluate("window.__fr || []")
            ev, dom, tc = evs(pg)
            lit = sorted({f[7] for f in fr if f[7]} | set(pg.evaluate("window.__lit || []")))
            check(dev, f"{tag}picked row lit #F5E6C8", "rgb(245, 230, 200)" in lit, lit)
            first_new = next((d[0] for d in dom if d[3] != PAGE), None)  # DOM-record clock: the moment the new page's path appears
            out_start = next((e[3] for e in ev if e[0] == "anim" and e[1] == "ap-menu-out" and "sidebar-transition" in e[4]), None)
            moved_before = [f for f in fr if f[5] == PAGE and f[1] is not None and f[1] < -0.01]
            check(dev, f"{tag}A65: the panel stays in place until the new page is shown", first_new is not None and not moved_before and (out_start is None or out_start >= first_new),
                  {"first_new": first_new, "slideOutStart": out_start, "moved_before": moved_before[:2]})
            gone = next((d[0] for d in dom if first_new is not None and d[0] >= first_new and d[1] == 0), None)
            if not reduce:
                check(dev, "after the new page: slides back (animation ap-menu-out started, 220 ms), then removed",
                      first_new is not None and slides(ev, "reverse", first_new) and gone is not None and removed_after_slide(ev, gone, first_new),
                      {"anims": [e for e in ev if e[0] == "anim"], "newPageAt": first_new, "removedAt": gone, "dom": dom[:14]})
            else:
                check(dev, f"{tag}after the new page: removed without sliding", not ran(ev, "ap-menu-out", 0.0, 0, "sidebar-transition") and gone is not None, {"removedAt": gone})

            # 4. «Аа» panel closes the same way back (fade + lift, like it opened)
            if not reduce:
                # the fade is proved by the browser's animation event on the closing copy (.reader-panel-out): reader-pop STARTED with a duration of
                # ≥ 0.13 s (its 160 ms; tehniskais slieksnis Lipikāra, nav S noteikums); the copy removes itself on a timer when no frame is drawn, so
                # an end event is not required; the copy must be gone within 650 ms; up to 3 measurements as before
                for attempt in range(3):
                    show_bars(pg)
                    pg.evaluate("document.querySelector('[data-reader-action=aa]').click()")
                    pg.wait_for_timeout(450)
                    pg.evaluate(f"({REC})(500)")
                    pg.evaluate(TAP, "document.querySelector('.reader-panel-close').click()")
                    pg.wait_for_timeout(650)
                    ev, dom, tc = evs(pg)
                    closed = pg.evaluate("document.querySelectorAll('.reader-panel').length")
                    ghosts = pg.evaluate("document.querySelectorAll('.reader-panel-out, .lang-card-out').length")
                    ok = started(ev, "reader-pop", "reader-panel-out", 160) and closed == 0 and ghosts == 0
                    if ok:
                        break
                    pg.wait_for_timeout(500)
                check(dev, "«Аа» panel: closes smoothly (reader-pop fade started on the closing copy), closed for the page at once", ok,
                      {"events": [e for e in ev if "panel" in e[4]][:4], "panels": closed, "ghostsLeft": ghosts, "attempt": attempt + 1})
            c.close()
        b.close()

print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if all(results) else 1)
