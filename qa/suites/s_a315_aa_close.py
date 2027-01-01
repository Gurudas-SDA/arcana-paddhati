"""A315 — Satkirti 01.01.2027, burtiski (S msg 12764, apstiprināts ar «Да» msg 12768):
«„свернуть содержание“… отменяем эту функцию касательно содержания, она будет функцию выполнять конкретно этого окошка,
чтобы выйти с него и обратно вернуться оттуда, где я там что-то читал. Потому что чтобы мне выйти с неё, мне надо где-то
найти маленькое пространство на экране».
Apstiprinātais:
 1. paneļa «Аа» apakšā, atdalītāja apakšā, — poga «Закрыть» (EN «Close») ar ✕; krāsa = parastā paneļa teksta krāsa (ne sarkana);
    vietā, kur bija «Свернуть содержание»; «Свернуть содержание» vairs nav;
 2. pieskāriens aizver paneli, lasītājs paliek TAJĀ PAŠĀ teksta vietā (Страницы un Лента), uz vāku nemet, saturu nesakļauj,
    vēstures ierakstu neraksta;
 3. iestatījumi (izmērs, tēma, režīms, tulkojumi, valoda) paliek;
 1b. (S msg 12785, 01.01.2027: «эта нижняя панель так и работала… вся панель эта нижняя, она выполняет функцию той кнопки… ничего менять там не надо,
    только надпись и функцию») — pieskāriena laukums, izmērs un atstarpes TIE PAŠI kā vecajai pogai «Свернуть содержание» (visa rinda paneļa
    platumā): ierobežojošais rāmis ±1 px (izmērīts uz origin/main: normāli ekrāni kreisā/labā mala 15, platums 290, augstums 44, līdz paneļa
    apakšai 15; zemie ekrāni (V99) 13 / 294 / 44 / 5); pieskāriens rindas kreisajā malā, vidū un labajā malā aizver paneli; pārējie
    paneļa elementi paneli neaizver;
 4. pieskāriens blakus panelim to aizver kā līdz šim (kontrole: gala stāvoklis tāds pats kā ar pogu).
# tehniskais slieksnis Lipikāra, nav S noteikums: lasīšanas vieta mainās ne vairāk par 4 px («ne vairāk par dažiem px»); 1200 ms pēc pieskāriena;
#   pogas rinda ≥ 40 px (pieskāriena laukums).
usage: python s_a315_aa_close.py <base-url>   (krīt pirms uz iepriekšējās būves, iet pēc); devices: QA_DEVICES
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
DEVICES = qa.devices(["pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "desktop"])
LANG = "ru-iast"
CHAP = "arcana-procedure"
PX = 4
res = []

STATE = """() => {
  const main = document.querySelector('.app-main');
  const ls = k => localStorage.getItem(k);
  const w = window.innerWidth, h = window.innerHeight;
  // the reading place: the text block under a fixed point of the screen (its id / start of text + distance from the screen top)
  let el = document.elementFromPoint(w / 2, h * 0.4);
  while (el && el.parentElement && !/^(P|LI|H1|H2|H3|H4|BLOCKQUOTE|FIGURE)$/.test(el.tagName)) el = el.parentElement;
  const r = el ? el.getBoundingClientRect() : null;
  const tr = Object.keys(localStorage).filter(k => /transl/i.test(k)).map(k => k + '=' + localStorage.getItem(k)).sort();
  return {
    path: location.pathname + location.hash, length: history.length,
    scrollTop: Math.round(main.scrollTop), block: el ? (el.id || (el.textContent || '').trim().slice(0, 40)) : null,
    blockTop: r ? Math.round(r.top) : null,
    panel: !!document.querySelector('.reader-panel'), theme: ls('ap.readerTheme'), size: ls('ap.readerSize'),
    layout: ls('ap.readerLayout'), tr: tr.join(';'),
    htmlTheme: document.documentElement.getAttribute('data-reader-theme'),
  };
}"""

BUTTON = """() => {
  const p = document.querySelector('.reader-panel');
  const b = p && p.querySelector('.reader-aa-close');
  const sw = p && p.querySelector('.reader-switch-label');
  const sep = p && p.querySelector('.reader-aa-close-sep');
  const old = p && [...p.querySelectorAll('button')].filter(x => /Свернуть содержание|Collapse contents/.test(x.innerText));
  if (!b) return {exists: false, old: old ? old.length : null};
  const br = b.getBoundingClientRect(), pr = p.getBoundingClientRect();
  const kids = [...p.children];
  return {exists: true, label: b.innerText.trim(), aria: b.getAttribute('aria-label'), old: old.length,
    lines: b.querySelectorAll('svg line').length, rotate: !!b.querySelector('.lucide-rotate-cw'),
    color: getComputedStyle(b).color, textColor: sw ? getComputedStyle(sw).color : null,
    h: Math.round(br.height), last: kids[kids.length - 1] === b, sepBefore: !!sep && kids[kids.length - 2] === sep,
    inside: br.top >= pr.top - 0.5 && br.bottom <= pr.bottom + 0.5,
    geo: {l: br.left - pr.left, r: pr.right - br.right, b: pr.bottom - br.bottom, gap: sep ? br.top - sep.getBoundingClientRect().bottom : null, x0: br.left, x1: br.right, y0: br.top, y1: br.bottom, panelW: pr.width}, scrolls: p.scrollHeight > p.clientHeight + 1};
}"""

OPEN_COUNT = "() => document.querySelectorAll('.mobile-menu[data-open] [aria-expanded=\"true\"]').length"


def chk(dev, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {'' if ok else json.dumps(info, ensure_ascii=False)[:700]}", flush=True)


def run_device(p, dev, eng, o):
    try:
        b = getattr(p, eng).launch()
    except Exception:  # WebKit libs missing on this server: same viewport + touch in Chromium (CSS layout is what is measured)
        b = p.chromium.launch()
        o = {k: v for k, v in o.items() if k != "user_agent"}
    touch = bool(o.get("has_touch"))
    vw = o["viewport"]["width"]

    def tap(pg, sel, wait=500):
        loc = pg.locator(sel).first
        loc.scroll_into_view_if_needed()
        (loc.tap if touch else loc.click)()
        pg.wait_for_timeout(wait)

    def bars(pg):
        for _ in range(5):
            if pg.locator(".reader-chrome[data-shown]").count():
                return
            (pg.touchscreen.tap if touch else pg.mouse.click)(vw - 6, 400)
            pg.wait_for_timeout(350)

    def open_panel(pg):
        bars(pg)
        pg.evaluate("document.querySelector('[data-reader-action=\"aa\"]').click()")
        pg.wait_for_selector(".reader-panel", timeout=10000)
        pg.wait_for_timeout(700)

    def open_menu(pg):
        for _ in range(3):
            bars(pg)
            pg.evaluate("document.querySelector('[data-reader-action=\"contents\"]').click()")
            pg.wait_for_timeout(800)
            if pg.evaluate("!!document.querySelector('.mobile-menu[data-open]')"):
                return True
        return False

    def fresh(layout, lang=LANG, path=CHAP, extra="", vp=None):
        oo = dict(o, viewport=vp) if vp else o
        ctx = b.new_context(service_workers="block", locale="ru-RU" if lang == LANG else "en-US", **oo)
        ctx.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true');"
                            "localStorage.setItem('arcanaShowTranslations','1');localStorage.setItem('ap.readerTheme','night');localStorage.setItem('ap.readerSize','1.2');"
                            f"localStorage.setItem('ap.readerLayout','{layout}');}}catch(e){{}}")
        pg = ctx.new_page()
        pg.goto(f"{BASE}/{lang}/{path}/" if lang == LANG else f"{BASE}/{path}/", wait_until="networkidle")
        if layout == "scroll":
            pg.wait_for_selector("[data-continuous-book]", state="attached", timeout=30000)
            qa.wait_for_book_chapter(pg, path)
        qa.wait_app_ready(pg)
        pg.wait_for_timeout(900)
        return ctx, pg

    try:
        for layout in ("page", "scroll"):
            finals = {}
            for how in ("button", "beside"):
                ctx, pg = fresh(layout)
                qa.scroll_chapter(pg, 0.35)
                pg.wait_for_timeout(900)
                # something opened in the contents by hand (two taps per row), then the menu closed again
                menu_ok = open_menu(pg)
                for _ in range(2):
                    pg.evaluate("document.querySelectorAll('.mobile-menu[data-open] [data-toc-group-row]').forEach(e => e.click())")
                    pg.wait_for_timeout(400)
                opened0 = pg.evaluate(f"({OPEN_COUNT})()")
                pg.evaluate("(document.querySelector('.mobile-menu[data-open] button[aria-label=\"Закрыть меню\"]') || {click(){}}).click()")
                pg.wait_for_timeout(900)
                bars(pg)
                place = pg.evaluate(STATE)  # the reading place BEFORE the panel opens (with the panel open the dimming is under the point)
                open_panel(pg)
                if how == "button":
                    btn = pg.evaluate(f"({BUTTON})()")
                    chk(dev, f"{layout}: panel has «Закрыть» with ✕ (two lines), no «Свернуть содержание», no rotate icon",
                        btn["exists"] and btn["label"] == "Закрыть" and btn["lines"] == 2 and not btn["rotate"] and btn["old"] == 0, btn)
                    chk(dev, f"{layout}: «Закрыть» is the last row under the divider, inside the panel",
                        btn["exists"] and btn["last"] and btn["sepBefore"] and btn["inside"], btn)
                    chk(dev, f"{layout}: colour = the panel's ordinary text colour (not red), row >= 40 px, clear aria-label",
                        btn["exists"] and btn["color"] == btn["textColor"] and btn["h"] >= 40 and "Закрыть" in (btn["aria"] or ""), btn)
                if how == "button" and btn["exists"]:
                    g = btn["geo"]
                    # exactly the old button's box on origin/main (S 12785), +-1 px
                    chk(dev, f"{layout}: the button has the SAME box as the old «Свернуть содержание» (row at full panel width, 290 x 44, 15 px from the panel's edges)",
                        abs(g["l"] - 15) <= 1 and abs(g["r"] - 15) <= 1 and abs((g["x1"] - g["x0"]) - 290) <= 1 and abs(btn["h"] - 44) <= 1 and abs(g["b"] - 15) <= 1, btn)
                    # another panel element does NOT close the panel
                    pg.evaluate("document.querySelector('.reader-panel-title').click()")
                    pg.wait_for_timeout(500)
                    chk(dev, f"{layout}: a tap on another panel element (the title) does not close the panel", pg.evaluate("!!document.querySelector('.reader-panel')"), "")
                before = dict(pg.evaluate(STATE), scrollTop=place["scrollTop"], block=place["block"], blockTop=place["blockTop"])
                if how == "button":
                    if not pg.locator(".reader-aa-close").count():
                        chk(dev, f"{layout}: button tap", False, "no .reader-aa-close")
                        ctx.close()
                        continue
                    tap(pg, ".reader-aa-close", 1300)
                else:
                    # a tap beside the panel (on the dimming), as before
                    (pg.touchscreen.tap if touch else pg.mouse.click)(8, 200)
                    pg.wait_for_timeout(1300)
                after = pg.evaluate(STATE)
                finals[how] = after
                chk(dev, f"{how}/{layout}: panel closed", before["panel"] and not after["panel"], {"before": before, "after": after})
                chk(dev, f"{how}/{layout}: same chapter and URL, not on the cover", after["path"] == before["path"] and CHAP in after["path"], {"before": before["path"], "after": after["path"]})
                chk(dev, f"{how}/{layout}: the reading place stays (<= {PX} px, same text block)",
                    abs(after["scrollTop"] - before["scrollTop"]) <= PX and after["block"] == before["block"]
                    and (after["blockTop"] is not None and before["blockTop"] is not None and abs(after["blockTop"] - before["blockTop"]) <= PX), {"before": before, "after": after})
                chk(dev, f"{how}/{layout}: no history entry added (length unchanged)", after["length"] == before["length"], {"before": before["length"], "after": after["length"]})
                chk(dev, f"{how}/{layout}: settings stay — theme night, size 1.2, layout, translations, language",
                    after["theme"] == "night" and after["size"] == "1.2" and after["layout"] == layout and after["htmlTheme"] == "night"
                    and after["tr"] == before["tr"] and f"/{LANG}/" in after["path"], {"before": before, "after": after})
                chk(dev, f"{how}/{layout}: «show all translations» switch stays on", "arcanaShowTranslations=1" in after["tr"], after["tr"])
                menu_ok2 = open_menu(pg)
                opened1 = pg.evaluate(f"({OPEN_COUNT})()")
                chk(dev, f"{how}/{layout}: what was opened in the contents stays opened ({opened0} -> {opened1})", menu_ok and menu_ok2 and opened0 >= 1 and opened1 >= opened0, {"menu": [menu_ok, menu_ok2], "before": opened0, "after": opened1})
                ctx.close()
            if "button" in finals and "beside" in finals:
                a, c = finals["button"], finals["beside"]
                chk(dev, f"{layout}: button ends like a tap beside the panel (path, history length, panel closed)",
                    a["path"] == c["path"] and a["length"] == c["length"] and a["panel"] == c["panel"], {"button": a, "beside": c})
            for vp in ([None] + ([{"width": 360, "height": 600}] if dev == "pixel7" and layout == "page" else [])):
                # S 12785: a tap on the row's left edge, middle and right edge closes, the reading place stays
                for pt in ("left edge", "middle", "right edge"):
                    ctx, pg = fresh(layout, vp=vp)
                    qa.scroll_chapter(pg, 0.35)
                    pg.wait_for_timeout(900)
                    bars(pg)
                    place = pg.evaluate(STATE)
                    open_panel(pg)
                    g = pg.evaluate(f"({BUTTON})()")
                    if not g["exists"]:
                        chk(dev, f"{layout}{" LOW 360x600" if vp else ""}: strip tap {pt}", False, g)
                        ctx.close()
                        continue
                    q = g["geo"]
                    x = {"left edge": q["x0"] + 3, "middle": (q["x0"] + q["x1"]) / 2, "right edge": q["x1"] - 3}[pt]
                    y = (q["y0"] + q["y1"]) / 2
                    (pg.touchscreen.tap if touch else pg.mouse.click)(x, y)
                    pg.wait_for_timeout(1300)
                    af = pg.evaluate(STATE)
                    chk(dev, f"{layout}{" LOW 360x600" if vp else ""}: strip tap {pt} ({round(x)},{round(y)}) closes the panel, reading place stays",
                        not af["panel"] and af["path"] == place["path"] and abs(af["scrollTop"] - place["scrollTop"]) <= PX and af["block"] == place["block"]
                        and abs(af["blockTop"] - place["blockTop"]) <= PX, {"before": place, "after": af})
                    ctx.close()
        if dev == "pixel7":
            ctx, pg = fresh("page", lang="en")
            open_panel(pg)
            btn = pg.evaluate(f"({BUTTON})()")
            chk(dev, "EN label «Close»", btn["exists"] and btn["label"] == "Close" and btn["old"] == 0, btn)
            ctx.close()
    finally:
        b.close()


with sync_playwright() as p:
    for dev, eng, o in DEVICES:
        run_device(p, dev, eng, o)

print(f"{sum(res)}/{len(res)} PASS")
sys.exit(0 if all(res) else 1)
