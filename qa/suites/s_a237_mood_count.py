"""A237 — Satkirti msg 10874 (28.12.2026), burtiski: «7.4 „Церемония для Гурудева“. „Настроение Гурудева“ — окошко как будто пустое.
Нажимаю, а там одна цитата. В окошке не вижу, что есть одна цитата.»
Pieņemšana: VISĀS «Настроение Гурудева» pogās un logu galvās skaitlis ir arī tad, ja citāts ir viens («… · 1»);
skaitlis pogā = citātu skaits logā (numurētie citāti 1 … N). Pārbaude vienā nodaļā, kur ir bloki ar 1 un ar vairākiem citātiem
(offering-bhoga: 4, 1, 3; vigraha-tattva; major-festivals), valodās en un ru-iast.
A306 (S msg 12544/12568, 31.12.2026): «Настроение Гурудева» tagad ir TIKAI nodaļu 7 un 9 sākuma pārstāsta logs — ar skaitli un numurētiem citātiem
nav (skaitļa nav ne pogā, ne galvā; logā 0 numuru); visi citātu logi — «Цитаты Гурудева · N», tur skaitlis = citātu skaits kā līdz šim.
usage: python s_a237_mood_count.py <base-url>   (krīt pirms uz dzīvās grāmatas, iet pēc uz būves); devices: QA_DEVICES
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
PAGES = ["offering-bhoga", "vigraha-tattva", "major-festivals"]
LANGS = [l for l in ("en", "ru-iast") if l in qa.ACTIVE_LANGS] or ["en", "ru-iast"]
res = []
singles = [0, 0]   # A306: windows with one quote / with several quotes over all pages (7.4 has two now: the one-quote case lives in the other chapters)


def chk(dev, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {'' if ok else info}", flush=True)


with sync_playwright() as p:
    for dev, eng, o in qa.devices(["pixel7"]):
        b = getattr(p, eng).launch()
        c = b.new_context(locale="ru-RU", **o)
        c.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1')}catch(e){}")
        pg = c.new_page()
        for lang in LANGS:
            for sid in PAGES:
                url = f"{BASE}/{sid}/" if lang == "en" else f"{BASE}/{lang}/{sid}/"  # EN book lives at the root (no /en/)
                try:
                    pg.goto(url, wait_until="load")
                    pg.wait_for_timeout(800)
                    n = pg.locator(".mood-toggle").count()
                    chk(dev, f"{lang}/{sid}: есть кнопки «Настроение Гурудева»", n > 0, n)
                    retell_n = 0
                    for i in range(n):
                        tg = pg.locator(".mood-toggle").nth(i)
                        tg.scroll_into_view_if_needed()
                        txt = tg.inner_text()
                        m = re.search(r"·\s*(\d+)\s*$", txt.strip())
                        tg.click()
                        pg.wait_for_timeout(500)
                        # A306/A308 (S 12544/12568/12592): every chapter that has a retelling opens with the retelling window (offering-bhoga,
                        # vigraha-tattva, major-festivals, ...): no number, no numbered quotes. It is recognised by the window itself (.mood-retell),
                        # not by the chapter name; a quotes window without a number still fails below.
                        retelling = pg.locator(".mood-dialog .mood-retell").count() > 0 and m is None
                        quotes = pg.locator(".mood-dialog .mood-num").count()
                        head = pg.locator(".mood-dialog-head .mood-label").first.inner_text()
                        mh = re.search(r"·\s*(\d+)\s*$", head.strip())
                        singles[0] += quotes == 1
                        singles[1] += quotes > 1
                        if retelling:   # A306: the retelling window at the start of chapters 7 and 9 has no number and no numbered quotes
                            retell_n += 1
                            chk(dev, f"{lang}/{sid} #{i + 1}: окно пересказа — без числа на кнопке и в шапке, без нумерованных цитат", quotes == 0 and not m and not mh, [txt, head, quotes])
                        else:
                            chk(dev, f"{lang}/{sid} #{i + 1}: число на кнопке = числу цитат в окне ({quotes})", bool(m) and int(m.group(1)) == quotes, f"кнопка «{txt}»")
                            chk(dev, f"{lang}/{sid} #{i + 1}: число в шапке окна = числу цитат ({quotes})", bool(mh) and int(mh.group(1)) == quotes, f"шапка «{head}»")
                        pg.keyboard.press("Escape")
                        pg.wait_for_timeout(300)
                        if pg.locator(".mood-dialog").count():
                            pg.locator(".mood-close").first.click()
                            pg.wait_for_timeout(300)
                    if True:   # A308: all three chapters have exactly one retelling window
                        chk(dev, f"{lang}/{sid}: в главе одно окно пересказа (S 12544)", retell_n == 1, retell_n)
                except Exception as e:
                    chk(dev, f"{lang}/{sid}", False, "ERR " + str(e)[:200])
        b.close()

chk("all", "есть окна и с 1, и с несколькими цитатами (число «· 1» тоже)", singles[0] >= 1 and singles[1] >= 1, f"1: {singles[0]}, >1: {singles[1]}")
print(f"\n{sum(res)}/{len(res)} passed")
sys.exit(0 if res and all(res) else 1)
