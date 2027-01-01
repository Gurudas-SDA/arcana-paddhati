"""A325 — Satkirti 01.01.2027, burtiski (S msg 12933, 12952, 12957): kreisā paneļa («Содержание») galva.

S 12933: «…эти функции… дублируют друг друга. Их надо уменьшить… „В начало“ очень важна… Может, эту функцию перебросить выше… вместо „Обложки“».
S 12952: «…тоже вместо крестика написать „Свернуть“?… мы сворачиваем эту панель».
S 12957: «Хорошо. Только „В начало“ ты пиши тем же шрифтом, что все остальные…, не надо так прямо выделять сильно».
Apstiprinātais:
 1. augšējā rinda: pa kreisi ⌂ «В начало», pa labi «Свернуть» (✕ vietā). «Обложка» galvā nav. Atsevišķas rindas «В начало» zem cilnēm nav;
 2. «В начало» tas pats fonts, izmērs, svars un krāsa kā pārējām saraksta rindām (ne liela, ne trekna, ne zelta); izceltais stāvoklis
    pēc 1. pieskāriena — kā A309;
 3. «В начало» uzvedība (A309): 1. pieskāriens sakļauj un izceļ, panelis paliek; 2. aizver paneli un atver vāku; darbojas arī no
    «Закладки»/«Заметки» un ar meklēšanas tekstu (tad parāda «Содержание» sākuma skatu: cilne «Содержание», meklēšana notīrīta);
 4. «Свернуть» aizver paneli, lasītājs paliek tajā pašā vietā; pieskāriena laukums — visa rinda no «В начало» beigām līdz paneļa labajai
    malai, visā rindas augstumā; «В начало» laukums — no kreisās malas līdz vārda beigām;
 5. meklēšana, cilnes, saraksts nemainās; visas valodas, 360 px: nekas nepārklājas.
# tehniskais slieksnis Lipikāra, nav S noteikums: pieskāriena laukums rindai ≥ 44 px; ±1,5 px rāmju salīdzinājumā; «pārklājas» = rāmji krustojas > 1 px.
usage: python s_a325_sidebar_head.py <base-url>   (krīt pirms uz iepriekšējās būves, iet pēc); devices: QA_DEVICES
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
DEVICES = qa.devices(["pixel7", "iphone14", "ipad-portrait", "desktop"])
LANG = "ru-iast"
CHAPTER = "arcana-procedure"
MENU = ".mobile-menu[data-open]"
res = []

HEAD = """() => {
  const a = document.querySelector('.mobile-menu[data-open] aside');
  if (!a) return null;
  const r = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return {l: +b.left.toFixed(1), r: +b.right.toFixed(1), t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), h: +b.height.toFixed(1)}; };
  const txt = (e) => e ? e.textContent.trim().replace(/\\s+/g, ' ') : null;
  const cs = (e) => { if (!e) return null; const c = getComputedStyle(e); return {ff: c.fontFamily, fs: c.fontSize, fw: c.fontWeight, col: c.color, ls: c.letterSpacing}; };
  const home = a.querySelector('[data-toc-cover]');
  const homeSpan = home && home.querySelector('span');
  const btn = a.querySelector('button.sidebar-close');
  const search = a.querySelector('input[type=search]');
  const tabs = a.querySelector('[data-sidebar-tabs]');
  const covers = [...a.querySelectorAll('[data-toc-cover]')];
  // reference: the first plain list row (a chapter row, not lit, not «В начало»)
  const ref = [...a.querySelectorAll('.toc-scroll [data-toc-row]')].find(e => !e.hasAttribute('data-toc-lit') && e.querySelector('span, div'));
  const refText = ref && (ref.querySelector('span[class*=text-sm], span[class*=text-], span, div') || ref);
  // the text range of the word «В начало»
  let word = null;
  if (homeSpan) { const g = document.createRange(); g.selectNodeContents(homeSpan); word = r(g); }
  let bw = null;
  if (btn) { const g = document.createRange(); g.selectNodeContents(btn); bw = r(g); }
  const headEl = home && home.parentElement;
  const all = (a.textContent || '');
  return {
    aside: r(a), head: r(headEl), home: r(home), word, btn: r(btn), btnWord: bw, search: r(search), tabs: r(tabs),
    homeText: txt(home), btnText: txt(btn), covers: covers.length, coverInNav: !!a.querySelector('nav [data-toc-cover]'),
    hasObl: !!a.querySelector('.contents-title') || /Обложка|Cover/.test(txt(headEl) || ''),
    hasX: !!(btn && btn.querySelector('svg')),
    homeStyle: cs(homeSpan), refStyle: cs(refText), refText: txt(refText),
    homeLit: home && home.hasAttribute('data-toc-lit'),
    homeSvg: home && home.querySelector('svg') ? r(home.querySelector('svg')) : null,
    btnClipped: btn ? btn.scrollWidth > btn.clientWidth + 1 : null,
    homeClipped: home ? home.scrollWidth > home.clientWidth + 1 : null,
  };
}"""
STATE = """() => {
  const m = document.querySelector('.mobile-menu[data-open]');
  const a = m && m.querySelector('aside');
  const sc = a && a.querySelector('.toc-scroll');
  const tab = a && a.querySelector('[data-sidebar-tab][aria-selected=true]');
  const q = a && a.querySelector('input[type=search]');
  return {menu: !!m, url: location.pathname + location.hash, length: history.length,
    lit: a ? [...a.querySelectorAll('[data-toc-lit]')].map(e => e.dataset.tocRow || e.dataset.result) : [],
    open: a ? [...a.querySelectorAll('nav [aria-expanded=true][data-toc-toggle], nav [aria-expanded=true][data-toc-chapter]')].map(e => e.dataset.tocToggle || e.dataset.tocChapter).sort() : [],
    scrollTop: sc ? Math.round(sc.scrollTop) : null, tab: tab ? tab.dataset.sidebarTab : null, query: q ? q.value : null,
    readY: Math.round(document.querySelector('main') ? document.querySelector('main').scrollTop : scrollY), winY: Math.round(scrollY)};
}"""


def chk(dev, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {'' if ok else json.dumps(info, ensure_ascii=False)[:700]}", flush=True)


def near(a, b, tol=1.5):
    return a is not None and b is not None and abs(a - b) <= tol


def run_device(p, dev, eng, o):
    b = getattr(p, eng).launch()
    touch = bool(o.get("has_touch"))

    def fresh(path=f"{LANG}/{CHAPTER}/", opts=None):
        ctx = b.new_context(service_workers="block", locale="ru-RU", **(opts or o))
        ctx.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true')}catch(e){}")
        pg = ctx.new_page()
        pg.goto(f"{BASE}/{path}", wait_until="networkidle")
        pg.wait_for_timeout(900)
        return ctx, pg

    def click_at(pg, x, y, wait=600):
        (pg.touchscreen.tap if touch else pg.mouse.click)(x, y)
        pg.wait_for_timeout(wait)

    def tap(pg, sel, wait=500):
        loc = pg.locator(sel).first
        loc.scroll_into_view_if_needed()
        (loc.tap if touch else loc.click)()
        pg.wait_for_timeout(wait)

    def contents(pg, opts=None):
        vw = (opts or o)["viewport"]["width"]
        for _ in range(4):
            if pg.locator(".reader-chrome[data-shown]").count():
                break
            click_at(pg, vw - 6, 400, 300)
        tap(pg, "[data-reader-action=contents]", 800)

    try:
        ctx, pg = fresh()
        contents(pg)
        h = pg.evaluate(HEAD)
        st0 = pg.evaluate(STATE)
        chk(dev, "1 galva: pa kreisi «В начало», pa labi «Свернуть»",
            h and h["homeText"] == "В начало" and h["btnText"] == "Свернуть" and h["home"]["l"] < h["btn"]["l"], h)
        chk(dev, "1 ✕ nav, «Обложка» galvā nav", h and not h["hasX"] and not h["hasObl"], h)
        chk(dev, "1 «В начало» ir TIKAI galvā (virs meklēšanas), zem cilnēm rindas nav", h and h["covers"] == 1 and not h["coverInNav"]
            and h["home"]["b"] <= h["search"]["t"] + 1, h)
        # 2 style: the same font as the other list rows
        hs, rs = (h or {}).get("homeStyle"), (h or {}).get("refStyle")
        chk(dev, "2 «В начало» = tas pats fonts, izmērs, svars, krāsa kā pārējām saraksta rindām (ne liela, ne trekna, ne zelta)",
            hs and rs and hs["ff"] == rs["ff"] and hs["fs"] == rs["fs"] and hs["fw"] == rs["fw"] and hs["col"] == rs["col"], [hs, rs, h and h["refText"]])
        chk(dev, "2 «В начало» nav izcelta, kamēr lasītājs ir citā vietā", h and not h["homeLit"], h)
        # 4 touch areas
        a, hd, hm, bt, wd = h["aside"], h["head"], h["home"], h["btn"], h["word"]
        chk(dev, "4 «В начало» laukums: no paneļa kreisās malas līdz vārda beigām", near(hm["l"], a["l"]) and 0 <= hm["r"] - wd["r"] <= 18, h)
        chk(dev, "4 «Свернуть» laukums: no «В начало» beigām līdz paneļa labajai malai, visā rindas augstumā (≥ 44 px)",
            near(bt["l"], hm["r"]) and near(bt["r"], a["r"]) and near(bt["t"], hd["t"]) and near(bt["b"], hd["b"]) and bt["h"] >= 43.5, h)
        chk(dev, "4 «Свернуть» vārds pie labās malas, nav nogriezts", h["btnClipped"] is False and a["r"] - h["btnWord"]["r"] <= 20, h)
        # 4 «Свернуть» closes, the reader stays
        pg.evaluate("window.__y0 = 0")
        mid_y = (bt["t"] + bt["b"]) / 2
        xs = [("kreisā mala", bt["l"] + 3), ("vidus", (bt["l"] + bt["r"]) / 2), ("labā mala", bt["r"] - 3)]
        for label, x in xs:
            ctx2, pg2 = fresh()
            contents(pg2)
            before = pg2.evaluate(STATE)
            hh = pg2.evaluate(HEAD)
            y = (hh["btn"]["t"] + hh["btn"]["b"]) / 2
            click_at(pg2, x, y, 900)
            after = pg2.evaluate(STATE)
            chk(dev, f"4 pieskāriens «Свернуть» ({label}): panelis aizvērts, lasītājs tajā pašā vietā, URL tas pats",
                not after["menu"] and after["url"] == before["url"] and abs(after["readY"] - before["readY"]) <= 4, [before, after])
            ctx2.close()
        ctx.close()

        # 3 «В начало» behaviour (A309) from the header
        ctx, pg = fresh()
        contents(pg)
        grp = pg.locator(f"{MENU} [data-toc-toggle]").first
        gid = grp.get_attribute("data-toc-toggle")
        tap(pg, f"{MENU} [data-toc-toggle='{gid}']", 600)
        before = pg.evaluate(STATE)
        tap(pg, f"{MENU} [data-toc-cover]", 700)
        s1 = pg.evaluate(STATE)
        chk(dev, "3 1. pieskāriens «В начало»: panelis paliek, viss sakļauts, izcelta tikai «В начало», URL un vēsture nemainās",
            s1["menu"] and s1["open"] == [] and s1["lit"] == ["cover"] and s1["url"] == before["url"] and s1["length"] == before["length"], [before, s1])
        tap(pg, f"{MENU} [data-toc-cover]", 900)
        s2 = pg.evaluate(STATE)
        chk(dev, "3 2. pieskāriens: panelis aizvērts, atvērts vāks", not s2["menu"] and s2["url"].rstrip("/").endswith("/" + LANG), s2)
        ctx.close()

        # 3 from «Закладки» / «Заметки» and with a search text → the «Содержание» start view
        for what in ("bookmarks", "notes", "query"):
            ctx, pg = fresh()
            contents(pg)
            if what == "query":
                pg.locator(f"{MENU} input[type=search]").first.fill("асана")
                pg.wait_for_timeout(600)
            else:
                tap(pg, f"{MENU} [data-sidebar-tab={what}]", 500)
            s_in = pg.evaluate(STATE)
            hh = pg.evaluate(HEAD)
            chk(dev, f"3 ({what}): galvā «В начало» un «Свернуть» redzami", hh and hh["homeText"] == "В начало" and hh["btnText"] == "Свернуть", hh)
            tap(pg, f"{MENU} [data-toc-cover]", 800)
            s = pg.evaluate(STATE)
            chk(dev, f"3 ({what}): 1. pieskāriens parāda «Содержание» sākuma skatu (cilne «Содержание», meklēšana tukša, sakļauts), panelis paliek",
                s["menu"] and s["tab"] == "contents" and s["query"] == "" and s["open"] == [] and s["lit"] == ["cover"], [s_in, s])
            ctx.close()

        # 5 search / tabs unchanged: a query still filters, the tabs still switch
        ctx, pg = fresh()
        contents(pg)
        pg.locator(f"{MENU} input[type=search]").first.fill("асана")
        pg.wait_for_timeout(600)
        n = pg.locator(f"{MENU} [data-result]").count()
        chk(dev, "5 meklēšana strādā (rezultāti redzami)", n > 0, n)
        ctx.close()
    except Exception as e:  # noqa: BLE001
        chk(dev, "izpilde", False, "ERR " + str(e)[:500])

    # 5 all languages, 360 px: nothing overlaps (phone only)
    if dev == "pixel7":
        # every language of the app (the UI files), English is the unprefixed root
        import glob
        langs = sorted(os.path.basename(f)[3:-5] for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "ui.*.json")))
        opts = dict(o)
        opts["viewport"] = {"width": 360, "height": 740}
        for lang in langs:
            try:
                ctx, pg = fresh(f"{CHAPTER}/" if lang == "en" else f"{lang}/{CHAPTER}/", opts)
                contents(pg, opts)
                h = pg.evaluate(HEAD)
                ok = bool(h) and h["home"]["r"] <= h["btn"]["l"] + 1 and h["btn"]["r"] <= h["aside"]["r"] + 1 and not h["btnClipped"] and not h["homeClipped"] \
                    and h["word"]["r"] <= h["home"]["r"] + 1 and h["btnWord"]["l"] >= h["home"]["r"] - 1 and h["head"]["h"] <= 64
                chk(dev, f"5 360 px, valoda {lang}: «{h and h['homeText']}» / «{h and h['btnText']}» nepārklājas, nav nogriezts, viena rinda", ok, h)
                ctx.close()
            except Exception as e:  # noqa: BLE001
                chk(dev, f"5 360 px {lang}", False, "ERR " + str(e)[:300])
    b.close()


with sync_playwright() as p:
    for dev, eng, o in DEVICES:
        run_device(p, dev, eng, o)

print(f"\n{sum(res)}/{len(res)} passed")
sys.exit(0 if res and all(res) else 1)
