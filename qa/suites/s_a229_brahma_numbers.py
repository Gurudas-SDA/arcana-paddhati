"""A229 — Satkirti 27.12.2026 (balss), burtiski:
«Брахма-самхита… нумерация должна быть стандартная в нашей книге. Нумерация текстов. И сделать так же, как Ямуна-аштака».
Pieņemšana: nav «Текст N»/«Text N» rindu; virs katra panta skaitlis 1, 29–56 (īstie panta numuri), tieši tāds pats izskats un vieta kā «Ямунаштака».
  a) brahma-samhita: nav subtitle bloku; nodaļa "numbered": true; 29 panti ar lauku "num" = 1, 29…56 (secībā);
  b) ievada rinda «Пятая глава, тексты 1, 29–56» / «Fifth chapter, texts 1, 29–56» paliek;
  c) app (ar <base-url>): .verse-num teksts «1,29,30…56»; aprēķinātais stils = Ямунаштака; nav «Текст N» rindu;
  d) PDF/EPUB (scripts/formats/build_formats.py) lieto to pašu «num».
usage: python s_a229_brahma_numbers.py [<base-url>]
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import qa  # noqa: E402

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else None
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "data")
NUMS = [1] + list(range(29, 57))
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


for fn, intro in (("book.ru-iast.json", "Пятая глава, тексты 1, 29–56"), ("book.json", "Fifth chapter, texts 1, 29–56")):
    b = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    c = next(s for s in b["sections"] if s["id"] == "brahma-samhita")
    cont = c["content"]
    check(fn, "a no «Текст N»/«Text N» subtitle lines", not [x for x in cont if x["type"] == "subtitle"] and not re.search(r"(Текст|Text) \d+", json.dumps(c, ensure_ascii=False)))
    check(fn, "a chapter \"numbered\": true (as Ямунаштака)", c.get("numbered") is True, c.get("numbered"))
    vs = [x for x in cont if x["type"] == "verse"]
    check(fn, "a 29 verses numbered 1, 29–56 (source numbers)", [v.get("num") for v in vs] == NUMS, [v.get("num") for v in vs])
    check(fn, "b intro first block", cont[0]["type"] == "text" and cont[0]["content"] == intro, cont[0])
    y = next(s for s in b["sections"] if s["id"] == "yamunastaka")
    check(fn, "a Ямунаштака verses have no «num» (its 1, 2, … stays automatic)", all("num" not in v for v in y["content"] if v["type"] == "verse"))

src = open(os.path.join(ROOT, "scripts", "formats", "build_formats.py"), encoding="utf-8").read()
check("build_formats.py", "d PDF/EPUB use the verse \"num\" field", re.search(r"""get\(["']num["']\)""", src) is not None)

if BASE is None:
    print(f"{sum(results)}/{len(results)} passed")
    sys.exit(0 if results and all(results) else 1)

from playwright.sync_api import sync_playwright  # noqa: E402

JS = """() => { const n = document.querySelector('.verse-num'); const t = document.querySelector('.verse-text'); const cs = getComputedStyle(n);
  const r = n.getBoundingClientRect(), rt = t.getBoundingClientRect(), ra = document.querySelector('.reader-article').getBoundingClientRect();
  return {nums: [...document.querySelectorAll('.verse-num')].map(e => e.textContent.trim()).join(','),
          text: /(Текст|Text) \\d+/.test(document.querySelector('.reader-article').innerText),
          style: [cs.fontFamily, cs.fontSize, cs.fontWeight, cs.textAlign, cs.color, cs.marginBottom].join('|'),
          above: r.bottom <= rt.top + 1, centred: Math.abs((r.left + r.width / 2) - (ra.left + ra.width / 2)) < 3 || cs.textAlign === 'center'}; }"""
with sync_playwright() as p:
    for device, engine, options in qa.devices(["iphone14", "desktop"]):
        browser = getattr(p, engine).launch()
        context = browser.new_context(service_workers="block", **options)
        page = context.new_page()
        for lang in ("", "ru-iast/"):
            tag = f"{device} {lang or 'en/'}"
            got = {}
            for ch in ("yamunastaka", "brahma-samhita"):
                page.goto(f"{BASE}/{lang}{ch}/", wait_until="load")
                page.wait_for_selector(".verse-text", state="attached", timeout=15000)
                got[ch] = page.evaluate(JS)
            check(tag, "c verse numbers 1, 29–56", got["brahma-samhita"]["nums"] == ",".join(map(str, NUMS)), got["brahma-samhita"]["nums"])
            check(tag, "c no «Текст N»/«Text N» text", not got["brahma-samhita"]["text"])
            check(tag, "c computed style = Ямунаштака", got["brahma-samhita"]["style"] == got["yamunastaka"]["style"], (got["brahma-samhita"]["style"], got["yamunastaka"]["style"]))
            check(tag, "c number centred above the verse", got["brahma-samhita"]["above"] and got["brahma-samhita"]["centred"], got["brahma-samhita"])
        context.close()
        browser.close()
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
