"""A326 (Satkirti msg 13068, 01.01.2027: «эту панель убрать совсем»): the bottom bar «‹ Вернуться / Вперёд ›» is REMOVED, so this suite now checks that with
«Содержание» open there is no bar and the menu reaches the bottom of the screen (the V82 criteria 1–2 turned round), and that the system «back»
(the browser's own) still closes the open menu and steps back along the path (criteria 3–4: the bar's buttons are replaced by page.go_back()).
Criterion 5 (the bars' stay after the bar's steps) is about the removed buttons and is dropped.
Original text, V82 — the bottom bar «‹ Вернуться / Вперёд ›» stays visible and active with «Содержание» open (Vraja Lila msg 7768,
variant A, 06.11.2026; saskarnes autors, «Стандарты» 0а, S approval not needed).

Vraja msg 7768, atceļ V35 daļu («panelis izvēlnē paslēpts»). Rule text (task from Vraja's choice, verbatim): «sānu izvēlne
un aptumšojums beidzas virs apakšējā paneļa «Вернуться / Вперёд», panelis pilnā platumā, redzams un aktīvs; «Вернуться»
ar atvērtu izvēlni aizver izvēlni un dara vienu soli atpakaļ».
Criteria: 1) with the menu open the bar is on screen, full width, not dimmed, on top and tappable; 2) the last item of
the contents scrolls to the very end and is not covered by the bar; 3) «Вернуться» with the menu open closes the menu and
makes ONE step back (the page before, the menu stays closed); 4) related bug (Playwright iPhone 14): after a chapter is
chosen in the menu the menu closes, «Вернуться» is active and leads to the previous page — it does not open the menu again.
V82 papildinājums (Vraja Lila msg 7769, burtiski): «при нажатии назад или вперёд нижнее меню должно оставаться до тех пор,
пока юзер не начнёт скроллить или кликом не уберёт его» — criterion 5: after «Вернуться» / «Вперёд» the bars (top and bottom)
stay on the page that opens, 3× «Вернуться» then «Вперёд» without opening them again, also after the 4 s auto-hide time;
they go away only after the reader's own scroll or a tap; restoring the place of the entry (programmatic scroll) does not hide.
# tehniskais slieksnis Lipikāra, nav S noteikums: waits 1500-2500 ms for the settled state; 9 s = the old bug's «menu stays open».
Devices: iphone14, pixel7, ipad-portrait, ipad-landscape, desktop + phones in landscape.
usage: python s156_panel_in_menu_v82.py <base-url>
"""
import json
import os
import sys
import traceback

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
LANG = "ru-iast"
A = "vigraha-tattva"
B = "daily-duties-brahma-muhurta"
PICK = "Гуру-парампара"
PICKS = ["parampara", "mangalacarana", "upadesha-sara"]  # section ids of the rows chosen in the contents, in this order
results = []

STATE = """() => { const vh = innerHeight; const m = document.querySelector('.mobile-menu[data-open]');
  const b = document.querySelector('.reader-bar-bottom'); const cs = b && getComputedStyle(b); const r = b && b.getBoundingClientRect();
  const at = (x, y) => { const e = document.elementFromPoint(x, y); return !!(e && e.closest('.reader-bar-bottom')); };
  const btn = (s) => { const e = b && b.querySelector(s); if (!e) return null; const q = e.getBoundingClientRect();
    return {disabled: !!e.disabled, hit: !!(e.ownerDocument.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2) === e || e.contains(e.ownerDocument.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2)))}; };
  const dim = m && m.querySelector(':scope > .sidebar-backdrop');
  return {url: location.pathname, vh, vw: innerWidth, menu: !!m, hist: history.length,
    bar: b ? {opacity: +(+cs.opacity).toFixed(2), top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right),
              hit: at(r.left + r.width / 2, r.top + r.height / 2), back: btn('[data-reader-step=back]'), forward: btn('[data-reader-step=forward]'),
              dimmed: !!dim && dim.getBoundingClientRect().bottom > r.top + 1} : null}; }"""
LAST = """() => { const m = document.querySelector('.mobile-menu[data-open]'); const aside = m.querySelector('aside');
  let sc = null; for (const e of aside.querySelectorAll('*')) { const o = getComputedStyle(e).overflowY; if ((o === 'auto' || o === 'scroll') && e.scrollHeight > e.clientHeight + 2) { sc = e; break; } }
  if (!sc) sc = aside; sc.scrollTop = sc.scrollHeight;
  return new Promise((done) => setTimeout(() => { const rows = [...aside.querySelectorAll('a,button')].filter((e) => { const q = e.getBoundingClientRect(); return q.height > 0 && q.width > 0; });
    const last = rows[rows.length - 1]; const q = last.getBoundingClientRect();
    const e = document.elementFromPoint(q.left + q.width / 2, Math.min(q.top + q.height / 2, innerHeight - 1));
    done({atEnd: sc.scrollTop + sc.clientHeight >= sc.scrollHeight - 2, lastBottom: Math.round(q.bottom), lastTop: Math.round(q.top), vh: innerHeight, asideBottom: Math.round(aside.getBoundingClientRect().bottom),
          hitMenu: !!(e && e.closest('.mobile-menu aside')), text: last.textContent.trim().slice(0, 40)}); }, 300)); }"""


def check(dev, name, ok, evidence=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {json.dumps(evidence, ensure_ascii=False)[:800]}", flush=True)


def show_bars(pg):
    for _ in range(4):
        if pg.evaluate("!!document.querySelector('.reader-chrome[data-shown]')"):
            return
        pg.mouse.click(pg.viewport_size["width"] // 2, pg.viewport_size["height"] // 2)
        pg.wait_for_timeout(450)


def open_menu(pg):
    show_bars(pg)
    pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('[data-reader-action=contents]').click()")
    pg.wait_for_selector(".mobile-menu[data-open]", timeout=5000)
    pg.wait_for_timeout(700)


def path_of(s):
    return s["url"].rstrip("/").split("/")[-1]


PATH_IDS = "(() => { try { const p = JSON.parse(sessionStorage.getItem('ap.pathSteps') || 'null'); return p ? p.ids.join() + '@' + p.at + '/' + p.ids.length : ''; } catch (e) { return ''; } })()"


def go(pg, url):
    """Open a page and wait until the app has noted this page as a step of the path (lib/pathSteps.ts keeps the list in
    sessionStorage once the page is hydrated). tehniskais slieksnis Lipikāra, nav S noteikums: on a loaded CPU
    «networkidle» comes before the hydration, and the next goto then left the page out of the path - «Вернуться» had no step."""
    before = pg.evaluate(PATH_IDS) if pg.url.startswith("http") else ""
    same = pg.url == url   # the same address replaces the entry (keeps its id): the list does not change, it only has to be there
    pg.goto(url, wait_until="networkidle")
    if same:
        pg.wait_for_function(f"!!{PATH_IDS}", timeout=20000)
        return
    pg.wait_for_function(f"(() => {{ const now = {PATH_IDS}; if (!now) return false; const [a, b] = now.split('@'); const [at, n] = b.split('/'); "
                         f"return now !== {json.dumps(before)} && +at === n - 1; }})()", timeout=20000)


def visit(pg):
    """cover -> A -> B, so «Вернуться» has a step (the page A)."""
    go(pg, f"{BASE}/{LANG}/")
    go(pg, f"{BASE}/{LANG}/{A}/")
    go(pg, f"{BASE}/{LANG}/{B}/")
    pg.wait_for_timeout(900)


def run(browser, dev, opts):
    c = browser.new_context(service_workers="block", locale="ru-RU", **opts)
    c.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true');localStorage.setItem('ap.readerLayout','page')}catch(e){}")
    pg = c.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    try:
        visit(pg)
        open_menu(pg)
        s = pg.evaluate(STATE)
        check(dev, "1 A326 menu open: there is no bottom bar (Satkirti msg 13068); the menu and its dimming reach the bottom of the screen",
              s["menu"] and s["bar"] is None and pg.evaluate("document.querySelectorAll('[data-reader-step]').length") == 0
              and pg.evaluate("(() => { const m = document.querySelector('.mobile-menu[data-open]'); const d = m.querySelector(':scope > .sidebar-backdrop'); return Math.abs(m.querySelector('aside').getBoundingClientRect().bottom - innerHeight) <= 2 && (!d || Math.abs(d.getBoundingClientRect().bottom - innerHeight) <= 2); })()"), s)
        last = pg.evaluate(LAST)
        check(dev, "2 menu open: the last item of the contents scrolls to the end, inside the screen and not covered (nothing below it)",
              last["atEnd"] and last["lastBottom"] <= last["vh"] + 1 and last["lastTop"] >= 0 and last["hitMenu"], last)
        pg.evaluate("document.querySelector('.mobile-menu[data-open] aside').scrollTop = 0")
        # 3 the system «back» with the menu open: closes it (the menu's own history entry), the reader stays on the page
        before = pg.evaluate(STATE)
        pg.go_back()
        pg.wait_for_timeout(2200)
        after = pg.evaluate(STATE)
        check(dev, "3 system «back» with the menu open closes the menu; the page stays",
              not after["menu"] and path_of(after) == B and path_of(before) == B, {"before": before["url"], "after": after["url"], "menu": after["menu"]})
        # 4 a chapter chosen in the menu -> the menu closes; the system «back» goes back (as before A326: to the place under the menu's entries)
        go(pg, f"{BASE}/{LANG}/{B}/")
        pg.wait_for_timeout(900)
        open_menu(pg)
        pg.evaluate("""(t) => { const a = [...document.querySelectorAll('.mobile-menu[data-open] aside nav a')].find(x => x.textContent.includes(t)); a.click(); }""", PICK)
        pg.wait_for_timeout(2500)
        s = pg.evaluate(STATE)
        picked_url = s["url"]
        check(dev, "4a after a chapter is chosen in the menu: the menu is closed, no bottom bar", not s["menu"] and s["bar"] is None, {"url": s["url"], "menu": s["menu"]})
        pg.go_back()
        pg.wait_for_timeout(2500)
        s2 = pg.evaluate(STATE)
        check(dev, "4b system «back» after the choice leaves the chosen chapter (the menu's entry under it: rule 6, the menu is open over the previous page)",
              s2["url"] != picked_url and path_of(s2) == B, {"picked": picked_url, "now": s2["url"], "menu": s2["menu"]})
        check(dev, "no page errors", not errors, errors[:3])
    except Exception as error:
        traceback.print_exc()
        check(dev, "scenario ran", False, str(error)[:300])
    finally:
        c.close()


def landscape(opts):
    o = dict(opts)
    v = o["viewport"]
    o["viewport"] = {"width": v["height"], "height": v["width"]}
    return o


with sync_playwright() as p:
    for dev, eng, opts in qa.devices(["iphone14", "pixel7", "ipad-portrait", "ipad-landscape", "desktop"]):
        b = getattr(p, eng).launch()
        run(b, dev, opts)
        if dev in ("iphone14", "pixel7"):
            run(b, dev + "-landscape", landscape(opts))
        b.close()

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
