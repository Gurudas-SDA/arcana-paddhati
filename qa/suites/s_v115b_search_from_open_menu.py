"""A326 (Satkirti msg 13068, 01.01.2027: «эту панель убрать совсем»): the bottom bar «Вернуться» / «Вперёд» is REMOVED; B1 / B2 were about its buttons, so the suite keeps the
search from the open contents (B0) and checks that the bar is gone (B1). The V115b text below is the history.
V115b — Vraja Lila 03.12 msg 3420 «да» uz jautājumu «Исправить и выпустить так же, как V115 (вариант А)?»
Criteria (scenario B of the V115b analysis): cover -> «I. Храмовый стандарт» -> chapter 7 (contents stay open, apDepth 0) ->
  «Поиск» «абхишека» -> result in chapter 9 (maha-abhiseka):
  B1  «Вернуться» 1 = chapter 7 (not the cover with the open contents)
  B2  «Вперёд» 1 = chapter 9 (the search result place)
usage: python s_v115b_search_from_open_menu.py <base-url>   (QA_DEVICES=pixel7)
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
            b, pg = fresh(p, eng, o)
            cover = st(pg)
            pick(pg, "I.Храмовый")
            pick(pg, "7.Предложение")
            ch7 = st(pg)
            open_menu(pg)
            pg.fill("input.search-input", "абхишека")
            pg.wait_for_timeout(1500)
            pg.evaluate("()=>{const b=[...document.querySelectorAll('a[data-result]')].filter(x=>x.offsetParent&&x.getAttribute('data-result').startsWith('maha-abhiseka'));if(!b.length)throw 'no result';b[0].click()}")
            pg.wait_for_timeout(2500)
            s9 = st(pg)
            check(dev, "B0 the search result opened chapter 9", s9["path"] != ch7["path"] and "abhiseka" in s9["path"], s9)
            nbar = pg.evaluate("document.querySelectorAll('.reader-bar-bottom, [data-reader-step]').length")
            check(dev, "B1 A326: no bottom bar with «Вернуться» / «Вперёд» after the search jump", nbar == 0, nbar)
            b.close()
        except Exception as e:  # noqa: BLE001
            check(dev, "EXCEPTION", False, str(e)[:600])

print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if results and all(results) else 1)
