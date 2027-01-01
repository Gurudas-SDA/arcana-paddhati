"""A326 (Satkirti msg 13068, 01.01.2027: «эту панель убрать совсем»): the bottom bar «Вернуться» / «Вперёд» is REMOVED. Parts 1A (the bar's steps bring the
highlight into view) and 4C (the bar's buttons stay coloured, the indicator) were about the removed buttons — they are replaced by one check that the bar is
gone; 2B keeps the path recording of the arrow's choice (pathSteps still notes the places) without the buttons; 3A and 5B are unchanged.
V89 — Vraja Lila's choices from V85b (msg 7859, 08.11.2026, verbatim):
 «1 A» — when «Вернуться»/«Вперёд» slide the menu out, the list scrolls so that the highlighted chapter (and subsection) is in the visible part;
 «2 B» — choosing a chapter with the arrow (a chapter with subsections): the menu stays open, BUT the choice is written into the path (pathSteps),
         so «Вернуться»/«Вперёд» go along it;
 «3 A» — expanding / collapsing a section in the contents does NOT write an entry into the browser history;
 «4 C» — after «Вернуться»/«Вперёд» the buttons do not turn grey during the transition; instead a short, unobtrusive transition indicator
         (attribute data-stepping on the bar + a small dot under the button);
 «5 B» — reading by scrolling: the menu scrolls automatically so that both the chapter's row and the highlighted subsection are visible.
Every step is a REAL tap on the button / row itself (touchscreen tap on phones and iPad, mouse click on desktop, at the element's centre) —
never a tap in the middle of the page while the contents are open. Waits for the STATE (page / menu), not for a fixed time.
# tehniskais slieksnis Lipikāra, nav S noteikums: waits up to 8000 ms for a settled state; 40 ms sampling of the buttons for 1.8 s.
usage: python s160_menu_path_v89.py <base-url>
"""
import json
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
LANG = "ru-iast"
A, B, C, D = "vigraha-tattva", "daily-duties-brahma-muhurta", "maha-abhiseka", "daily-deity-schedule"
results = []

STATE = """() => { const b = (s) => document.querySelector('[data-reader-step=' + s + ']'); let ps = null;
  try { ps = JSON.parse(sessionStorage.getItem('ap.pathSteps') || 'null'); } catch (e) {}
  return {page: location.pathname.replace(/\\/$/, '').split('/').pop(), hash: location.hash, menu: !!document.querySelector('.mobile-menu[data-open]'),
          back: null, fwd: null, stepping: false, bar: document.querySelectorAll('.reader-bar-bottom, [data-reader-step]').length,
          at: ps ? ps.at : null, n: ps && ps.ids ? ps.ids.length : null, pushes: window.__pushes || 0}; }"""
# the contents list: rows in/out of its visible part; `lit` = rows with aria-current
ROWS = """() => { const m = document.querySelector('.mobile-menu[data-open]'); if (!m) return null;
  const sc = m.querySelector('.toc-scroll'); const sr = sc.getBoundingClientRect();
  const inv = (e) => { const b = e.getBoundingClientRect(); return b.top >= sr.top - 2 && b.bottom <= sr.bottom + 2; };
  const lit = [...m.querySelectorAll('[data-toc-row][aria-current]')].map((e) => {
    const sub = e.dataset.tocRow.startsWith('sub:'); const li = sub && e.closest('ul') ? e.closest('ul').closest('li') : null; const ch = li ? li.querySelector('[data-toc-chapter]') : null;
    return {id: e.dataset.tocRow, vis: inv(e), chapter: ch ? ch.dataset.tocRow : null, chapterVis: ch ? inv(ch) : null}; });
  return {st: Math.round(sc.scrollTop), sh: Math.round(sr.height), lit}; }"""
INIT = """try { localStorage.setItem('ap.readerHintSeen','1'); localStorage.setItem('installDismissed','true'); localStorage.setItem('ap.readerLayout','page'); } catch (e) {}
(() => { try { window.__pushes = 0; const o = history.pushState; history.pushState = function () { window.__pushes++; return o.apply(this, arguments); }; } catch (e) {} })();"""


def check(dev, name, ok, evidence=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {json.dumps(evidence, ensure_ascii=False)[:1100]}", flush=True)


def state(pg):
    for _ in range(4):
        try:
            return pg.evaluate(STATE)
        except Exception:
            pg.wait_for_timeout(300)
    return {"page": "?", "menu": False, "back": None, "fwd": None, "stepping": False, "at": None, "n": None, "pushes": 0}


def wait_state(pg, cond, timeout=8000):
    try:
        pg.wait_for_function("(() => { const s = (" + STATE + ")(); return " + cond + "; })()", timeout=timeout)
    except Exception:
        pass
    return state(pg)


def real_tap(pg, touch, sel, scroll=False):
    """The tap of a reader, at the element's centre, once it is the topmost element there (up to 2 s)."""
    r = None
    for _ in range(20):
        r = pg.evaluate("""([s, sc]) => { const e = document.querySelector(s); if (!e) return null; if (sc) e.scrollIntoView({block: 'center'});
          const b = e.getBoundingClientRect(); const x = b.left + b.width / 2, y = b.top + b.height / 2; const t = document.elementFromPoint(x, y);
          return {x, y, top: !!t && (t === e || e.contains(t))}; }""", [sel, scroll])
        if r and r["top"]:
            break
        pg.wait_for_timeout(100)
    if not r or not r["top"]:
        return False
    (pg.touchscreen.tap if touch else pg.mouse.click)(r["x"], r["y"])
    return True


def go(pg, page):
    pg.goto(f"{BASE}/{LANG}/{page + '/' if page else ''}", wait_until="networkidle")
    pg.wait_for_function("!!document.querySelector('[data-reader-action=contents]')", timeout=20000)
    pg.wait_for_timeout(900)


def bars(pg, touch):
    for _ in range(4):
        if pg.evaluate("!!document.querySelector('.reader-chrome[data-shown]')") or state(pg)["menu"]:
            return
        pg.mouse.click(pg.viewport_size["width"] // 2, pg.viewport_size["height"] // 2)
        pg.wait_for_timeout(450)


def open_menu(pg, touch):
    if state(pg)["menu"]:
        return True
    bars(pg, touch)
    ok = real_tap(pg, touch, "[data-reader-action=contents]")
    try:
        pg.wait_for_selector(".mobile-menu[data-open]", timeout=8000)
    except Exception:
        return False
    pg.wait_for_timeout(900)
    return ok


def close_menu(pg, touch):
    if not state(pg)["menu"]:
        return
    real_tap(pg, touch, ".mobile-menu[data-open] aside button[aria-label]")
    wait_state(pg, "!s.menu")


def lit_visible(pg):
    """Every highlighted row of the open menu is in the visible part, and so is the chapter row of a highlighted subsection."""
    r = pg.evaluate(ROWS)
    if not r or not r["lit"]:
        return False, r
    ok = all(x["vis"] and (x["chapterVis"] is not False) for x in r["lit"])
    return ok, r


def run(browser, dev, opts):
    touch = bool(opts.get("has_touch"))
    tag = f"{dev}/{LANG}"

    def fresh(pages):
        c = browser.new_context(service_workers="block", locale="ru-RU", **opts)
        c.add_init_script(INIT)
        pg = c.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        for p in pages:
            go(pg, p)
        return c, pg, errors

    # ---- 1 (A326): the bottom bar is gone (was 1 A: the bar's steps bring the highlighted chapter into view) -------------------------------------
    c = None
    try:
        c, pg, errors = fresh(["", A, B])
        bars(pg, touch)
        open_menu(pg, touch)
        check(tag, "1 A326 (Satkirti msg 13068): no bottom bar, no «Вернуться» / «Вперёд», also with the contents open", state(pg)["bar"] == 0, state(pg))
        check(tag, "1 no page errors", not errors, errors[:3])
    except Exception as error:
        traceback.print_exc()
        check(tag, "1 scenario ran", False, str(error)[:300])
    finally:
        if c:
            c.close()

    # ---- 2 B: a chapter chosen with the arrow keeps the menu open, and the choice is a step of the path ------------------------------
    c = None
    try:
        c, pg, errors = fresh(["", A, B])
        n0 = state(pg)["n"]
        open_menu(pg, touch)
        target = pg.evaluate("""(cur) => { const e = [...document.querySelectorAll('.mobile-menu[data-open] [data-toc-chapter]')].find((x) => x.dataset.tocChapter !== cur
            && x.getAttribute('aria-expanded') === 'false' && x.dataset.tocChapter !== 'maha-abhiseka'); return e ? e.dataset.tocChapter : null; }""", B)
        if not target:  # every chapter with subsections shown is open: open a group first
            target = pg.evaluate("""() => { const e = document.querySelector('.mobile-menu[data-open] [data-toc-chapter]'); return e ? e.dataset.tocChapter : null; }""")
        tapped = real_tap(pg, touch, f'.mobile-menu[data-open] [data-toc-chapter="{target}"]', scroll=True)
        s1 = wait_state(pg, f"s.page === {json.dumps(target)}", 8000)
        pg.wait_for_timeout(700)
        s1 = state(pg)
        check(tag, "2B choosing a chapter with the arrow: the page opens and the menu stays open", tapped and s1["page"] == target and s1["menu"], {"target": target, "state": s1})
        check(tag, "2B the choice is written into the path (one step more, the place is the new chapter)", s1["n"] == (n0 or 0) + 1 and s1["at"] == (s1["n"] or 0) - 1, {"n0": n0, "state": s1})
        check(tag, "2 no page errors", not errors, errors[:3])
    except Exception as error:
        traceback.print_exc()
        check(tag, "2 scenario ran", False, str(error)[:300])
    finally:
        if c:
            c.close()

    # ---- 3 A: expanding / collapsing a section writes nothing into the browser history -------------------------------------------------
    c = None
    try:
        c, pg, errors = fresh(["", A, B])
        open_menu(pg, touch)
        p0 = state(pg)["pushes"]
        h0 = pg.evaluate("history.length")
        groups = pg.evaluate("[...document.querySelectorAll('.mobile-menu[data-open] [data-toc-group]')].map((e) => e.dataset.tocGroup)")
        done = 0
        for g in (groups[:2] * 2)[:4]:
            if real_tap(pg, touch, f'.mobile-menu[data-open] [data-toc-group="{g}"]', scroll=True):
                done += 1
            pg.wait_for_timeout(500)
        p1, h1 = state(pg)["pushes"], pg.evaluate("history.length")
        check(tag, "3A expanding / collapsing sections in the contents: no entry is written into the browser history", done >= 3 and p1 == p0 and h1 == h0,
              {"toggles": done, "pushState": p1 - p0, "history.length": [h0, h1]})
        close_menu(pg, touch)
        check(tag, "3A closing the contents after the toggles needs no extra «назад» (page still the same)", state(pg)["page"] == B and not state(pg)["menu"], state(pg))
        check(tag, "3 no page errors", not errors, errors[:3])
    except Exception as error:
        traceback.print_exc()
        check(tag, "3 scenario ran", False, str(error)[:300])
    finally:
        if c:
            c.close()

    # ---- 5 B: reading by scrolling - the menu shows both the chapter's row and the highlighted subsection ----------------------------
    c = None
    try:
        c, pg, errors = fresh(["", A, D])
        # daily-deity-schedule has 13 subsections; «raja-bhoga-offering» is the 9th: chapter row + 9 subsection rows fit in the list at once,
        # but the subsection centred alone (the old way) leaves the chapter's row above the visible part
        sub = "raja-bhoga-offering"
        pg.evaluate("(id) => { const e = document.getElementById(id); if (e) e.scrollIntoView({block: 'start'}); }", sub)
        pg.wait_for_timeout(1200)
        rows = {"sub": sub}
        open_menu(pg, touch)
        pg.wait_for_timeout(600)
        ok, r = lit_visible(pg)
        lit_sub = bool(r and any(x["id"].startswith("sub:") for x in r["lit"]))
        check(tag, "5B the lit subsection is the one being read (case occurred)", bool(sub) and lit_sub, {"plan": rows, "sub": sub, "rows": r})
        check(tag, "5B the menu shows both the chapter's row and the highlighted subsection", bool(sub) and ok, r)
        check(tag, "5 no page errors", not errors, errors[:3])
    except Exception as error:
        traceback.print_exc()
        check(tag, "5 scenario ran", False, str(error)[:300])
    finally:
        if c:
            c.close()


with sync_playwright() as p:
    for dev, eng, opts in qa.devices(["iphone14", "pixel7", "ipad-portrait", "desktop"]):
        b = getattr(p, eng).launch()
        run(b, dev, opts)
        b.close()

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
