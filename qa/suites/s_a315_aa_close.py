"""A315c — Satkirti balss 01.01.2027 (msg 12928), burtiski (turpina A315 / S 12764, 12785):
«В окошке „Аа“: 1) нижнюю кнопку убрать совсем — не „Свернуть содержание“, не „Закрыть“; 2) вверху справа вместо маленького ✕ — слово
„Свернуть“; 3) область нажатия — вся верхняя строка от правого края до слов „Текст и фон“ (заголовок панели слева). При нажатии панель
закрывается, читатель остаётся на том же месте текста; настройки остаются. Больше ничего в панели не менять».
Tas nozīmē:
 1. paneļa apakšā NAV pogas (ne «Свернуть содержание», ne «Закрыть», ne atdalītāja); pēdējais paneļa elements = slēdžu bloks;
 2. augšā labajā pusē — vārds «Свернуть» (EN «Collapse»), nevis ✕;
 3. pieskāriena laukums = no virsraksta «Текст и фон» beigām līdz paneļa labajai malai un augšmalai, >= 44 px augsts;
    pieskāriens laukuma kreisajā galā, vidū un labajā galā aizver paneli; pieskāriens pašam virsrakstam neaizver;
 4. lasītājs paliek TAJĀ PAŠĀ teksta vietā (Страницы un Лента), uz vāku nemet, vēsturi nemaina; iestatījumi (izmērs, tēma, režīms,
    tulkojumi, valoda) paliek;
 5. teksts nepārklājas ar virsrakstu 360 px platumā nevienā no 12 UI valodām;
 6. pieskāriens blakus panelim aizver kā līdz šim.
# tehniskais slieksnis Lipikāra, nav S noteikums: lasīšanas vieta mainās ne vairāk par 4 px («на том же месте»); 1200 ms pēc pieskāriena;
#   laukums >= 44 px (pieskāriena laukums); teksta rezerve pret virsrakstu >= 4 px.
usage: python s_a315_aa_close.py <base-url>   (krīt pirms uz iepriekšējās būves, iet pēc); devices: QA_DEVICES
"""
import glob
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
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")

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
  const b = p && p.querySelector('.reader-panel-close');
  const t = p && p.querySelector('.reader-panel-title');
  if (!b) return {exists: false};
  const bad = [...p.querySelectorAll('button')].filter(x => /Свернуть содержание|Collapse contents|Закрыть|Close/.test(x.innerText)).length;
  const bottomOld = p.querySelectorAll('.reader-aa-close, .reader-aa-close-sep').length;
  const br = b.getBoundingClientRect(), pr = p.getBoundingClientRect(), tr = t.getBoundingClientRect();
  const kids = [...p.children], sp = b.querySelector('span');
  const sr = (sp || b).getBoundingClientRect();
  return {exists: true, label: b.innerText.trim(), aria: b.getAttribute('aria-label'), svgs: b.querySelectorAll('svg').length, bad, bottomOld,
    lastIsSwitches: kids[kids.length - 1].classList.contains('reader-switches'), lastCls: kids[kids.length - 1].className,
    h: br.height, x0: br.left, x1: br.right, y0: br.top, y1: br.bottom,
    title: {l: tr.left, r: tr.right, mid: (tr.top + tr.bottom) / 2}, textMid: (sr.top + sr.bottom) / 2,
    gapTitle: br.left - tr.right, rightToPanel: pr.right - br.right - (parseFloat(getComputedStyle(p).borderRightWidth) || 0),
    topToPanel: br.top - pr.top - (parseFloat(getComputedStyle(p).borderTopWidth) || 0),
    text: {l: sr.left, r: sr.right}, scrolls: p.scrollHeight > p.clientHeight + 1};
}"""

# every UI language: the real strings in the panel at 360 px — the word must not touch / overlap the title
FIT = """(s) => {
  const p = document.querySelector('.reader-panel');
  const t = p.querySelector('.reader-panel-title'), b = p.querySelector('.reader-panel-close'), sp = b.querySelector('span');
  if (!sp) return {noSpan: true, titleR: 0, wordL: -99, wordR: 9999, panelR: 0, titleH: 0, wordH: 0};
  t.textContent = s.title; sp.textContent = s.word;
  const tr = t.getBoundingClientRect(), sr = sp.getBoundingClientRect(), br = b.getBoundingClientRect(), pr = p.getBoundingClientRect();
  return {titleR: tr.right, wordL: sr.left, wordR: sr.right, btnL: br.left, btnR: br.right, panelR: pr.right, titleLines: Math.round(tr.height / 16),
          wordH: Math.round(sr.height), titleH: Math.round(tr.height)};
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

    def fresh(layout, lang=LANG, path=CHAP, vp=None):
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
                    chk(dev, f"{layout}: no button at the bottom (no «Закрыть», no «Свернуть содержание», no divider); the last element is the switches block",
                        btn["exists"] and btn["bottomOld"] == 0 and btn["lastIsSwitches"], btn)
                    chk(dev, f"{layout}: top right — the word «Свернуть» (no ✕, no other button text), clear aria-label",
                        btn["exists"] and btn["label"] == "Свернуть" and btn["svgs"] == 0 and btn["bad"] == 0 and "Свернуть" in (btn["aria"] or ""), btn)
                    chk(dev, f"{layout}: the touch area runs from the end of the title «Текст и фон» to the panel's right edge and top edge, >= 44 px high",
                        btn["exists"] and btn["h"] >= 44 and btn["gapTitle"] >= -0.5 and btn["gapTitle"] <= 14 and abs(btn["rightToPanel"]) <= 1 and abs(btn["topToPanel"]) <= 1, btn)
                    chk(dev, f"{layout}: the word sits on the title's line and does not touch the title",
                        btn["exists"] and abs(btn["textMid"] - btn["title"]["mid"]) <= 6 and btn["text"]["l"] >= btn["title"]["r"] + 4, btn)
                    if btn["exists"]:
                        # a tap on the title itself does NOT close the panel (real tap, not a script click)
                        tx = (btn["title"]["l"] + btn["title"]["r"]) / 2
                        ty = btn["title"]["mid"]
                        (pg.touchscreen.tap if touch else pg.mouse.click)(tx, ty)
                        pg.wait_for_timeout(600)
                        chk(dev, f"{layout}: a tap on the title itself does not close the panel", pg.evaluate("!!document.querySelector('.reader-panel')"), {"x": tx, "y": ty})
                before = dict(pg.evaluate(STATE), scrollTop=place["scrollTop"], block=place["block"], blockTop=place["blockTop"])
                if how == "button":
                    if not pg.locator(".reader-panel-close").count():
                        chk(dev, f"{layout}: button tap", False, "no .reader-panel-close")
                        ctx.close()
                        continue
                    tap(pg, ".reader-panel-close", 1300)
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
                # S 12928: a tap on the area's left end, middle and right end closes, the reading place stays
                for pt in ("left end", "middle", "right end"):
                    ctx, pg = fresh(layout, vp=vp)
                    qa.scroll_chapter(pg, 0.35)
                    pg.wait_for_timeout(900)
                    bars(pg)
                    place = pg.evaluate(STATE)
                    open_panel(pg)
                    g = pg.evaluate(f"({BUTTON})()")
                    tag = f"{layout}{' LOW 360x600' if vp else ''}"
                    if not g["exists"]:
                        chk(dev, f"{tag}: area tap {pt}", False, g)
                        ctx.close()
                        continue
                    x = {"left end": g["x0"] + 3, "middle": (g["x0"] + g["x1"]) / 2, "right end": g["x1"] - 3}[pt]
                    y = {"left end": g["y0"] + 22, "middle": (g["y0"] + g["y1"]) / 2, "right end": g["y1"] - 6}[pt]
                    (pg.touchscreen.tap if touch else pg.mouse.click)(x, y)
                    pg.wait_for_timeout(1300)
                    af = pg.evaluate(STATE)
                    chk(dev, f"{tag}: area tap {pt} ({round(x)},{round(y)}) closes the panel, reading place stays",
                        not af["panel"] and af["path"] == place["path"] and abs(af["scrollTop"] - place["scrollTop"]) <= PX and af["block"] == place["block"]
                        and abs(af["blockTop"] - place["blockTop"]) <= PX, {"before": place, "after": af})
                    ctx.close()
        if dev == "pixel7":
            ctx, pg = fresh("page", lang="en")
            open_panel(pg)
            btn = pg.evaluate(f"({BUTTON})()")
            chk(dev, "EN label «Collapse»", btn["exists"] and btn["label"] == "Collapse" and btn["bad"] == 0 and btn["bottomOld"] == 0, btn)
            ctx.close()
            # 360 px, every UI language: the word next to the title, no overlap, the title stays on one line
            ctx, pg = fresh("page", vp={"width": 360, "height": 600})
            open_panel(pg)
            for f in sorted(glob.glob(os.path.join(DATA, "ui.*.json"))):
                d = json.load(open(f, encoding="utf-8"))
                code = os.path.basename(f)[3:-5]
                r = pg.evaluate(f"({FIT})", {"title": d["reader.textSettings"], "word": d.get("reader.collapse", "")})
                chk(dev, f"360 px, UI {code}: «{d.get('reader.collapse', '')}» beside «{d['reader.textSettings']}» — no overlap, one line, inside the panel",
                    bool(d.get("reader.collapse")) and r["wordL"] >= r["titleR"] + 4 and r["wordR"] <= r["panelR"] + 0.5 and r["titleH"] <= 24 and r["wordH"] <= 24, r)
            ctx.close()
    finally:
        b.close()


with sync_playwright() as p:
    for dev, eng, o in DEVICES:
        run_device(p, dev, eng, o)

print(f"{sum(res)}/{len(res)} PASS")
sys.exit(0 if all(res) else 1)
