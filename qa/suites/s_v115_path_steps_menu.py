"""A326 (Satkirti msg 13068, 01.01.2027: «эту панель убрать совсем»): the bottom bar «Вернуться» / «Вперёд» is REMOVED; the criteria below were about what
its buttons did (jumps over the menu's entries), so the suite keeps the contents flows of both scenarios (choose, Esc, search) up to the last page and checks that
the bar is gone there. The system «back» (rule 6) is checked in s03 / s10 / s156. The V115 text below is the history.
V115 Vraja Lila msg 3399/8878 (01.12–02.12.2026), «А - выпускай с высшим приоритетом»: «Вернуться» / «Вперёд» переносят не туда.
Criteria (register V115):
  С2  cover -> «I. Храмовый стандарт» -> chapter 7 -> (contents still open) sub 7.1 -> 7.3 -> chapter 9:
      «Вернуться» x3 = the START of chapter 7 (not the cover; the entry keeps its own recorded state: chapter 7 was chosen with the contents open, so it is as it was); «Вперёд» from there = 7.1 WITHOUT the open contents
  С1  control: chapter -> contents -> chapter -> contents -> chapter (the menu is closed between choices): «Вернуться» / «Вперёд» go to the right chapters
usage: python s_v115_path_steps_menu.py <base-url>   (QA_DEVICES=pixel7)
# tehniskais slieksnis Lipikāra, nav S noteikums: settle 1600-2000 ms after a click
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
DEVICES = qa.devices(["pixel7", "desktop"])
LANG = "ru-iast"
results = []

STATE = """()=>{const m=document.querySelector('.app-main');
 const menu=!![...document.querySelectorAll('button')].find(b=>b.offsetParent&&b.textContent.trim()==='Закладки');
 return {path:location.pathname.replace(/\\/$/,''), hash:location.hash, st:Math.round(m?m.scrollTop:-1), menu,
   entryMenu:!!(history.state&&history.state.apMenu)}}"""


def check(dev, name, ok, evidence=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {json.dumps(evidence, ensure_ascii=False)}", flush=True)


def st(pg):
    return pg.evaluate(STATE)


def click(pg, sel):
    pg.evaluate("(s)=>document.querySelector(s).click()", sel)
    pg.wait_for_timeout(1600)


def open_menu(pg):
    if not st(pg)["menu"]:
        click(pg, "[data-reader-action=contents]")


def pick(pg, text, wait=2000):
    open_menu(pg)
    pg.evaluate("(t)=>{const b=[...document.querySelectorAll('button,a')].filter(x=>x.offsetParent&&x.textContent.trim().startsWith(t));if(!b.length)throw 'no '+t;b[0].click()}", text)
    pg.wait_for_timeout(wait)


def scroll(pg, y):
    pg.evaluate("(y)=>{const m=document.querySelector('.app-main');m.scrollTo({top:y})}", y)
    pg.wait_for_timeout(700)


def esc(pg):
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(1800)


def same(a, b):
    return a["path"] == b["path"] and a["hash"] == b["hash"]


def fresh(p, eng, o):
    b = getattr(p, eng).launch()
    c = b.new_context(service_workers="block", **o)
    c.add_init_script("localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true');")
    pg = c.new_page()
    pg.goto(f"{BASE}/{LANG}/", wait_until="load")
    pg.wait_for_timeout(2000)
    pg.mouse.click(200, 400)
    pg.wait_for_timeout(800)
    return b, pg


with sync_playwright() as p:
    for dev, eng, o in DEVICES:
        print(dev, flush=True)
        try:
            # ---- С2 ----
            b, pg = fresh(p, eng, o)
            cover = st(pg)
            pick(pg, "I.Храмовый")
            pick(pg, "7.Предложение")
            ch7 = st(pg)
            pick(pg, "7.1.")
            s71 = st(pg)
            esc(pg)
            scroll(pg, 2000)
            pick(pg, "7.3.")
            scroll(pg, st(pg)["st"] + 700)
            s73 = st(pg)
            esc(pg)
            scroll(pg, st(pg)["st"] + 700)
            pick(pg, "9.Маха-абхишека")
            esc(pg)
            scroll(pg, 1200)
            s9 = st(pg)
            check(dev, "С2.0 the path reached chapter 9", s9["path"] != ch7["path"] and not s9["menu"], s9)
            nbar = pg.evaluate("document.querySelectorAll('.reader-bar-bottom, [data-reader-step]').length")
            check(dev, "С2.1 A326: no bottom bar with «Вернуться» / «Вперёд» at the end of the scenario", nbar == 0, nbar)
            b.close()

            # ---- С1 (control) ----
            b, pg = fresh(p, eng, o)
            pick(pg, "I.Храмовый")
            a = st(pg)
            esc(pg)
            pick(pg, "7.Предложение")
            c7 = st(pg)
            esc(pg)
            pick(pg, "9.Маха-абхишека")
            c9 = st(pg)
            esc(pg)
            nbar = pg.evaluate("document.querySelectorAll('.reader-bar-bottom, [data-reader-step]').length")
            check(dev, "С1.1 A326: the chapters chosen in turn (contents closed between the choices) are reached, and no bottom bar", c9["path"] != a["path"] and nbar == 0, {"first": a, "c9": c9, "bars": nbar})
            b.close()
        except Exception as e:  # noqa: BLE001
            check(dev, "EXCEPTION", False, str(e)[:600])

print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if results and all(results) else 1)
