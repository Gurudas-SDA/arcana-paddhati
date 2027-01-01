"""A326 — Satkirti 01.01.2027, msg 13068 (balss), burtiski:
«Практически на телефоне у меня не работает, и на айпаде не работает. И самое интересное, что я делаю одни и те же движения, как бы ступени,
но они по-разному возвращают. Моё решение сейчас — закрыть эту тему, эту панель убрать совсем, убрать. Когда придёт когда-то время на это,
вернемся к этому вопросу. Сейчас её просто надо убрать.»

Pieņemšana:
 1. Apakšējās joslas «‹ Вернуться» / «Вперёд ›» nav nevienā skatā: vāks, nodaļa (josla paslēpta un izbīdīta), režīmi «Страницы» un «Лента»,
    atvērts «Содержание», meklēšana, atvērts «Аа», zemais ainavas ekrāns (tālrunis).
 2. Tās vietā nav tukšas joslas / rezervētas atstarpes: «Содержание», meklēšana un «Аа» panelis (un to aptumšojums) sniedzas līdz ekrāna apakšai,
    pēdējā rinda ir redzama un pieskarama; vājā statusa rinda «Глава N · %» paliek redzama arī tad, kad augšējā josla ir izbīdīta.
 3. Viss pārējais strādā: augšējā josla, pieskāriens teksta vidū (josla parādās/pazūd), sistēmas «atpakaļ» (pārlūka go_back/go_forward).
# tehniskais slieksnis Lipikāra, nav S noteikums: 2 px pielaide rāmjiem; gaidīšana 500-1200 ms; «redzama josla» = fiksēts elements ar augstumu >= 30 px pie apakšmalas.
usage: python s_a326_no_bottom_bar.py <base-url>   (krīt pirms izmaiņas, iet pēc); ierīces: QA_DEVICES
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
CH = "arcana-procedure"
CH2 = "vigraha-tattva"
res = []

# the bottom bar / its buttons: by marker, by text, and by geometry (any fixed, visible, >= 30 px high sheet lying on the screen's bottom edge)
BAR = """() => {
  const vh = window.innerHeight;
  const marks = document.querySelectorAll('.reader-bar-bottom, [data-reader-step], .reader-history-btn, .reader-nav-row').length;
  const txt = [...document.querySelectorAll('button, a')].filter(e => {
    const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && /^(‹\\s*)?(Вернуться|Вперёд|Go back|Forward)(\\s*›)?$/.test(e.textContent.trim().replace(/\\s+/g, ' '));
  }).length;
  const sheets = [...document.querySelectorAll('body *')].filter(e => {
    if (e.closest('.reader-status')) return false;
    const cs = getComputedStyle(e); if (cs.position !== 'fixed' || cs.display === 'none' || cs.visibility === 'hidden') return false;
    const r = e.getBoundingClientRect();
    return r.height >= 30 && r.height < vh * 0.5 && r.width > 100 && r.bottom >= vh - 1 && r.top < vh - 1 && !/^(toast|hint)/.test(e.className || '');
  }).map(e => e.className.toString().slice(0, 40) + '@' + Math.round(e.getBoundingClientRect().top));
  return {marks, txt, sheets};
}"""
STATUS = """() => { const s = document.querySelector('.reader-status'); if (!s) return null;
  const r = s.getBoundingClientRect(); const cs = getComputedStyle(s);
  return {t: s.textContent.trim().replace(/\\s+/g, ' '), top: Math.round(r.top), bottom: Math.round(r.bottom), vh: innerHeight, vis: cs.visibility, disp: cs.display,
          tf: cs.transform, covered: (() => { const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return e ? e.className.toString().slice(0, 30) : null; })()}; }"""
# the open contents / search: the aside, its backdrop and its last list row against the screen's bottom
MENU = """() => {
  const m = document.querySelector('.mobile-menu[data-open]'); if (!m) return null;
  const vh = window.innerHeight;
  const a = m.querySelector('aside'); const bd = m.querySelector('.sidebar-backdrop');
  const sc = a.querySelector('.toc-scroll');
  const list = [...a.querySelectorAll('[data-result], .toc-scroll [data-toc-row]')].filter(e => e.getBoundingClientRect().height > 0);
  return {vh, aside: Math.round(a.getBoundingClientRect().bottom), asideTop: Math.round(a.getBoundingClientRect().top), backdrop: bd ? Math.round(bd.getBoundingClientRect().bottom) : null,
          rows: list.length, sc: !!sc};
}"""
LAST_ROW = """(sel) => {
  const m = document.querySelector('.mobile-menu[data-open]'); const vh = window.innerHeight;
  const rows = [...m.querySelectorAll(sel)].filter(e => e.getBoundingClientRect().height > 0);
  const last = rows[rows.length - 1]; if (!last) return null;
  let p = last.parentElement; while (p && p !== m) { const cs = getComputedStyle(p); if (/(auto|scroll)/.test(cs.overflowY) && p.scrollHeight > p.clientHeight) { p.scrollTop = p.scrollHeight; } p = p.parentElement; }
  last.scrollIntoView({block: 'end'});
  const r = last.getBoundingClientRect();
  const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  return {n: rows.length, top: Math.round(r.top), bottom: Math.round(r.bottom), vh, h: Math.round(r.height), hit: !!(hit && last.contains(hit)), hitCls: hit ? hit.className.toString().slice(0, 30) : null};
}"""
AA = """() => {
  const vh = window.innerHeight; const p = document.querySelector('.reader-panel'); if (!p) return null;
  const bd = document.querySelector('.reader-panel-backdrop');
  p.scrollTop = p.scrollHeight;
  const kids = [...p.querySelectorAll('button, [role=switch], input, label')].filter(e => e.getBoundingClientRect().height > 0);
  const last = kids[kids.length - 1]; const lr = last ? last.getBoundingClientRect() : null;
  const hit = lr ? document.elementFromPoint(lr.left + lr.width / 2, lr.top + lr.height / 2) : null;
  const pr = p.getBoundingClientRect();
  return {vh, panelTop: Math.round(pr.top), panelBottom: Math.round(pr.bottom), backdrop: bd ? Math.round(bd.getBoundingClientRect().bottom) : null,
          lastBottom: lr ? Math.round(lr.bottom) : null, lastTop: lr ? Math.round(lr.top) : null, lastHit: !!(hit && last.contains(hit)), kids: kids.length};
}"""


def chk(dev, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {'' if ok else json.dumps(info, ensure_ascii=False)[:800]}", flush=True)


def run_device(p, dev, eng, o):
    b = getattr(p, eng).launch()
    touch = bool(o.get("has_touch"))

    def fresh(path, layout="page", opts=None):
        ctx = b.new_context(service_workers="block", locale="ru-RU", **(opts or o))
        ctx.add_init_script(f"try{{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true');localStorage.setItem('ap.readerLayout','{layout}')}}catch(e){{}}")
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"{BASE}/{path}", wait_until="networkidle")
        pg.wait_for_timeout(900)
        return ctx, pg, errs

    def tap_mid(pg, wait=700):
        v = pg.viewport_size
        (pg.touchscreen.tap if touch else pg.mouse.click)(v["width"] // 2, v["height"] // 2)
        pg.wait_for_timeout(wait)

    def bars_out(pg):
        for _ in range(4):
            if pg.locator(".reader-chrome[data-shown]").count():
                return True
            tap_mid(pg, 600)
        return bool(pg.locator(".reader-chrome[data-shown]").count())

    def act(pg, name, wait=800):
        bars_out(pg)
        loc = pg.locator(f"[data-reader-action={name}]").first
        (loc.tap if touch else loc.click)()
        pg.wait_for_timeout(wait)

    def nobar(tag, pg):
        r = pg.evaluate(BAR)
        chk(dev, f"1 {tag}: apakšējās joslas un pogu «Вернуться»/«Вперёд» nav (atzīmes, teksts, fiksēta loksne pie apakšmalas)", r["marks"] == 0 and r["txt"] == 0 and not r["sheets"], r)

    try:
        # 1. cover, both layouts
        for layout, lname in (("page", "Страницы"), ("scroll", "Лента")):
            ctx, pg, errs = fresh(f"{LANG}/", layout)
            nobar(f"vāks, režīms «{lname}», josla paslēpta", pg)
            bars_out(pg)
            chk(dev, f"1 vāks, «{lname}»: augšējā josla pēc pieskāriena parādās", pg.locator(".reader-chrome[data-shown] .reader-bar-top").count() == 1)
            nobar(f"vāks, režīms «{lname}», joslas izbīdītas", pg)
            ctx.close()
        # 1. chapter, both layouts: hidden and shown; 2 the faint status row stays; 3 top bar + tap in the middle
        for layout, lname in (("page", "Страницы"), ("scroll", "Лента")):
            ctx, pg, errs = fresh(f"{LANG}/{CH}/", layout)
            nobar(f"nodaļa, «{lname}», joslas paslēptas", pg)
            st0 = pg.evaluate(STATUS)
            chk(dev, f"2 nodaļa, «{lname}»: statusa rinda «Глава N · %» redzama", st0 and "%" in st0["t"] and st0["bottom"] <= st0["vh"] + 1 and st0["top"] >= 0, st0)
            ok = bars_out(pg)
            chk(dev, f"3 nodaļa, «{lname}»: pieskāriens vidū izbīda augšējo joslu", ok and pg.locator(".reader-chrome[data-shown] .reader-bar-top").count() == 1)
            nobar(f"nodaļa, «{lname}», joslas izbīdītas", pg)
            st1 = pg.evaluate(STATUS)
            chk(dev, f"2 nodaļa, «{lname}»: kamēr augšējā josla izbīdīta, statusa rinda paliek redzama un nav apklāta", st1 and st1["bottom"] <= st1["vh"] + 1 and st1["tf"] in ("none", "matrix(1, 0, 0, 1, 0, 0)"), st1)
            tap_mid(pg, 800)
            chk(dev, f"3 nodaļa, «{lname}»: otrs pieskāriens vidū paslēpj augšējo joslu", pg.locator(".reader-chrome[data-shown]").count() == 0)
            chk(dev, f"3 nodaļa, «{lname}»: lapā nav kļūdu", not errs, errs[:3])
            ctx.close()

        # 1+2 contents open (both layouts), search, last row reachable
        for layout, lname in (("page", "Страницы"), ("scroll", "Лента")):
            ctx, pg, errs = fresh(f"{LANG}/{CH}/", layout)
            act(pg, "contents", 900)
            nobar(f"atvērts «Содержание», «{lname}»", pg)
            m = pg.evaluate(MENU)
            vh = pg.viewport_size["height"]
            chk(dev, f"2 «Содержание», «{lname}»: panelis un aptumšojums sniedzas līdz ekrāna apakšai (nav rezervētas atstarpes)", m and abs(m["aside"] - vh) <= 2 and m["backdrop"] is not None and abs(m["backdrop"] - vh) <= 2, m)
            lr = pg.evaluate(LAST_ROW, ".toc-scroll [data-toc-row]")
            chk(dev, f"2 «Содержание», «{lname}»: saraksta pēdējā rinda redzama un pieskarama (nav apklāta)", lr and lr["bottom"] <= lr["vh"] + 1 and lr["top"] >= 0 and lr["hit"] and lr["h"] >= 30, lr)
            if layout == "page":
                pg.locator(".mobile-menu[data-open] input[type=search]").first.fill("асана")
                pg.wait_for_timeout(900)
                nobar("meklēšana (atvērta, ar rezultātiem)", pg)
                m2 = pg.evaluate(MENU)
                lr2 = pg.evaluate(LAST_ROW, "[data-result]")
                chk(dev, "2 meklēšana: panelis līdz apakšai, pēdējais rezultāts redzams un pieskarams", m2 and abs(m2["aside"] - vh) <= 2 and lr2 and lr2["bottom"] <= lr2["vh"] + 1 and lr2["hit"], [m2, lr2])
            chk(dev, f"2 «Содержание», «{lname}»: lapā nav kļūdu", not errs, errs[:3])
            ctx.close()

        # 1+2 «Аа» open (both layouts)
        for layout, lname in (("page", "Страницы"), ("scroll", "Лента")):
            ctx, pg, errs = fresh(f"{LANG}/{CH}/", layout)
            act(pg, "aa", 900)
            nobar(f"atvērts «Аа», «{lname}»", pg)
            a = pg.evaluate(AA)
            vh = pg.viewport_size["height"]
            chk(dev, f"2 «Аа», «{lname}»: aptumšojums sniedzas līdz ekrāna apakšai", a and a["backdrop"] is not None and abs(a["backdrop"] - vh) <= 2, a)
            chk(dev, f"2 «Аа», «{lname}»: paneļa pēdējā rinda redzama un pieskarama", a and a["lastBottom"] is not None and a["lastBottom"] <= vh + 1 and a["lastTop"] >= 0 and a["lastHit"], a)
            ctx.close()

        # 3 the system «back» / «forward» still work (no bar buttons): chapter -> other chapter -> back -> forward
        ctx, pg, errs = fresh(f"{LANG}/{CH}/")
        pg.goto(f"{BASE}/{LANG}/{CH2}/", wait_until="networkidle")
        pg.wait_for_timeout(800)
        pg.go_back()
        pg.wait_for_timeout(1500)
        u1 = pg.evaluate("location.pathname")
        pg.go_forward()
        pg.wait_for_timeout(1500)
        u2 = pg.evaluate("location.pathname")
        chk(dev, "3 sistēmas «atpakaļ» un «uz priekšu» strādā (go_back → iepriekšējā nodaļa, go_forward → nākamā)", u1.rstrip("/").endswith(CH) and u2.rstrip("/").endswith(CH2), [u1, u2])
        ctx.close()

        # 3 the system «back» closes the open contents (as before), the reader stays on the chapter
        ctx, pg, errs = fresh(f"{LANG}/{CH}/")
        act(pg, "contents", 900)
        pg.go_back()
        pg.wait_for_timeout(1200)
        chk(dev, "3 sistēmas «atpakaļ» atvērtu «Содержание» aizver; lasītājs paliek nodaļā",
            pg.locator(".mobile-menu[data-open]").count() == 0 and pg.evaluate("location.pathname").rstrip("/").endswith(CH), pg.evaluate("location.pathname"))
        ctx.close()

        # low landscape screen (phones)
        if dev in ("pixel7", "iphone14"):
            v = o["viewport"]
            opts = dict(o)
            opts["viewport"] = {"width": v["height"], "height": v["width"]}
            ctx, pg, errs = fresh(f"{LANG}/{CH}/", "page", opts)
            nobar("zemais ainavas ekrāns, nodaļa", pg)
            act(pg, "contents", 900)
            nobar("zemais ainavas ekrāns, «Содержание»", pg)
            m = pg.evaluate(MENU)
            vh = opts["viewport"]["height"]
            chk(dev, "2 ainava: «Содержание» līdz ekrāna apakšai", m and abs(m["aside"] - vh) <= 2 and m["backdrop"] is not None and abs(m["backdrop"] - vh) <= 2, m)
            lr = pg.evaluate(LAST_ROW, ".toc-scroll [data-toc-row]")
            chk(dev, "2 ainava: saraksta pēdējā rinda redzama un pieskarama", lr and lr["bottom"] <= lr["vh"] + 1 and lr["top"] >= 0 and lr["hit"], lr)
            ctx.close()
            ctx, pg, errs = fresh(f"{LANG}/{CH}/", "page", opts)
            act(pg, "aa", 900)
            nobar("zemais ainavas ekrāns, «Аа»", pg)
            a = pg.evaluate(AA)
            chk(dev, "2 ainava: «Аа» — aptumšojums līdz apakšai, pēdējā rinda redzama un pieskarama",
                a and a["backdrop"] is not None and abs(a["backdrop"] - vh) <= 2 and a["lastBottom"] <= vh + 1 and a["lastHit"], a)
            ctx.close()
    except Exception as e:  # noqa: BLE001
        chk(dev, "izpilde", False, "ERR " + repr(e)[:600])
    b.close()


with sync_playwright() as p:
    for dev, eng, o in DEVICES:
        run_device(p, dev, eng, o)

print(f"\n{sum(res)}/{len(res)} passed")
sys.exit(0 if res and all(res) else 1)
