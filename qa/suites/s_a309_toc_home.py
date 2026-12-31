"""A309 — Satkirti 31.12.2026, burtiski (S msg 12598, 12609, 12612, 12621): saturs (panelis «Содержание»), galva un pirmā rinda.

Noteikums (S 12598/12609/12612/12621, kopsavilkums):
 1. Paneļa galvas virsraksts (saite ar grāmatas ikonu) = «Обложка»; VIENS pieskāriens aizver paneli un atver obложку. Cilne «Содержание»
    blakus «Закладки»/«Заметки» paliek.
 2. Pirmā rinda = «В начало» (EN «Home») ar mājas ikonu:
    - pirmais pieskāriens: viss saturs sakļaujas uz sākuma izskatu (visas daļas un nodaļu saraksti aizvērti, saraksts ritināts augšā), panelis
      PALIEK atvērts, lapa/URL nemainās; izcelta ir TIKAI rinda «В начало» — nodaļai/daļai, kurā lasītājs ir, izcēluma nav;
    - nākamais pieskāriens, kamēr «В начало» izcelta un viss sakļauts: panelis aizveras un atveras obложка;
    - ja pa vidu lasītājs kaut ko izvērš, «В начало» izcēlums pazūd un nākamais pieskāriens atkal sakļauj;
    - panelis aizvērts un atvērts no jauna → izcēlums atkal lasītāja vietā; ja lasītājs ir uz obложки un saturs jau sakļauts, rinda jau ir
      izcelta: pieskāriens aizver paneli;
    - sakļaušana neraksta jaunu vēstures ierakstu (V89: izvēršana/sakļaušana nav vēstures solis).
usage: python s_a309_toc_home.py <base-url>   (krīt pirms uz iepriekšējās būves, iet pēc); devices: QA_DEVICES
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
LANG = "ru-iast"
CHAPTER = "arcana-procedure"
GROUP = "temple-worship"
res = []

STATE = """() => {
  const nav = document.querySelector('.mobile-menu[data-open] nav');
  const sc = nav && nav.querySelector('.toc-scroll');
  const cov = nav && nav.querySelector('[data-toc-cover]');
  const title = document.querySelector('.mobile-menu[data-open] .contents-title');
  const tab = document.querySelector('.mobile-menu[data-open] [data-sidebar-tab=contents]');
  return {
    url: location.pathname + location.hash, menu: !!nav, length: history.length,
    lit: nav ? [...nav.querySelectorAll('[data-toc-lit]')].map(e => e.dataset.tocRow || e.dataset.result) : [],
    open: nav ? [...nav.querySelectorAll('[aria-expanded=true][data-toc-toggle], [aria-expanded=true][data-toc-chapter]')]
      .map(e => e.dataset.tocToggle || e.dataset.tocChapter).sort() : [],
    scrollTop: sc ? Math.round(sc.scrollTop) : null,
    cover: cov ? cov.textContent.trim().replace(/\\s+/g, ' ') : null,
    title: title ? title.textContent.trim() : null,
    tab: tab ? tab.textContent.trim() : null,
    goldRows: nav ? [...nav.querySelectorAll('.toc-scroll [data-toc-row]')].filter(e => getComputedStyle(e).borderLeftColor !== 'rgba(0, 0, 0, 0)'
      && getComputedStyle(e).backgroundColor !== 'rgba(0, 0, 0, 0)').length : null,
  };
}"""
MENU = ".mobile-menu[data-open]"


def chk(dev, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {'' if ok else json.dumps(info, ensure_ascii=False)[:600]}", flush=True)


def run_device(p, dev, eng, o):
    b = getattr(p, eng).launch()

    def fresh(path=f"{LANG}/{CHAPTER}/"):
        ctx = b.new_context(service_workers="block", locale="ru-RU", **o)
        ctx.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true')}catch(e){}")
        pg = ctx.new_page()
        pg.goto(f"{BASE}/{path}", wait_until="networkidle")
        pg.wait_for_timeout(900)
        return ctx, pg

    def st(pg):
        return pg.evaluate(STATE)

    def tap(pg, sel, wait=500):
        loc = pg.locator(sel).first
        loc.scroll_into_view_if_needed()
        (loc.tap if o.get('has_touch') else loc.click)()
        pg.wait_for_timeout(wait)

    def contents(pg):
        for _ in range(4):
            if pg.locator(".reader-chrome[data-shown]").count():
                break
            (pg.touchscreen.tap if o.get('has_touch') else pg.mouse.click)(o["viewport"]["width"] - 6, 400)
            pg.wait_for_timeout(300)
        tap(pg, "[data-reader-action=contents]", 800)

    def expand_group(pg):
        # one part opened by hand: the reader «expands something»
        if GROUP not in st(pg)["open"]:
            tap(pg, f"{MENU} [data-toc-toggle='{GROUP}']", 600)

    try:
        # ---- 1 header = «Обложка», one tap closes the panel and opens the cover; the tab stays «Содержание»
        ctx, pg = fresh()
        contents(pg)
        s = st(pg)
        chk(dev, "1 galvas virsraksts «Обложка», cilne «Содержание»", s["title"] == "Обложка" and s["tab"] == "Содержание", s)
        tap(pg, f"{MENU} a:has(.contents-title)", 900)
        s = st(pg)
        chk(dev, "1 viens pieskāriens galvai: panelis aizvērts, atvērta obложка", not s["menu"] and s["url"].rstrip("/").endswith("/" + LANG), s)
        ctx.close()

        # ---- 2 first tap on «В начало»: collapses, panel stays, URL same, only «В начало» lit, list at top, no history entry
        ctx, pg = fresh()
        contents(pg)
        expand_group(pg)
        pg.evaluate("document.querySelector('.mobile-menu[data-open] .toc-scroll').scrollTop = 120")
        before = st(pg)
        chk(dev, "2 rindas teksts «В начало»", before["cover"] == "В начало", before)
        chk(dev, "2 pirms: daļa izvērsta, lasītāja vietā ir izcēlums", GROUP in before["open"] and len(before["lit"]) == 1 and before["lit"] != ["cover"], before)
        tap(pg, f"{MENU} [data-toc-cover]", 700)
        s1 = st(pg)
        chk(dev, "2 1. pieskāriens: panelis atvērts, URL un vēsture nemainās", s1["menu"] and s1["url"] == before["url"] and s1["length"] == before["length"], [before, s1])
        chk(dev, "2 1. pieskāriens: viss sakļauts, saraksts augšā", s1["open"] == [] and s1["scrollTop"] == 0, s1)
        chk(dev, "2 1. pieskāriens: izcelta TIKAI «В начало», nodaļai/daļai nav izcēluma", s1["lit"] == ["cover"] and s1["goldRows"] == 0, s1)

        # ---- 3 second tap: closes the panel, opens the cover
        tap(pg, f"{MENU} [data-toc-cover]", 900)
        s2 = st(pg)
        chk(dev, "3 2. pieskāriens: panelis aizvērts, atvērta obложка", not s2["menu"] and s2["url"].rstrip("/").endswith("/" + LANG), s2)
        ctx.close()

        # ---- 4 something expanded in between → «В начало» unlit, next tap collapses again (not closes)
        ctx, pg = fresh()
        contents(pg)
        expand_group(pg)
        tap(pg, f"{MENU} [data-toc-cover]", 700)
        mid = st(pg)
        tap(pg, f"{MENU} [data-toc-toggle='{GROUP}']", 600)
        s3 = st(pg)
        chk(dev, "4 pēc izvēršanas «В начало» izcēlums pazūd, lasītāja vieta izcelta", GROUP in s3["open"] and "cover" not in s3["lit"] and len(s3["lit"]) == 1, [mid, s3])
        tap(pg, f"{MENU} [data-toc-cover]", 700)
        s4 = st(pg)
        chk(dev, "4 nākamais pieskāriens atkal sakļauj (panelis paliek, izcelta «В начало»)", s4["menu"] and s4["open"] == [] and s4["lit"] == ["cover"] and s4["url"] == s3["url"], s4)

        # ---- 5 panel closed and opened anew → highlight at the reader's place again
        tap(pg, f"{MENU} button[aria-label='Закрыть меню']", 700)
        contents(pg)
        s5 = st(pg)
        chk(dev, "5 panelis aizvērts un atvērts no jauna: izcēlums lasītāja vietā, ne «В начало»", s5["menu"] and len(s5["lit"]) == 1 and s5["lit"] != ["cover"] and s5["url"] == s3["url"], s5)
        ctx.close()

        # ---- 6 on the cover with the contents already collapsed the row is already lit: one tap closes the panel
        ctx, pg = fresh(f"{LANG}/")
        contents(pg)
        s6 = st(pg)
        chk(dev, "6 uz obложки, saturs sakļauts: «В начало» jau izcelta", s6["menu"] and s6["lit"] == ["cover"] and s6["open"] == [], s6)
        tap(pg, f"{MENU} [data-toc-cover]", 900)
        s7 = st(pg)
        chk(dev, "6 pieskāriens aizver paneli", not s7["menu"] and s7["url"].rstrip("/").endswith("/" + LANG), s7)
        # on the cover with something expanded: the first tap collapses, the second closes
        contents(pg)
        expand_group(pg)
        s8 = st(pg)
        tap(pg, f"{MENU} [data-toc-cover]", 700)
        s9 = st(pg)
        chk(dev, "6 uz obложки ar izvērstu daļu: 1. pieskāriens sakļauj, panelis paliek", GROUP in s8["open"] and s9["menu"] and s9["open"] == [] and s9["lit"] == ["cover"], [s8, s9])
        tap(pg, f"{MENU} [data-toc-cover]", 900)
        chk(dev, "6 un 2. pieskāriens aizver paneli", not st(pg)["menu"])
        ctx.close()
    except Exception as e:  # noqa: BLE001
        chk(dev, "izpilde", False, "ERR " + str(e)[:400])
    b.close()


with sync_playwright() as p:
    for dev, eng, o in qa.devices(["pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "desktop"]):  # S 12630: Android, iPhone, iPad (portrait + landscape), computer (mouse click)
        run_device(p, dev, eng, o)

print(f"\n{sum(res)}/{len(res)} passed")
sys.exit(0 if res and all(res) else 1)
