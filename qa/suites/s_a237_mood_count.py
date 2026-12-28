"""A237 — Satkirti msg 10874 (28.12.2026), burtiski: «7.4 „Церемония для Гурудева“. „Настроение Гурудева“ — окошко как будто пустое.
Нажимаю, а там одна цитата. В окошке не вижу, что есть одна цитата.»
Pieņemšana: VISĀS «Настроение Гурудева» pogās un logu galvās skaitlis ir arī tad, ja citāts ir viens («… · 1»);
skaitlis pogā = citātu skaits logā (numurētie citāti 1 … N). Pārbaude vienā nodaļā, kur ir bloki ar 1 un ar vairākiem citātiem
(offering-bhoga: 4, 1, 3; vigraha-tattva; major-festivals), valodās en un ru-iast.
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
                url = f"{BASE}/{lang}/{sid}/"
                try:
                    pg.goto(url, wait_until="load")
                    pg.wait_for_timeout(800)
                    n = pg.locator(".mood-toggle").count()
                    if lang == "en" and n == 0:
                        continue  # EN book: «Gurudeva's mood» windows only where the English book has them
                    chk(dev, f"{lang}/{sid}: есть кнопки «Настроение Гурудева»", n > 0, n)
                    single = multi = 0
                    for i in range(n):
                        tg = pg.locator(".mood-toggle").nth(i)
                        tg.scroll_into_view_if_needed()
                        txt = tg.inner_text()
                        m = re.search(r"·\s*(\d+)\s*$", txt.strip())
                        tg.click()
                        pg.wait_for_timeout(500)
                        quotes = pg.locator(".mood-dialog .mood-num").count()
                        head = pg.locator(".mood-dialog-head .mood-label").first.inner_text()
                        mh = re.search(r"·\s*(\d+)\s*$", head.strip())
                        single += quotes == 1
                        multi += quotes > 1
                        chk(dev, f"{lang}/{sid} #{i + 1}: число на кнопке = числу цитат в окне ({quotes})", bool(m) and int(m.group(1)) == quotes, f"кнопка «{txt}»")
                        chk(dev, f"{lang}/{sid} #{i + 1}: число в шапке окна = числу цитат ({quotes})", bool(mh) and int(mh.group(1)) == quotes, f"шапка «{head}»")
                        pg.keyboard.press("Escape")
                        pg.wait_for_timeout(300)
                        if pg.locator(".mood-dialog").count():
                            pg.locator(".mood-close").first.click()
                            pg.wait_for_timeout(300)
                    if sid == "offering-bhoga":
                        chk(dev, f"{lang}/{sid}: в главе есть блоки и с 1, и с несколькими цитатами", single >= 1 and multi >= 1, f"1: {single}, >1: {multi}")
                except Exception as e:
                    chk(dev, f"{lang}/{sid}", False, "ERR " + str(e)[:200])
        b.close()

print(f"\n{sum(res)}/{len(res)} passed")
sys.exit(0 if res and all(res) else 1)
