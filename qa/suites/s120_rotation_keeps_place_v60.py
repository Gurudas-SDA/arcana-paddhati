"""V60 — turning the phone (portrait -> landscape -> portrait) in the middle of a bhajan keeps the chapter and the place
(Vraja Lila 28.10.2026 18:23, msg 6949, as passed on by Satkirti; Android: «при повороте экрана в горизонталь во время
чтения бхаджана текст сам перескакивает к другой главе»; iPhone does not do it).
Criteria (register V60): the same chapter (URL) and the same reading place (the same text block at the reading line)
after the turn and after turning back; «Листать» and «Прокручивать».
# tehniskais slieksnis Lipikāra, nav S noteikums: same block text; settle 3000 ms + scroll offset still for 3 x 500 ms + up to 10 s until the block is back; place measured at 20 % of the viewport height.
# tehniskais slieksnis Lipikāra, nav S noteikums: +40 px solis, ja punkts spraugā (2026-12-21, s120 gaura-arati-songs)
usage: python s120_rotation_keeps_place_v60.py <base-url>
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = sys.argv[1].rstrip("/")
DEVICES = qa.devices(["pixel7", "iphone14"])
LANG = "ru-iast"
CHAPTERS = ["mangala-arati-songs", "gaura-arati-songs"]
results = []


def check(dev, name, ok, evidence=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {dev} {name} {json.dumps(evidence, ensure_ascii=False)[:900]}", flush=True)


PLACE = """() => { const m = document.querySelector('.app-main'); const r = m.getBoundingClientRect();
  const line = r.top + m.clientHeight * 0.2;
  let b = document.elementsFromPoint(r.left + r.width / 2, line).find(e => m.contains(e) && e.closest('article')
    && !e.matches('article, section, [data-book-section], .continuous-book, .app-main'));
  while (b && (b.innerText || '').trim().length < 12 && b.parentElement && !b.parentElement.matches('article, section, [data-book-section]')) b = b.parentElement;
  const sec = b && b.closest('[data-book-section]');
  return {url: location.pathname.split('/').filter(Boolean).at(-1), section: sec ? sec.dataset.bookSection : null,
    text: b ? b.innerText.trim().slice(0, 40) : null, top: Math.round(m.scrollTop), vp: [innerWidth, innerHeight]}; }"""


def mid_scroll(pg, scroll):
    pg.evaluate("""() => { const m = document.querySelector('.app-main');
      const sec = document.querySelector('[data-reader-current]') || m;
      const start = sec === m ? 0 : m.scrollTop + sec.getBoundingClientRect().top - m.getBoundingClientRect().top;
      // V81: the end-of-chapter cards' spacer is not text; without it the middle is where it was before V81 (the pre-V81 landing place)
      const sp = (document.querySelector('.chapter-end-cards-space') || {}).offsetHeight || 0;
      const h = (sec === m ? m.scrollHeight - m.clientHeight : sec.scrollHeight - m.clientHeight) - sp;
      m.scrollTop = start + Math.max(0, h) * 0.5; m.dispatchEvent(new Event('scroll')); }""")
    pg.wait_for_timeout(1200)
    # +40 px step while the reading line (20 %) falls in a gap between blocks (no text block there); up to 10 tries, then measure
    for _ in range(10):
        if pg.evaluate(f"({PLACE})()")["text"]:
            break
        pg.evaluate("() => { const m = document.querySelector('.app-main'); m.scrollTop += 40; m.dispatchEvent(new Event('scroll')); }")
        pg.wait_for_timeout(600)


def turn(pg):
    v = pg.viewport_size
    pg.set_viewport_size({"width": v["height"], "height": v["width"]})
    pg.wait_for_timeout(1500)
    # tehniskais slieksnis Lipikāra, nav S noteikums (nakts audits 27.11 P3; iPhone14 CI 25.–26.11): after a turn the app puts the place back for
    # ~1.3 s (lib/resizeAnchor.ts SETTLE_MS) and only THEN remembers the new place; on a loaded runner the page's timers run later than the
    # test's 1500 ms, so the next turn came before the new place was remembered and nothing was put back. Wait >= 3000 ms in all since the turn
    # and until the scroll offset has stood still for 3 samples of 500 ms (up to 10 s more), then go on.
    pg.wait_for_timeout(1500)
    last, still = None, 0
    for _ in range(20):
        t = pg.evaluate("Math.round(document.querySelector('.app-main').scrollTop)")
        still = still + 1 if t == last else 0
        last = t
        if still >= 3:
            break
        pg.wait_for_timeout(500)


def settle(pg, text, chap):
    # tehniskais slieksnis Lipikāra, nav S noteikums: the re-layout after a turn of a long chapter takes longer on a slow runner;
    # wait up to 10 s until the reading place shows the expected block, then measure (a place that never returns still fails)
    for _ in range(20):
        x = pg.evaluate(f"({PLACE})()")
        if x["text"] == text and x["url"] == chap:
            return x
        pg.wait_for_timeout(500)
    return pg.evaluate(f"({PLACE})()")


with sync_playwright() as p:
    for dev, eng, opts in DEVICES:
        b = getattr(p, eng).launch()
        for layout in ("pages", "scroll"):
            for chap in CHAPTERS:
                c = b.new_context(service_workers="block", locale="ru-RU", **opts)
                c.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true');"
                                  f"{'localStorage.setItem(\"ap.readerLayout\",\"scroll\");' if layout == 'scroll' else ''}}}catch(e){{}}")
                pg = c.new_page()
                pg.goto(f"{BASE}/{LANG}/{chap}/", wait_until="networkidle")
                if layout == "scroll":
                    pg.wait_for_selector("[data-continuous-book]", state="attached", timeout=30000)
                    qa.wait_for_book_chapter(pg, chap)
                pg.wait_for_timeout(1000)
                mid_scroll(pg, layout == "scroll")
                a = pg.evaluate(f"({PLACE})()")
                turn(pg)
                l = settle(pg, a["text"], chap)
                turn(pg)
                r = settle(pg, a["text"], chap)
                # place: the same text block (±1) at the reading line
                same = lambda x: a["text"] and x["url"] == chap and (x["section"] in (None, chap)) and x["text"] == a["text"]
                check(dev, f"{layout} {chap}: portrait -> landscape keeps chapter and place", same(l), {"before": a, "landscape": l})
                check(dev, f"{layout} {chap}: back to portrait keeps chapter and place", same(r), {"before": a, "back": r})
                c.close()
        b.close()

print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if all(results) else 1)
