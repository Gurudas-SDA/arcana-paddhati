"""V115 Vraja Lila msg 3399/8878 (01.12–02.12.2026), «А - выпускай с высшим приоритетом»: «Вернуться» / «Вперёд» переносят не туда.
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
            pick(pg, "7.Порядок подношения")
            ch7 = st(pg)
            pick(pg, "7.1.Порядок")
            s71 = st(pg)
            esc(pg)
            scroll(pg, 2000)
            pick(pg, "7.3.Предложите")
            scroll(pg, st(pg)["st"] + 700)
            s73 = st(pg)
            esc(pg)
            scroll(pg, st(pg)["st"] + 700)
            pick(pg, "9.Маха-абхишека")
            esc(pg)
            scroll(pg, 1200)
            s9 = st(pg)
            check(dev, "С2.0 the path reached chapter 9", s9["path"] != ch7["path"] and not s9["menu"], s9)
            seq = []
            for i in (1, 2, 3):
                click(pg, "[data-reader-step=back]")
                seq.append(st(pg))
            check(dev, "С2.1 «Вернуться» 1 = 7.3", same(seq[0], s73) and not seq[0]["menu"], {"got": seq[0], "want": s73})
            check(dev, "С2.2 «Вернуться» 2 = 7.1", same(seq[1], s71) and not seq[1]["menu"], {"got": seq[1], "want": s71})
            s = seq[2]
            check(dev, "С2.3 «Вернуться» 3 = start of chapter 7, not the cover",
                  s["path"] == ch7["path"] and s["path"] != cover["path"] and s["hash"] == "" and s["st"] == 0 and s["menu"] == ch7["menu"], {"got": s, "ch7": ch7, "cover": cover})
            click(pg, "[data-reader-step=forward]")
            f1 = st(pg)
            check(dev, "С2.4 «Вперёд» 1 = 7.1 without the open contents", same(f1, s71) and not f1["menu"] and not f1["entryMenu"], {"got": f1, "want": s71})
            click(pg, "[data-reader-step=forward]")
            f2 = st(pg)
            check(dev, "С2.5 «Вперёд» 2 = 7.3", same(f2, s73) and not f2["menu"], {"got": f2, "want": s73})
            b.close()

            # ---- С1 (control) ----
            b, pg = fresh(p, eng, o)
            pick(pg, "I.Храмовый")
            a = st(pg)
            esc(pg)
            pick(pg, "7.Порядок подношения")
            c7 = st(pg)
            esc(pg)
            pick(pg, "9.Маха-абхишека")
            c9 = st(pg)
            esc(pg)
            click(pg, "[data-reader-step=back]")
            r1 = st(pg)
            click(pg, "[data-reader-step=back]")
            r2 = st(pg)
            check(dev, "С1.1 «Вернуться» 1 = chapter 7", r1["path"] == c7["path"] and not r1["menu"], {"got": r1, "want": c7})
            check(dev, "С1.2 «Вернуться» 2 = the first chapter", r2["path"] == a["path"] and not r2["menu"], {"got": r2, "want": a})
            click(pg, "[data-reader-step=forward]")
            click(pg, "[data-reader-step=forward]")
            f = st(pg)
            check(dev, "С1.3 «Вперёд» x2 = chapter 9", f["path"] == c9["path"] and not f["menu"], {"got": f, "want": c9})
            b.close()
        except Exception as e:  # noqa: BLE001
            check(dev, "EXCEPTION", False, str(e)[:600])

print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if results and all(results) else 1)
