"""Reader v7.8 — КСВ Satkirti 07.10.2026 вечер (20:49–21:51), «Правила интерфейса книг.md» §11.
  1  «Показать весь пословный перевод» / «Показать все переводы» only in the «Аа» panel (and they work)
  2  the language menu only in the «Аа» panel
  3  «Содержание» = fixed part (title, search, «Обложка») + scrolling list
  4  every contents row (cover, chapter, group heading, chapter with subsections, subsection) reacts to a
     tap at the far left AND the far right of its highlight strip (one tap performs its action); v7.8.2: a
     subsection row spans the full panel width — tapped at x = panel left + 4 px
  5  a row opened near the bottom (one tap): its rows come into view / the row goes up as far as it can
  6  tilak list: a tap on the place, the mantra or the gap between them marks the row — the place AND the
     mantra get the band — and lights exactly that spot (rows 1–12); «tat prakṣālana-toyaṁ tu / vāsudevāya
     mūrdhani» and «oṁ vāsudevāya namaḥ» light the crown (Tilak-13); the crown on the picture marks the mantra
  7  short mantras (one line ≤ 6 words ending in namaḥ / svāhā / phaṭ — «oṁ … namaḥ», v7.8.2 also without a
     bīja: «idaṁ ācamanīyaṁ aiṁ gurave namaḥ») have no «пословно» — every page, RU and EN
  8  search: the found word is marked in every result (all its occurrences), and after opening a result
     it is marked in the text (CSS highlight) and in view; the next tap only clears it
  9  parampara: the oval without the rhombi (design 1), WebP shown with the PNG as fallback
 v7.8.1 (Codex review of v7.8):
 10  the search mark goes on every step away — Back, Forward, a Link (keyboard, no tap), a pushState URL change —
     and the first tap on the new place is not eaten by it
 11  without the CSS Custom Highlight API the found word is wrapped in a visible mark, removed by the next tap
 12  parampara offline (service worker): the WebP portraits load; WebP failing → the PNG is shown
 13  the keyboard (Tab) reaches the «Аа» switches and the language menu; Space toggles a switch
 14  the first tap opens every contents row type (chapter, subsection, chapter with subsections, group, cover)
 v7.8.3 (Codex review of e8d33aa..bb066eb):
 15  a waiting search mark is dropped by any step that does not lead to its place (never painted later); a painted
     mark goes on any path / #anchor change, also when the #anchor is removed; a same-URL state patch keeps it
 v7.8.4 (Codex review of v7.8.3):
 16  a result in the SAME section but another #subsection (reader at …/<section>/#B, the word only in #A) is
     marked after opening: the same-page jump's steps (state patch at #B, then #A) do not cancel the waiting mark
usage: python s26_ksv_0710_evening.py <base-url>   devices: QA_DEVICES"""
import json
import os
import sys
from urllib.parse import unquote, urljoin, urlsplit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from toc import Contents, marks_place, marks_chapter_top  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
L = "ru-iast"
DEVICES = qa.devices(["pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "desktop", "mac-safari"])
res = []

# pages with short mantras (lib/book.ts isShortMantra; qa.is_short_mantra)
SHORT_PAGES = ["daily-duties-brahma-muhurta", "offering-bhoga", "worship-sixteen-articles", "main-worship-sixteen-items",
               "arcana-sri-guru", "maha-abhiseka", "arcana-procedure"]
# JS mirror of isShortMantra
IS_SHORT = r"""(t) => { const s = (t || '').replace(/[⟦⟧]/g, '').trim().normalize('NFC'); if (!s || s.includes('\n')) return false;
  const w = s.split(/\s+/);
  return w.length >= 2 && w.length <= 6 && /(namaḥ|svāhā|phaṭ)[.!]?$/.test(s.normalize('NFC')); }"""


def chk(dev, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {'' if ok else info}", flush=True)


def run(p, dev, eng, o):
    b = getattr(p, eng).launch()
    c = b.new_context(locale="ru-RU", service_workers="block", **o)
    c.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1')}catch(e){}")
    pg = c.new_page()
    touch = o.get("has_touch", False)
    vw = o["viewport"]
    flow = Contents(pg, qa.TocMode("default"), touch)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))

    def tapxy(x, y, ms=350):
        (pg.touchscreen.tap if touch else pg.mouse.click)(x, y)
        pg.wait_for_timeout(ms)

    SETTLED = """() => [location.pathname + location.hash, window.__qaFetching || 0, !!document.querySelector('.mobile-menu[data-open] nav'),
      JSON.stringify([...document.querySelectorAll('.mobile-menu[data-open] aside [data-toc-lit], .mobile-menu[data-open] nav [aria-expanded=true]')]
        .map(e => e.dataset.tocRow || e.dataset.tocGroup || e.dataset.tocChapter)), history.length]"""

    def settled(before_url, moves, limit=6000):
        """Only waits (the checks judge what the tap did): until the URL is no longer before_url when the
        tap opens another page, then until no fetch is in flight and the state stays the same over 150 ms."""
        last, waited = None, 0
        while waited < limit:
            now = pg.evaluate(SETTLED)
            ok = (not moves or now[0] != before_url) and not now[1]
            if ok and now == last:
                return
            last = now if ok else None
            pg.wait_for_timeout(150); waited += 150

    def tap(sel_or_loc, ms=350):
        loc = pg.locator(sel_or_loc).first if isinstance(sel_or_loc, str) else sel_or_loc
        loc.scroll_into_view_if_needed()
        loc.tap() if touch else loc.click()
        pg.wait_for_timeout(ms)

    def goto(path, ms=700):
        pg.goto(f"{BASE}/{L}/{path}", wait_until="networkidle")
        pg.wait_for_timeout(ms)

    def bars():
        if pg.locator(".reader-chrome[data-shown]").count() == 0:
            tapxy(vw["width"] - 6, vw["height"] / 2, 500)

    def contents():
        for _ in range(3):
            if pg.locator(".mobile-menu[data-open]").count():
                return
            bars()
            try:
                tap("[data-reader-action=contents]", 800)
            except Exception:
                pass

    def home():
        # S 12621 (A309): «В начало» — the 1st tap folds the contents (panel stays), the 2nd closes it and opens the cover
        for _ in range(2):
            if not pg.locator(".mobile-menu[data-open]").count():
                break
            tap(".mobile-menu[data-open] [data-toc-cover]")

    def close_menu():
        if pg.locator(".mobile-menu[data-open]").count():
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(500)

    def aa():
        # Expanding all verses changes the continuous document's layout and
        # can close the panel on a chapter boundary. Reopen it to inspect the
        # persisted switch and perform the next switch action.
        if not pg.locator('.reader-panel').count():
            flow.bars()
            tap('[data-reader-action=aa]', 500)

    lit = lambda: pg.evaluate("() => [...document.querySelectorAll('.mobile-menu[data-open] aside [data-toc-lit]')].map(e => e.getAttribute('data-toc-row'))")

    # ---------- 1 + 2: switches and language only in «Аа» ----------
    goto("kartika-bhajans/")
    contents()
    m = pg.evaluate("""() => { const a = document.querySelector('.mobile-menu[data-open] aside');
        return {sw: a.querySelectorAll('[role=switch]').length, sel: a.querySelectorAll('select, [data-lang-trigger]').length,
                txt: /пословный перевод|все переводы/i.test(a.innerText)}; }""")
    chk(dev, "1/2 «Содержание»: no «Показать…» switches, no language menu", m["sw"] == 0 and m["sel"] == 0 and not m["txt"], str(m))
    close_menu()
    bars()
    tap("[data-reader-action=aa]", 500)
    a = pg.evaluate("""() => { const p = document.querySelector('.reader-panel'); if (!p) return null;
        return {wbw: !!p.querySelector('[data-reader-switch=wbw]'), tr: !!p.querySelector('[data-reader-switch=tr]'),
                sel: p.querySelectorAll('[data-lang-trigger]').length, txt: p.innerText}; }""")
    chk(dev, "1/2 «Аа»: both switches and the language menu", a and a["wbw"] and a["tr"] and a["sel"] == 1
        and "пословный" in a["txt"] and "переводы" in a["txt"], str(a)[:200])
    if a and a["wbw"]:
        n0 = pg.evaluate("document.querySelectorAll('.app-main .verse-wbw:not([hidden])').length")
        tap(".reader-panel [data-reader-switch=wbw]", 500)
        n1 = pg.evaluate("document.querySelectorAll('.app-main .verse-wbw:not([hidden])').length")
        aa()
        on = pg.get_attribute(".reader-panel [data-reader-switch=wbw]", "aria-checked")
        tap(".reader-panel [data-reader-switch=wbw]", 500)
        n2 = pg.evaluate("document.querySelectorAll('.app-main .verse-wbw:not([hidden])').length")
        chk(dev, "1 «Аа» switch «весь пословный перевод» opens / closes every word-by-word panel", n0 == 0 and n1 >= 20 and n2 == 0 and on == "true", (n0, n1, n2, on))
        aa()
        tap(".reader-panel [data-reader-switch=tr]", 500)
        t1 = pg.evaluate("document.querySelectorAll('.app-main .verse-panel:not(.verse-wbw):not([hidden])').length")
        aa()
        tap(".reader-panel [data-reader-switch=tr]", 500)
        t2 = pg.evaluate("document.querySelectorAll('.app-main .verse-panel:not(.verse-wbw):not([hidden])').length")
        chk(dev, "1 «Аа» switch «все переводы» opens / closes every translation", t1 >= 20 and t2 == 0, (t1, t2))
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(400)

    # ---------- 3: fixed part ----------
    # (22.10: the list may overflow only a little — iPad: «Заключение» +1 row = 11 px — so «scrolls» = scrollTop > 0;
    #  tehniskais slieksnis Lipikāra, nav S noteikums; was > 50)
    contents()
    f = pg.evaluate("""() => { const nav = document.querySelector('.mobile-menu[data-open] nav'); const sc = nav.querySelector('.toc-scroll');
        const cov = nav.closest('aside').querySelector('[data-toc-cover]'); const r0 = cov.getBoundingClientRect().top;
        const fits = sc.scrollHeight <= sc.clientHeight + 2; sc.scrollTop = sc.scrollHeight; const r1 = cov.getBoundingClientRect().top;
        const first = sc.querySelector('[data-toc-row]');
        return {fits, inScroll: sc.contains(cov), moved: Math.abs(r1 - r0), scrolled: sc.scrollTop,
                firstRow: first && first.textContent.trim(), coverTop: r1, scTop: sc.getBoundingClientRect().top}; }""")
    # A105 (23.10): the first row of the list is «Эпиграф» — the page right after the cover (S msg 6152, title msg 6241);
    # before A105 it was «Гуру-парампара». The rule itself (UI-11.3) is unchanged.
    chk(dev, "3 «Обложка» in the fixed part (does not scroll), list scrolls under it from «Эпиграф»",
        not f["inScroll"] and f["moved"] < 1 and (f["scrolled"] > 0 or f["fits"]) and f["firstRow"] == "Эпиграф" and f["coverTop"] < f["scTop"], str(f))
    pg.evaluate("document.querySelector('.mobile-menu[data-open] .toc-scroll').scrollTop = 0")

    # ---------- 4: full-width rows ----------
    home()          # opens the cover (S 12621: 1st tap folds, 2nd opens)
    contents()
    # open «Введение» and part I, and chapter 1's list (to have every row type)
    for sel in (".mobile-menu[data-open] [data-toc-toggle=introduction]", ".mobile-menu[data-open] [data-toc-toggle=temple-worship]",
                ".mobile-menu[data-open] button[data-toc-chapter=daily-duties-brahma-muhurta]"):
        for _ in range(3):
            if pg.locator(sel).count() and pg.get_attribute(sel, "aria-expanded") == "true":
                break
            if pg.locator(sel).count():
                tap(sel)
    rows = pg.evaluate("""() => [...document.querySelectorAll('.mobile-menu[data-open] aside [data-toc-row]')].map(e => e.getAttribute('data-toc-row'))""")
    kinds = {}
    for r in rows:
        k = r.split(":")[0]
        kinds.setdefault(k, []).append(r)
    sample = []
    for k, rs in kinds.items():
        sample += rs if k == "grp" else rs[:2] + rs[-1:]
    # Each edge tap starts from the same visible lists; Back restores them
    # after the action. The cover resets lists, so rebuild only for that row.
    sample = [r for r in sample if r != "cover"] + (["cover"] if "cover" in sample else [])

    def prepare_rows():
        contents()
        home()
        contents()
        for sel in (".mobile-menu[data-open] [data-toc-toggle=introduction]", ".mobile-menu[data-open] [data-toc-toggle=temple-worship]",
                    ".mobile-menu[data-open] button[data-toc-chapter=daily-duties-brahma-muhurta]"):
            if pg.get_attribute(sel, "aria-expanded") != "true":
                tap(sel)

    prepare_rows()
    fixture0 = flow.state()
    start_url = pg.url

    def restore_fixture():
        # A tap that EXPANDS a collapsed chapter's list also opens that chapter (so the url leaves start_url) - when the reload lost
        # that chapter from the session's open lists. Then the fixture is rebuilt once more from start_url: the open list already holds the
        # chapter (the tap wrote it), so the second pass needs no such tap. (s26 flake 17.11: v89, v99, V100b pre-push - 'fixture not restored')
        for _attempt in range(3):
            restore_fixture_once()
            if flow.state()['url'] == start_url:
                break

    def restore_fixture_once():
        pg.goto(start_url, wait_until='networkidle'); pg.wait_for_timeout(500)
        contents()
        # The reader's hand-made expanded / collapsed lists last for the session (sessionStorage, on origin/main too: Sidebar PARTS_STORE),
        # so after the reload they are brought to the fixture with real taps: collapse what is open and not in the fixture, expand what is missing
        for _ in range(4):
            cur = flow.state()['open']
            extra = [x for x in cur if x not in fixture0['open']]
            missing = [x for x in fixture0['open'] if x not in cur]
            if not extra and not missing:
                break
            for x in extra + missing:
                sel = (f".mobile-menu[data-open] [data-toc-toggle={x}]" if pg.locator(f".mobile-menu[data-open] [data-toc-toggle={x}]").count()
                       else f".mobile-menu[data-open] button[data-toc-chapter={x}]")
                if pg.locator(sel).count():
                    tap(sel)

    def need(r, aw):
        # A325 (S 12933/12952): «В начало» is in the top row, its touch area runs from the left edge to the end of the word («Свернуть» has the
        # rest of the row); the other rows keep the full-strip thresholds.   # tehniskais slieksnis Lipikāra, nav S noteikums: cover >= 64 px
        return 64 if r == "cover" else aw * (0.95 if r.startswith("sub:") else 0.6)

    bad = []
    for r in sample:
        for side in ("right", "left"):
            if r == 'cover':
                prepare_rows()
            # A tap that a loaded WebKit drops (the row was scrolled under the finger a frame earlier) shows as «nothing happened» (s26 iphone14
            # 17.11, sub-row right edge, state unchanged): the row is measured and tapped once more from a rebuilt fixture - a dead edge fails
            # both times, so the check keeps its strength   # tehniskais slieksnis Lipikāra, nav S noteikums
            for attempt in (0, 1):
                q = pg.evaluate("""async ([r, side]) => {
                    const el = [...document.querySelectorAll('.mobile-menu[data-open] aside [data-toc-row]')].find(e => e.getAttribute('data-toc-row') === r);
                    if (!el) return null;
                    const list = document.querySelector('.mobile-menu[data-open] .toc-scroll');
                    const aside = document.querySelector('.mobile-menu[data-open] aside');
                    const frame = () => new Promise(resolve => requestAnimationFrame(resolve));
                    for (let i = 0; i < 15; i++) {
                        el.scrollIntoView({block: 'center', behavior: 'instant'}); await frame();
                        const b = el.getBoundingClientRect(), a = aside.getBoundingClientRect();
                        // WebKit's overlay scrollbar catches taps without taking
                        // layout width. Use s35's clearance, then tap near the
                        // usable right edge. Keep the row width checks unchanged.
                        const right = list ? list.getBoundingClientRect().right - Math.max(16, list.offsetWidth - list.clientWidth) : a.right;
                        const x = side === 'right' ? Math.min(b.right, a.right, right) - 6 : (r.startsWith('sub:') ? a.left + 4 : b.left + 4);
                        const y = b.top + b.height / 2;
                        if (el.contains(document.elementFromPoint(x, y)))
                            return {x, y, w: b.width, aw: a.width, exp: el.getAttribute('aria-expanded'), href: el.getAttribute('href')};
                    }
                    return null;
                }""", [r, side])
                if not q:
                    break
                before = flow.state()
                tapxy(q["x"], q["y"], 300)
                # Wait for the tap's action to finish - a STATE, not 300 ms (as s35, 15.10): chapter by chapter
                # (Vraja PR 2) a row may open another page, which WebKit under load shows later than 300 ms.
                if q['exp'] is None:
                    goal = urlsplit(urljoin(pg.url, q['href']))
                    moves = unquote(goal.path) + ('#' + unquote(goal.fragment) if goal.fragment else '') != unquote(before['url'])
                else:
                    moves = q['exp'] == 'false' and r.startswith('sec:') and not before['url'].endswith('/' + r[4:] + '/')
                settled(before['url'], moves)
                after = flow.state()
                if q['exp'] is None:
                    want = urlsplit(urljoin(pg.url, q['href']))
                    target = unquote(want.path) + ('#' + unquote(want.fragment) if want.fragment else '')
                    if r == 'cover':
                        # S 12621 (A309): the 1st tap on «В начало» folds everything, the panel stays, only it is lit; the 2nd opens the cover
                        reacted = after['menu'] and after['open'] == [] and after['lit'] == ['cover'] and after['url'] == before['url']
                        if reacted:
                            tapxy(q["x"], q["y"], 300)
                            settled(before['url'], moves)
                            after = flow.state()
                            reacted = not after['menu'] and unquote(after['url']) == target
                    else:
                        reacted = not after['menu'] and unquote(after['url']) == target
                else:
                    row = flow.row(r)
                    reacted = after['menu'] and row.get_attribute('aria-expanded') != q['exp'] and marks_place(after)
                    if r.startswith('grp:'):
                        reacted = reacted and after['url'] == before['url']
                        # An unrelated group never moves the mark. A hidden current
                        # branch raises it to the nearest visible ancestor.
                        if before['lit'] != [r] and after['lit'] != [r]:
                            reacted = reacted and after['lit'] == before['lit']
                    elif q['exp'] == 'false':
                        chapter = r[4:]
                        reacted = reacted and after['url'].endswith('/' + chapter + '/') and marks_chapter_top(pg, after, chapter)
                        reacted = reacted and abs(pg.evaluate(qa.READING_POSITION_JS)['top']) < 2
                    else:
                        reacted = reacted and after['url'] == before['url']
                        if before['lit'] == [r]:
                            reacted = reacted and after['lit'] == [r]
                if reacted and q["w"] >= need(r, q["aw"]):
                    break
                if attempt == 0:
                    prepare_rows() if r == "cover" else restore_fixture()
            if not q:
                bad.append((r, side, "row not under the edge tap point"))
                continue
            # Keep the original full-panel width thresholds at both edges.
            if not reacted or q["w"] < need(r, q["aw"]):
                bad.append((r, side, after, round(q["w"]), round(q["aw"])))
            if r != 'cover':
                # V89: Vraja msg 7859/7903 Nr.3 A - the fixture is no longer restored with Back (expanding / collapsing writes no history
                # entry, so the number of Back steps depends on the row): it is rebuilt the same way for every row, independent of the history
                restore_fixture()
                restored = flow.state()
                if any(restored[k] != fixture0[k] for k in ['url', 'menu', 'open']) or not marks_place(restored):
                    bad.append((r, side, 'fixture not restored', {k: (fixture0[k], restored[k]) for k in ['url', 'menu', 'open', 'lit'] if restored[k] != fixture0[k]}, 'marks_place', marks_place(restored), restored['lit']))
    chk(dev, f"4 every row type reacts over its full strip, left and right edge ({len(sample)} rows: {', '.join(sorted(kinds))})",
        not bad and {"cover", "grp", "sec", "sub"} <= set(kinds), str(bad[:4]))
    # (no Escape before the next goto: its history.go(-n) would land after the new page loaded)

    # ---------- 5: auto-scroll on opening near the bottom ----------
    goto("introduction/", 300)     # (a goto to the URL shown is a reload: it keeps that menu step)
    goto("kartika-bhajans/")
    contents()
    home()
    contents()
    REVEAL = """(sel) => { const sc = document.querySelector('.mobile-menu[data-open] .toc-scroll'); const row = document.querySelector(sel);
        const li = row.closest('li'); const n = sc.getBoundingClientRect(), g = li.getBoundingClientRect(), r = row.getBoundingClientRect();
        return {allIn: g.bottom <= n.bottom + 1, rowTop: Math.round(r.top - n.top), atEnd: sc.scrollTop + sc.clientHeight >= sc.scrollHeight - 2,
                kids: li.querySelectorAll('ul [data-toc-row]').length}; }"""
    # A121 (26.10): the last part of the list is «Арати» (the ārati chapters moved out of «Праздники и обеты»)
    for name, sel in (("part V «Арати»", ".mobile-menu[data-open] [data-toc-toggle=arati]"),
                      ("chapter «Картика»", ".mobile-menu[data-open] button[data-toc-chapter=kartika-bhajans]")):
        loc = pg.locator(sel)
        if not loc.count():
            chk(dev, f"5 {name}: row present", False, (sel, pg.url, pg.locator(".mobile-menu[data-open]").count(),
                pg.evaluate("() => [...document.querySelectorAll('.mobile-menu[data-open] [data-toc-row]')].map(e => e.getAttribute('data-toc-row')).join(' ')")))
            continue
        if loc.get_attribute("aria-expanded") == "true":
            tap(loc)
        # bring the row to the bottom of the list's view, then open it
        pg.evaluate("""(sel) => { const sc = document.querySelector('.mobile-menu[data-open] .toc-scroll'); const row = document.querySelector(sel);
            sc.scrollTop += row.getBoundingClientRect().bottom - sc.getBoundingClientRect().bottom + 4; }""", sel)
        pg.wait_for_timeout(200)
        bb = loc.bounding_box()
        tapxy(bb["x"] + 30, bb["y"] + bb["height"] / 2, 300)
        pg.wait_for_timeout(600)
        st = pg.evaluate(REVEAL, sel)
        chk(dev, f"5 {name} opened at the bottom → its rows in view (or the row at the top / list at its end)",
            st["kids"] > 0 and (st["allIn"] or st["rowTop"] <= 2) and st["rowTop"] >= -1, str(st))

    # ---------- 6: tilak rows + crown ----------
    # (no #anchor: the anchor keeper would pull the page back to the heading for 4 s after load)
    goto("daily-duties-brahma-muhurta/", 1500)
    STATE = """() => { const rows = [...document.querySelectorAll('[data-reader-current] .hs-row')];
        const act = rows.filter(r => r.hasAttribute('data-active')).map(r => r.getAttribute('data-hs-nums'));
        const masks = [...document.querySelectorAll('[data-reader-current] .hs-figure mask image')].map(x => x.getAttribute('href').split('/').slice(-2).join('/'));
        return {act, masks, bars: document.documentElement.hasAttribute('data-reader-bars')}; }"""
    BAND = """(n) => { const r = document.querySelector('[data-reader-current] .hs-row[data-hs-nums="' + n + '"]:not(span)'); if (!r) return null;
        const cells = [...r.children]; const place = cells[1], mantra = cells[2].querySelector('.hs-text');
        const bg = (e) => { if (!e) return null;
          const c = getComputedStyle(e).backgroundColor;
          return c === 'rgba(0, 0, 0, 0)' || c === 'transparent' ? getComputedStyle(r).backgroundColor : c; };
        return {place: bg(place), mantra: bg(mantra), num: bg(cells[0])}; }"""
    POINTS = """(n) => { const r = document.querySelector('[data-reader-current] .hs-row[data-hs-nums="' + n + '"]:not(span)'); r.scrollIntoView({block: 'center'});
        const cells = [...r.children]; const lab = cells[1], man = cells[2].querySelector('.hs-text');
        const range = document.createRange(); range.selectNodeContents(lab); const lr = range.getClientRects(); const last = lr[lr.length - 1];
        const mr = man.getClientRects()[0];
        const stacked = mr.top >= last.bottom;
        const gap = stacked
          ? {x: (Math.max(last.left, mr.left) + Math.min(last.right, mr.right)) / 2, y: (last.bottom + mr.top) / 2, w: mr.top - last.bottom}
          : {x: (last.right + mr.left) / 2, y: mr.top + mr.height / 2, w: mr.left - last.right};
        return {label: {x: last.left + Math.min(10, last.width / 2), y: last.top + last.height / 2},
                mantra: {x: mr.left + mr.width / 2, y: mr.top + mr.height / 2},
                gap}; }"""
    bad = []
    banded = 0
    # V17 (Vraja Lila msg 5645): at the chapter's start the bars are out — reading mode first (a tap on the page)
    if pg.evaluate(STATE)["bars"]:
        tapxy(vw["width"] - 6, vw["height"] / 2, 450)
    for n in range(1, 13):
        for where in ("label", "mantra", "gap"):
            pts = pg.evaluate(POINTS, str(n))
            pg.wait_for_timeout(150)
            pts = pg.evaluate(POINTS, str(n))
            if where == "gap" and pts["gap"]["w"] < 8:
                bad.append((n, "no gap between place and mantra", pts["gap"]["w"]))
                continue
            p_ = pts[where]
            tapxy(p_["x"], p_["y"], 450)
            st = pg.evaluate(STATE)
            band = pg.evaluate(BAND, str(n))
            ok_band = band and all(v and v not in ("rgba(0, 0, 0, 0)", "transparent") for v in band.values())
            if ok_band:
                banded += 1
            if st["act"] != [str(n)] or st["masks"] != [f"tilak/{n:02d}.png"] or st["bars"] or not ok_band:
                bad.append((n, where, st, band))
            tapxy(p_["x"], p_["y"], 350)           # the same row again: off
            if pg.evaluate(STATE)["act"]:
                bad.append((n, where, "2nd tap did not clear"))
                pg.keyboard.press("Escape")
    chk(dev, "6 tilak rows 1–12: place / mantra / gap → this row (place AND mantra banded) + exactly its spot", not bad and banded == 36, str(bad[:3]))
    # right of the mantra: page (UI §1)
    q = pg.evaluate("""() => { const r = document.querySelector('[data-reader-current] .hs-row[data-hs-nums="1"]:not(span)'); r.scrollIntoView({block: 'center'});
        const m = r.children[2].querySelector('.hs-text').getClientRects()[0]; const rr = r.getBoundingClientRect();
        return {x: Math.min(m.right + 40, rr.right - 4), y: m.top + m.height / 2, room: rr.right - m.right}; }""")
    if q["room"] > 30:
        tapxy(q["x"], q["y"], 400)
        chk(dev, "6 right of the mantra stays page (no row marked)", pg.evaluate(STATE)["act"] == [], str(pg.evaluate(STATE)))
        if pg.evaluate(STATE)["bars"]:
            tapxy(q["x"], q["y"], 400)
    # crown: the verse lines and the inline mantra
    crown = []
    for label, js in (("verse «tat prakṣālana-toyaṁ tu»", "span.hs-row[data-hs-nums='13'] .hs-text"),
                      ("verse «vāsudevāya mūrdhani»", "span.hs-row[data-hs-nums='13'] .hs-text:last-of-type"),
                      ("«oṁ vāsudevāya namaḥ»", "p span.hs-row[data-hs-nums='13'] .hs-text")):
        el = qa.reading_locator(pg, js)
        txt = el.first.inner_text() if el.count() else ""
        if not el.count():
            crown.append((label, "missing"))
            continue
        tap(el.first, 500)
        st = pg.evaluate(STATE)
        bg = el.first.evaluate("""e => { const c = getComputedStyle(e).backgroundColor;
          return c === 'rgba(0, 0, 0, 0)' || c === 'transparent' ? getComputedStyle(e.closest('.hs-row')).backgroundColor : c; }""")
        if st["masks"] != ["tilak/13.png"] or st["act"] != ["13"] or bg in ("rgba(0, 0, 0, 0)", "transparent"):
            crown.append((label, txt, st, bg))
        tap(el.first, 350)
    chk(dev, "6 crown: «tat prakṣālana-toyaṁ tu / vāsudevāya mūrdhani» and «oṁ vāsudevāya namaḥ» → marked + the crown (Tilak-13)", not crown, str(crown[:3]))
    # the crown on the picture → the mantra «oṁ vāsudevāya namaḥ» marked (the instruction under the picture)
    pg.evaluate("() => document.querySelector('[data-reader-current] .hs-figure').scrollIntoView({block: 'center'})")
    pg.wait_for_timeout(400)
    pt = pg.evaluate("""() => { const g = [...document.querySelectorAll('[data-reader-current] .hs-figure .hs-hit')].find(x => x.getAttribute('aria-label') === '13');
        const r = g.querySelector('ellipse').getBoundingClientRect(); return {x: r.left + r.width / 2, y: r.top + r.height / 2}; }""")
    tapxy(pt["x"], pt["y"], 1200)
    st = pg.evaluate("""() => { const a = [...document.querySelectorAll('[data-reader-current] .hs-row[data-active]')];
        return {n: a.length, txt: a.map(r => r.textContent.trim()), inView: a.every(r => { const b = r.getBoundingClientRect(); return b.top >= 0 && b.bottom <= innerHeight; }),
                masks: [...document.querySelectorAll('[data-reader-current] .hs-figure mask image')].map(x => x.getAttribute('href').split('/').slice(-2).join('/'))}; }""")
    chk(dev, "6 crown on the picture → «oṁ vāsudevāya namaḥ» marked, in view", st["n"] == 1 and "vāsudevāya namaḥ" in st["txt"][0]
        and st["inView"] and "tilak/13.png" in st["masks"], str(st))

    # ---------- 7: short mantras without «пословно» (RU and EN) ----------
    if dev in ("pixel7", "iphone14", "desktop"):
        bad = []
        n_short = n_long = 0
        for lang in ("ru-iast", "en"):
            for sid in SHORT_PAGES:
                prefix = '' if lang == 'en' else '/' + lang
                pg.goto(f"{BASE}{prefix}/{sid}/", wait_until="domcontentloaded")
                qa.wait_for_book_chapter(pg, sid)
                pg.wait_for_timeout(300)
                r = pg.evaluate("""(isShort) => { isShort = eval(isShort); const out = {bad: [], short: 0, long: 0};
                    for (const chip of document.querySelectorAll('[data-reader-current] .verse-chip')) {
                      const panel = document.getElementById(chip.getAttribute('aria-controls'));
                      if (!panel || !panel.classList.contains('verse-wbw')) continue;
                      let text;
                      const mc = chip.closest('.mantra-chips');
                      if (mc) text = [...mc.parentElement.childNodes].filter(n => n !== mc && !(n.classList && n.classList.contains('verse-panel'))).map(n => n.textContent).join('');
                      else { const v = chip.closest('.verse-chips').parentElement; const sk = v && v.querySelector('.sanskrit'); text = sk ? sk.innerText : ''; }
                      if (isShort(text)) out.bad.push(text.trim().slice(0, 40)); else out.long++;
                    }
                    // short mantras shown (verses and table mantras)
                    for (const e of document.querySelectorAll('[data-reader-current] .sanskrit, [data-reader-current] .sa-inline')) if (isShort(e.innerText)) out.short++;
                    return out; }""", IS_SHORT)
                n_short += r["short"]
                n_long += r["long"]
                bad += [f"{lang}/{sid}: {t}" for t in r["bad"]]
        chk(dev, f"7 short mantras have no «пословно» (RU+EN, {len(SHORT_PAGES)} chapters; {n_short} short shown, {n_long} other «пословно» kept)",
            not bad and n_short >= 60 and n_long >= 20, str(bad[:4]))
        # v7.8.2: one-line mantras without a bīja («idaṁ ācamanīyaṁ aiṁ gurave namaḥ», ch.5 «Арчана Шри Гуру», 16 of
        # them) — no «пословно», the «перевод» chip stays
        goto("arcana-sri-guru/")
        g = pg.evaluate("""() => { const out = {n: 0, wbw: 0, tr: 0};
            for (const sk of document.querySelectorAll('[data-reader-current] .sanskrit')) {
              const t = sk.innerText.trim().normalize('NFC');
              if (!/^(idaṁ|etat|eṣa) .*gurave namaḥ$/.test(t)) continue;
              const chips = sk.parentElement.querySelector(':scope > .verse-chips');
              out.n++; if (chips && /пословно/.test(chips.textContent)) out.wbw++; if (chips && /перевод/.test(chips.textContent)) out.tr++; }
            return out; }""")
        chk(dev, f"7b «Арчана Шри Гуру»: one-line «… aiṁ gurave namaḥ» mantras without «пословно», «перевод» kept ({g})",
            g["n"] >= 16 and g["wbw"] == 0 and g["tr"] == g["n"], str(g))

    # ---------- 8: search marks ----------
    goto("")
    bars()
    tap("[data-reader-action=search]", 1200)
    pg.keyboard.type("Jayati")
    try:
        pg.wait_for_function("() => document.querySelectorAll('.mobile-menu[data-open] [data-result]').length > 0", timeout=15000)
    except Exception:
        pass
    pg.wait_for_timeout(400)
    r = pg.evaluate("""() => { const rs = [...document.querySelectorAll('.mobile-menu[data-open] [data-result]')];
        const per = rs.map(a => { const t = a.innerText.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
            const occ = (t.match(/jayati/g) || []).length; const marks = [...a.querySelectorAll('mark.search-mark')];
            return {occ, marks: marks.length, ok: marks.every(m => m.textContent.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '') === 'jayati'),
                    bg: marks[0] ? getComputedStyle(marks[0]).backgroundColor : null}; });
        return {n: rs.length, per}; }""")
    okm = r["n"] > 0 and all(x["marks"] == x["occ"] and x["occ"] > 0 and x["ok"] for x in r["per"])
    bg = r["per"][0]["bg"] if r["per"] else None
    alpha = float(bg.split(",")[3].strip(" )")) if bg and bg.count(",") == 3 else 1.0
    chk(dev, f"8 results: every occurrence of «Jayati» marked ({r['n']} results), clearly visible band", okm and bg and alpha >= 0.4, str(r)[:300])
    tap(".mobile-menu[data-open] [data-result]", 300)
    try:
        pg.wait_for_function("() => document.documentElement.hasAttribute('data-search-hl')", timeout=10000)
    except Exception:
        pass
    pg.wait_for_timeout(800)
    h = pg.evaluate("""() => { const hl = window.CSS && CSS.highlights && CSS.highlights.get('search-hit');
        if (!hl) return {on: document.documentElement.hasAttribute('data-search-hl'), api: !!(window.CSS && CSS.highlights)};
        const r = [...hl][0]; const b = r.getBoundingClientRect();
        return {on: document.documentElement.hasAttribute('data-search-hl'), api: true, text: r.toString(), inView: b.top >= 0 && b.bottom <= innerHeight && b.height > 0}; }""")
    chk(dev, "8 opened result: «jayati» marked in the text, in view", h.get("on") and h.get("api") and (h.get("text") or "").lower() == "jayati" and h.get("inView"), str(h))
    tapxy(vw["width"] - 6, vw["height"] / 2, 500)
    after = pg.evaluate("() => ({on: document.documentElement.hasAttribute('data-search-hl'), bars: document.documentElement.hasAttribute('data-reader-bars')})")
    chk(dev, "8 next tap only clears the mark (menu stays hidden)", not after["on"] and not after["bars"], str(after))

    # ---------- 9: parampara oval without rhombi, WebP ----------
    goto("parampara/", 1200)
    qa.load_portraits(pg)       # 19.10.2026: portraits 2–9 load lazily, as the reader reaches them
    pp = pg.evaluate("""() => [...document.querySelectorAll('.portrait-page img')].map(i => ({src: i.currentSrc.split('/').pop(), ok: i.complete && i.naturalWidth > 0,
        pic: !!i.closest('picture.portrait-picture')}))""")
    chk(dev, "9 parampara: 9 portraits shown from WebP (PNG fallback in <picture>)",
        len(pp) == 9 and all(x["ok"] and x["pic"] and x["src"].endswith(".webp") for x in pp), str(pp[:3]))
    tap_ = pg.evaluate("() => { const i = document.querySelector('.portrait-page img'); i.scrollIntoView({block: 'center'}); const b = i.getBoundingClientRect(); return {x: b.left + b.width / 2, y: b.top + b.height / 2}; }")
    pg.wait_for_timeout(500)         # a tap right after a scroll only stops the page (ReaderChrome)
    b0 = pg.evaluate("document.documentElement.hasAttribute('data-reader-bars')")
    tapxy(tap_["x"], tap_["y"], 500)
    b1 = pg.evaluate("document.documentElement.hasAttribute('data-reader-bars')")
    chk(dev, "9 a tap on the portrait still toggles the menu (§10)", b0 != b1, (b0, b1))

    # WebKit reports a link prefetch cut off by the test's own goto() / reload as «… due to access control checks» (same-origin page URL;
    # the test's doing, not the reader's — as in s071/s07/s22, A65 gate 10.10)
    host = BASE.split('//', 1)[-1].split('/', 1)[0]
    errs = [e for e in errs if not (e.rstrip().endswith('due to access control checks.') and host in e)]
    chk(dev, "no page errors", not errs, str(errs[:3]))
    b.close()


HL_STATE = """() => ({hl: document.documentElement.hasAttribute('data-search-hl'),
    own: document.documentElement.hasAttribute('data-search-hl-own'),
    fb: document.querySelectorAll('.search-hit-fb').length,
    api: !!(window.CSS && CSS.highlights && CSS.highlights.get && CSS.highlights.get('search-hit')),
    bars: document.documentElement.hasAttribute('data-reader-bars')})"""
NO_HL_API = """try { Object.defineProperty(window.CSS, 'highlights', {value: undefined, configurable: true}); } catch (e) {}
try { delete window.Highlight; } catch (e) {} try { window.Highlight = undefined; } catch (e) {}"""
PORTRAITS = """() => [...document.querySelectorAll('.portrait-page img')].map(i => ({src: (i.currentSrc || i.src).split('/').pop(),
    ok: i.complete && i.naturalWidth > 0}))"""


def run_v781(p, dev, eng, o):
    """Reader v7.8.1 (Codex review of v7.8): search mark cleanup on every kind of step away + fallback without
    the Highlight API, offline WebP portraits, PNG fallback when WebP fails, keyboard into «Аа», first tap of
    every contents row type."""
    touch = o.get("has_touch", False)
    vw = o["viewport"]
    b = getattr(p, eng).launch()

    def ctx(init=None, sw="block"):
        c = b.new_context(locale="ru-RU", service_workers=sw, **o)
        c.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1')}catch(e){}")
        if init:
            c.add_init_script(init)
        return c

    def helpers(pg):
        def tapxy(x, y, ms=350):
            (pg.touchscreen.tap if touch else pg.mouse.click)(x, y)
            pg.wait_for_timeout(ms)

        def tap(sel, ms=350):
            loc = pg.locator(sel).first if isinstance(sel, str) else sel
            loc.scroll_into_view_if_needed()
            loc.tap() if touch else loc.click()
            pg.wait_for_timeout(ms)

        def bars():
            if pg.locator(".reader-chrome[data-shown]").count() == 0:
                tapxy(vw["width"] - 6, vw["height"] / 2, 500)
        return tapxy, tap, bars

    def open_result(pg, tap, bars, q="Jayati", mark=True):
        bars()
        tap("[data-reader-action=search]", 1200)
        pg.keyboard.type(q)
        pg.wait_for_function("() => document.querySelectorAll('.mobile-menu[data-open] [data-result]').length > 0", timeout=15000)
        pg.wait_for_timeout(400)
        u0 = pg.url
        tap(".mobile-menu[data-open] [data-result]", 300)
        if not mark:  # the page only (the word may not be paintable): wait for the URL, not for the mark
            try:
                pg.wait_for_url(lambda u: u.split("#")[0] != u0.split("#")[0], timeout=6000)
            except Exception:
                pass
            pg.wait_for_timeout(500)
            return
        try:
            pg.wait_for_function("() => document.documentElement.hasAttribute('data-search-hl')", timeout=10000)
        except Exception:
            pass
        pg.wait_for_timeout(800)

    def first_tap_toggles_bars(pg, tapxy):
        pg.wait_for_timeout(600)
        b0 = pg.evaluate("document.documentElement.hasAttribute('data-reader-bars')")
        tapxy(vw["width"] - 6, vw["height"] / 2, 500)
        b1 = pg.evaluate("document.documentElement.hasAttribute('data-reader-bars')")
        return b0 != b1, (b0, b1)

    def clean(s):
        return not s["hl"] and not s["own"] and s["fb"] == 0 and not s["api"]

    # ---------- 10: search mark cleared by Back, Forward and a forward step (Link) ----------
    if dev in ("pixel7", "iphone14", "desktop", "mac-safari"):
        c = ctx()
        pg = c.new_page()
        tapxy, tap, bars = helpers(pg)
        pg.goto(f"{BASE}/{L}/", wait_until="networkidle")
        pg.wait_for_timeout(600)
        open_result(pg, tap, bars)
        on = pg.evaluate(HL_STATE)
        res_url = pg.url
        chk(dev, "10 (setup) result opened with the word marked", on["hl"], str(on))
        # V88 (Vraja Lila msg 7791/7792): the next-chapter control (card «След. глава ›») is removed - there is no forward chapter step to make
        chk(dev, "10 V88 no next-chapter control on the result page", pg.locator("[data-reader-nav], .chapter-end-card").count() == 0, pg.url)
        # router.push-like step: a pushState to another chapter's URL from the marked page
        pg.goto(f"{BASE}/{L}/", wait_until="networkidle")
        pg.wait_for_timeout(500)
        open_result(pg, tap, bars)
        if pg.evaluate(HL_STATE)["hl"]:
            pg.evaluate("() => { history.pushState(history.state, '', location.pathname + '#qa-v781-elsewhere'); }")
            pg.wait_for_timeout(400)
            st = pg.evaluate(HL_STATE)
            chk(dev, "10 URL change by pushState (hash to elsewhere) → mark and scroll ownership gone", clean(st), str(st))
            pg.go_back()
            pg.wait_for_timeout(500)
        # Back: mark gone; the first tap there is not eaten
        pg.goto(f"{BASE}/{L}/kartika-bhajans/", wait_until="networkidle")
        pg.wait_for_timeout(500)
        open_result(pg, tap, bars)
        on = pg.evaluate(HL_STATE)["hl"]
        pg.go_back()
        pg.wait_for_timeout(1200)
        st = pg.evaluate(HL_STATE)
        chk(dev, "10 Back from the marked result → no mark", on and clean(st), (on, st))
        # step back until the page (out of the menu), then Forward to the result page
        for _ in range(3):
            if not pg.locator(".mobile-menu[data-open]").count():
                break
            pg.go_back()
            pg.wait_for_timeout(700)
        pg.go_forward()
        pg.wait_for_timeout(1200)
        st = pg.evaluate(HL_STATE)
        chk(dev, "10 Forward → no stale mark", clean(st), str(st))
        if not pg.locator(".mobile-menu[data-open]").count():
            ok, info = first_tap_toggles_bars(pg, tapxy)
            chk(dev, "10 after Back / Forward: the first tap is not eaten", ok, info)
        c.close()

    # ---------- 15 (v7.8.3, Codex review): any route change cancels a waiting mark; a painted mark goes on any
    # path / #anchor change, also #anchor → none ----------
    if dev in ("pixel7", "iphone14", "desktop", "mac-safari"):
        c = ctx()
        pg = c.new_page()
        tapxy, tap, bars = helpers(pg)
        # a) painted mark: #anchor removed by replaceState / pushState → gone; a same-URL state patch keeps it
        pg.goto(f"{BASE}/{L}/", wait_until="networkidle")
        pg.wait_for_timeout(500)
        open_result(pg, tap, bars)
        on = pg.evaluate(HL_STATE)["hl"]
        has_hash = "#" in pg.url
        chk(dev, "15 (setup) result opened with the word marked and a #anchor in the URL", on and has_hash, (on, pg.url[-50:]))
        if on:
            pg.evaluate("() => history.replaceState({...(history.state || {}), qaPatch: 1}, '')")
            pg.wait_for_timeout(200)
            chk(dev, "15 same-URL history state patch → mark stays", pg.evaluate(HL_STATE)["hl"])
        if on and has_hash:
            pg.evaluate("() => history.replaceState(history.state, '', location.pathname)")
            pg.wait_for_timeout(300)
            st = pg.evaluate(HL_STATE)
            chk(dev, "15 replaceState #anchor → none (same page) → mark and scroll ownership gone", clean(st), str(st))
        pg.goto(f"{BASE}/{L}/", wait_until="networkidle")
        pg.wait_for_timeout(500)
        open_result(pg, tap, bars)
        if pg.evaluate(HL_STATE)["hl"] and "#" in pg.url:
            pg.evaluate("() => history.pushState(history.state, '', location.pathname)")
            pg.wait_for_timeout(300)
            st = pg.evaluate(HL_STATE)
            chk(dev, "15 pushState #anchor → none → mark gone", clean(st), str(st))
        # b) waiting mark (the word not shown yet) + an unrelated forward step → never painted later on returning
        pg.goto(f"{BASE}/{L}/", wait_until="networkidle")
        pg.wait_for_timeout(500)
        pg.evaluate("""() => { const s = document.createElement('style'); s.id = 'qa-hide-article';
            s.textContent = '.app-main article { display: none !important; }'; document.head.appendChild(s); }""")
        open_result(pg, tap, bars, mark=False)
        target = pg.url
        st0 = pg.evaluate(HL_STATE)
        moved = target.split("#")[0].rstrip("/") != f"{BASE}/{L}".rstrip("/")
        pg.evaluate("() => history.pushState(history.state, '', location.pathname.replace(/[^/]+\\/?$/, '') + 'qa-v783-elsewhere/')")
        pg.wait_for_timeout(300)
        pg.evaluate("(u) => history.pushState(history.state, '', u)", target)
        pg.evaluate("() => document.getElementById('qa-hide-article')?.remove()")
        pg.wait_for_timeout(1500)
        st = pg.evaluate(HL_STATE)
        chk(dev, "15 a waiting mark is dropped by an unrelated step (not painted when the place shows again)",
            moved and not st0["hl"] and clean(st), (moved, st0, st, target[-40:]))
        c.close()

    # ---------- 16 (v7.8.4, Codex review): same section, other #subsection → still marked ----------
    if dev in ("pixel7", "iphone14", "desktop", "mac-safari"):
        pick = same_section_pick()
        if not pick:
            chk(dev, "16 (setup) a section with 2+ subsections and a word found only in one of them", False, "none in the index")
        else:
            sec, a_id, b_id, word = pick
            c = ctx()
            pg = c.new_page()
            tapxy, tap, bars = helpers(pg)
            pg.goto(f"{BASE}/{L}/{sec}/#{b_id}", wait_until="networkidle")
            pg.wait_for_timeout(900)
            bars()
            tap("[data-reader-action=search]", 1200)
            pg.keyboard.type(word)
            want = f"{sec}#{a_id}"
            sel = f'.mobile-menu[data-open] [data-result="{want}"]'
            try:
                pg.wait_for_selector(sel, timeout=15000)
            except Exception:
                pass
            pg.wait_for_timeout(400)
            n = pg.locator(sel).count()
            if n:
                tap(sel, 300)
                try:
                    pg.wait_for_function("() => document.documentElement.hasAttribute('data-search-hl')", timeout=10000)
                except Exception:
                    pass
                pg.wait_for_timeout(800)
            h = pg.evaluate("""(a) => { const hl = window.CSS && CSS.highlights && CSS.highlights.get('search-hit');
                const r = hl ? [...hl][0] : null; const b = r ? r.getBoundingClientRect() : null;
                const inA = !!r && !!document.getElementById(a) && document.getElementById(a).contains(r.startContainer);
                return {on: document.documentElement.hasAttribute('data-search-hl'), text: r ? r.toString() : null, inA,
                        inView: !!b && b.top >= 0 && b.bottom <= innerHeight && b.height > 0, hash: decodeURIComponent(location.hash)}; }""", a_id)
            chk(dev, f"16 at /{sec}/#{b_id}, «{word}» (only in #{a_id}) opened → marked in #{a_id}, in view, URL #{a_id}",
                n and h["on"] and (h["text"] or "").lower() == word and h["inA"] and h["inView"] and h["hash"] == f"#{a_id}",
                (n, h))
            c.close()

    # ---------- 11: no CSS Custom Highlight API → <mark> fallback ----------
    if dev in ("pixel7", "desktop", "mac-safari"):
        c = ctx(NO_HL_API)
        pg = c.new_page()
        tapxy, tap, bars = helpers(pg)
        pg.goto(f"{BASE}/{L}/", wait_until="networkidle")
        pg.wait_for_timeout(600)
        api = pg.evaluate("() => !!(window.CSS && CSS.highlights) || typeof window.Highlight === 'function'")
        open_result(pg, tap, bars)
        fb = pg.evaluate("""() => { const m = [...document.querySelectorAll('.app-main .search-hit-fb')];
            const t = m.map(x => x.textContent).join('').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
            const r = m[0] ? m[0].getBoundingClientRect() : null;
            return {n: m.length, t, hl: document.documentElement.hasAttribute('data-search-hl'),
                    inView: !!r && r.top >= 0 && r.bottom <= innerHeight && r.height > 0,
                    bg: m[0] ? getComputedStyle(m[0]).backgroundColor : null}; }""")
        chk(dev, "11 no Highlight API: the found word wrapped in a visible mark, in view",
            not api and fb["n"] > 0 and fb["t"] == "jayati" and fb["hl"] and fb["inView"]
            and fb["bg"] not in (None, "rgba(0, 0, 0, 0)", "transparent"), (api, fb))
        txt0 = pg.evaluate("() => document.querySelector('.app-main article').textContent")
        tapxy(vw["width"] - 6, vw["height"] / 2, 500)
        st = pg.evaluate(HL_STATE)
        txt1 = pg.evaluate("() => document.querySelector('.app-main article').textContent")
        chk(dev, "11 fallback: the next tap removes the mark, text unchanged, menu stays hidden",
            fb["n"] > 0 and st["fb"] == 0 and not st["hl"] and not st["bars"] and txt0 == txt1, str(st))
        c.close()

    # ---------- 12: parampara WebP offline (SW) and PNG fallback when WebP fails ----------
    if dev in ("pixel7", "desktop"):
        c = ctx(sw="allow")
        pg = c.new_page()
        pg.goto(f"{BASE}/{L}/", wait_until="load")
        try:
            pg.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller", timeout=90000)
            cached = pg.evaluate("""async () => { const want = [...Array(9).keys()]; let n = 0;
                for (const k of await caches.keys()) { const c = await caches.open(k);
                  for (const r of await c.keys()) if (/\\/media\\/.*\\.webp$/.test(r.url)) n++; } return n; }""")
            c.set_offline(True)
            pg.goto(f"{BASE}/{L}/parampara/", wait_until="load", timeout=30000)
            pg.wait_for_timeout(1500)
            qa.load_portraits(pg)
            pp = pg.evaluate(PORTRAITS)
            chk(dev, "12 offline (SW): the 9 parampara portraits load from WebP",
                len(pp) == 9 and all(x["ok"] and x["src"].endswith(".webp") for x in pp), (cached, pp[:3]))
        except Exception as e:
            chk(dev, "12 offline (SW): the 9 parampara portraits load from WebP", False, repr(e)[:200])
        c.close()
        c = ctx()
        c.route("**/*.webp", lambda r: r.abort())
        pg = c.new_page()
        pg.goto(f"{BASE}/{L}/parampara/", wait_until="load")
        pg.wait_for_timeout(2000)
        qa.load_portraits(pg)
        pp = pg.evaluate(PORTRAITS)
        chk(dev, "12 WebP fails to load → the PNG is shown (9 portraits, naturalWidth > 0)",
            len(pp) == 9 and all(x["ok"] and x["src"].endswith(".png") for x in pp), str(pp[:3]))
        c.close()

    # ---------- 13: keyboard reaches the «Аа» controls ----------
    if dev == "desktop":
        c = ctx()
        pg = c.new_page()
        tapxy, tap, bars = helpers(pg)
        pg.goto(f"{BASE}/{L}/kartika-bhajans/", wait_until="networkidle")
        pg.wait_for_timeout(600)
        bars()
        tap("[data-reader-action=aa]", 600)
        seen = set()
        for _ in range(60):
            pg.keyboard.press("Tab")
            k = pg.evaluate("""() => { const a = document.activeElement; if (!a || !a.closest('.reader-panel')) return null;
                return a.getAttribute('data-reader-switch') ? 'sw:' + a.getAttribute('data-reader-switch') : a.matches('[data-lang-trigger]') ? 'select' : 'other'; }""")
            if k:
                seen.add(k)
            if {"sw:wbw", "sw:tr", "select"} <= seen:
                break
        chk(dev, "13 Tab reaches the «Аа» switches (пословный / переводы) and the language menu", {"sw:wbw", "sw:tr", "select"} <= seen, str(sorted(seen)))
        if "sw:wbw" in seen:
            # focus it again and toggle with the keyboard
            pg.focus(".reader-panel [data-reader-switch=wbw]")
            before = pg.get_attribute(".reader-panel [data-reader-switch=wbw]", "aria-checked")
            pg.keyboard.press("Space")
            pg.wait_for_timeout(400)
            after = pg.get_attribute(".reader-panel [data-reader-switch=wbw]", "aria-checked") if pg.locator(".reader-panel").count() else None
            chk(dev, "13 the switch toggles from the keyboard (Space)", before != after and after is not None, (before, after))
        c.close()

    # ---------- 14: one tap of every contents row type ----------
    if dev in ("pixel7", "iphone14", "desktop", "mac-safari"):
        c = ctx()
        pg = c.new_page()
        flow = Contents(pg, qa.TocMode("default"), touch)
        tapxy, tap, bars = helpers(pg)
        LIT = "() => [...document.querySelectorAll('.mobile-menu[data-open] aside [data-toc-lit]')].map(e => e.getAttribute('data-toc-row'))"
        ROW = """(r) => { const el = [...document.querySelectorAll('.mobile-menu[data-open] aside [data-toc-row]')].find(e => e.getAttribute('data-toc-row') === r);
            if (!el) return null; el.scrollIntoView({block: 'center'}); const b = el.getBoundingClientRect();
            return {x: b.left + Math.min(40, b.width / 2), y: b.top + b.height / 2, tag: el.tagName, exp: el.getAttribute('aria-expanded'),
                    href: el.getAttribute('href')}; }"""

        def prepare():
            pg.goto(f"{BASE}/{L}/kartika-bhajans/", wait_until="networkidle")
            pg.wait_for_timeout(500)
            for _ in range(3):
                if pg.locator(".mobile-menu[data-open]").count():
                    break
                bars()
                try:
                    tap("[data-reader-action=contents]", 800)
                except Exception:
                    pass
            for sel in (".mobile-menu[data-open] [data-toc-toggle=introduction]", ".mobile-menu[data-open] [data-toc-toggle=temple-worship]",
                        ".mobile-menu[data-open] button[data-toc-chapter=daily-duties-brahma-muhurta]"):
                for _ in range(3):
                    if pg.locator(sel).count() and pg.get_attribute(sel, "aria-expanded") == "true":
                        break
                    if pg.locator(sel).count():
                        tap(sel)

        prepare()
        rows = pg.evaluate("""() => [...document.querySelectorAll('.mobile-menu[data-open] aside [data-toc-row]')].map(e => ({r: e.getAttribute('data-toc-row'),
            tag: e.tagName, exp: e.getAttribute('aria-expanded')}))""")
        pick = {}
        for x in rows:
            r = x["r"]
            if r == "cover":
                pick.setdefault("cover", r)
            elif r == "sec:mangalacarana":     # a chapter without subsections (a link)
                pick["chapter"] = r
            elif r.startswith("grp:"):
                pick.setdefault("group heading", r)
            elif r.startswith("sub:"):
                pick.setdefault("subsection", r)
            elif r.startswith("sec:") and x["exp"] is not None:
                pick.setdefault("chapter with subsections", r)
            elif r.startswith("sec:") and x["tag"] == "A" and r != "sec:kartika-bhajans":   # (not the page shown)
                pick.setdefault("chapter", r)
        bad = []
        for kind in ("chapter", "subsection", "chapter with subsections", "group heading", "cover"):
            r = pick.get(kind)
            if not r:
                bad.append((kind, "no row"))
                continue
            # tehniskais slieksnis Lipikāra, nav S noteikums: up to 3 attempts per row type (a loaded CPU can swallow or delay
            # a tap in headless WebKit); counted if one attempt shows the first tap opening / toggling the row
            def attempt(kind=kind, r=r):
                prepare()
                before = flow.state()
                u0 = pg.url
                q = pg.evaluate(ROW, r)
                if not q:
                    return (kind, r, "row gone")
                tapxy(q["x"], q["y"], 400)
                after = flow.state()
                if q["exp"] is not None:
                    q1 = pg.evaluate(ROW, r)
                    ok = q1 and q1["exp"] != q["exp"] and after['menu'] and marks_place(after)
                    if kind == 'group heading':
                        ok = ok and pg.url == u0 and after['lit'] == before['lit']
                    elif q["exp"] == 'false':
                        ok = ok and after['url'].endswith('/' + r[4:] + '/') and marks_chapter_top(pg, after, r[4:])
                        ok = ok and abs(pg.evaluate(qa.READING_POSITION_JS)['top']) < 2
                    else:
                        ok = ok and pg.url == u0 and after['lit'] == [r]
                    if not ok:
                        return ((kind, r, "one tap did not toggle/open", before, after, q1))
                else:
                    if kind == 'cover':
                        # S 12621 (A309): «В начало» — the 1st tap folds the contents and keeps the panel (only it lit); the 2nd tap opens the cover
                        if not (after['menu'] and after['open'] == [] and after['lit'] == ['cover'] and pg.url == u0):
                            return ((kind, r, "first tap did not fold the contents", before, after))
                        tapxy(q["x"], q["y"], 400)
                        after = flow.state()   # S 12621: judge the state after the 2nd tap, not the stale one after the 1st
                    want =urlsplit(urljoin(u0, q["href"]))
                    got = urlsplit(pg.url)
                    if after['menu'] or pg.url == u0 or (unquote(got.path).rstrip('/'), unquote(got.fragment)) != (unquote(want.path).rstrip('/'), unquote(want.fragment)):
                        return ((kind, r, "one tap did not open", q['href'], pg.url))
                return None

            fail = None
            for _try in range(3):
                fail = attempt()
                if not fail:
                    break
            if fail:
                bad.append(fail)
        chk(dev, f"14 first tap opens every contents row type ({', '.join(f'{k}={v}' for k, v in pick.items())})", not bad and len(pick) == 5, str(bad[:3]))
        c.close()
    b.close()


def same_section_pick():
    """(section, #A, #B, word): a section with 2+ subsections, a word (9+ letters) found in #A only — in the
    whole ru-iast index — and #B another subsection of it (gaudiya-emblem first: plain prose, always shown)."""
    import collections
    import re
    idx = json.load(open(os.path.join(qa.REPO, "public", f"search-index.{L}.json"), encoding="utf-8"))
    subs = collections.defaultdict(list)
    for e in idx:
        if e.get("anchor"):
            subs[e["section"]].append(e["anchor"])
    cnt = collections.Counter()
    for e in idx:
        for w in set(re.findall(r"[а-я]{9,}", (e["text"] + " " + e["title"] + " " + e.get("sectionTitle", "")).lower())):
            cnt[w] += 1
    order = sorted(idx, key=lambda e: e["section"] != "gaudiya-emblem")
    for e in order:
        if not e.get("anchor") or len(subs[e["section"]]) < 2:
            continue
        ws = sorted(w for w in set(re.findall(r"[а-я]{9,}", e["text"].lower())) if cnt[w] == 1)
        if ws:
            b_id = next(x for x in reversed(subs[e["section"]]) if x != e["anchor"])
            return e["section"], e["anchor"], b_id, ws[0]
    return None


def rhombi_gone():
    """The frame's top / bottom centre (where the rhombi were) holds only the two gold lines: in the centre
    column, between the outer line and the image edge, no white-filled diamond (≥ 4 px of opaque white)."""
    from PIL import Image
    chkf = json.load(open(os.path.join(qa.REPO, "scripts", "parampara", "check.json"), encoding="utf-8"))
    bad = []
    for pgd in chkf["pages"]:
        if pgd.get("mode") == "mask":     # v8.0: frame drawn by code (inline SVG, no rhombi); photo has its WebP
            if not pgd.get("photo_webp") or not os.path.isfile(os.path.join(qa.REPO, "public", "media", pgd["photo_webp"])):
                bad.append((pgd["id"], "no webp"))
            continue
        f = os.path.join(qa.REPO, "public", "media", pgd["image"])
        im = Image.open(f).convert("RGBA")
        w, h = im.size
        pad = pgd["oval_pad"]
        for y0, y1 in ((0, int(pad)), (int(h - pad), h)):
            col = [im.getpixel((w // 2, y)) for y in range(y0, y1)]
            white = sum(1 for p in col if p[3] > 200 and min(p[:3]) > 235)
            if white >= 4:
                bad.append((pgd["id"], y0, white))
        if not os.path.isfile(f[:-4] + ".webp"):
            bad.append((pgd["id"], "no webp"))
    chk("data", "9 parampara PNGs: no rhombi at the oval's top / bottom; every PNG has its WebP", not bad, str(bad[:4]))


rhombi_gone()
with sync_playwright() as p:
    for dev, eng, o in DEVICES:
        print(f"== {dev}", flush=True)
        try:
            run(p, dev, eng, o)
        except Exception as e:  # a crash is a failure, with its message
            chk(dev, "suite crashed", False, repr(e)[:300])
        try:
            run_v781(p, dev, eng, o)
        except Exception as e:
            chk(dev, "v7.8.1 checks crashed", False, repr(e)[:300])
print(f"s26: {sum(res)}/{len(res)} passed", flush=True)
sys.exit(0 if res and all(res) else 1)
