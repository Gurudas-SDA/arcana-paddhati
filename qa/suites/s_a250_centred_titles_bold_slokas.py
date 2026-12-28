#!/usr/bin/env python3
"""A250 — Satkirti 28.12.2026, burtiski:
msg 10992: «глава читается посередине, а не сбоку… и подглава тоже посередине»
msg 10995: «шлоки мы не ставим по центру, они сбоку… и семёрка тоже, цифра, посередине»
msg 11013: «жирный чёрный, как в нашей книге. У нас же в книге есть шлоки, которые чёрным написаны»
msg 11018: «все шлоки должны быть жирным шрифтом».
Pieņemšana:
  a) lietotne (RU-IAST un EN, visas pārbaudāmās nodaļas): nodaļas un apakšnodaļas nosaukums kopā ar numuru (h1/h2 ar .heading-num lasīšanas lapā;
     arī nodaļas bez numura — vienādi) ir centrā; satura rādītāja (Sidebar) nosaukumi nemainās (kreisajā pusē);
  b) lietotne: visas šlokas un mantras (.sanskrit, .mantra-block, .verse-text, panti «Настроение Гурудева» .mood-verse-sa) — font-weight 700 un
     lapas pamatteksta krāsā (gaišajā #1a1a1a; tumšajā — tās tēmas teksta krāsa); mantras paliek kreisajā pusē ar savu līniju;
     tulkojums un teksts nemainās (netiek treknināts);
  c) drukas PDF (scripts/formats/build_formats.py PRINT_CSS): .chap > h1 un .subsec > h2 centrā, h3 un .verse nemainīti (kreisajā pusē, treknas šlokas);
     EPUB: tas pats centrējums, šlokas treknas.
# tehniskais slieksnis Lipikāra, nav S noteikums: centra pielaide — virsraksta teksta rindas viduspunkts atšķiras no konteinera viduspunkta ≤ 3 px.
usage: python s_a250_centred_titles_bold_slokas.py <base-url>   (bez base-url — tikai CSS/kods)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
ROOT = os.path.join(HERE, "..", "..")
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:600]}".rstrip(), flush=True)


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


# ---- kods ----
css = read("app/globals.css")
m = re.search(r"/\*@a250\*/(.*?)/\*@/a250\*/", css, re.S)
blk = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S) if m else ""
check("css", "a bloks /*@a250*/ eksistē", bool(m))
check("css", "a nodaļas un apakšnodaļas nosaukums centrā (h1.chapter-title, h2.subchapter-title)",
      re.search(r"h1\.chapter-title[^{]*,\s*[^{]*h2\.subchapter-title[^{]*\{[^}]*text-align:\s*center", blk, re.S) is not None)
for sel in (".sanskrit", ".mantra-block", ".verse-text", ".mood-verse-sa"):
    check("css", f"b {sel} treknraksts 700 + pamatteksta krāsa", re.search(re.escape(sel) + r"[^{]*\{[^}]*font-weight:\s*700[^}]*color:\s*var\(--rd-fg", blk, re.S) is not None
          or re.search(re.escape(sel) + r"[^{]*(?:,[^{]*)*\{[^}]*font-weight:\s*700[^}]*color:\s*var\(--rd-fg", blk, re.S) is not None)
check("css", "b mantras netiek centrētas (nav text-align: center uz .mantra-block)", not re.search(r"mantra-block[^{]*\{[^}]*text-align:\s*center", blk, re.S))
tsx = read("components/SectionContent.tsx")
check("tsx", "a h1 chapter-title un h2 subchapter-title SectionContent.tsx", "chapter-title" in tsx and "subchapter-title" in tsx)

bf = read("scripts/formats/build_formats.py")
pm = re.search(r'PRINT_CSS = """(.*?)"""', bf, re.S)
em = re.search(r'EPUB_CSS = """(.*?)"""', bf, re.S)
bm = re.search(r'BASE_CSS = """(.*?)"""', bf, re.S)
pc, ec, bc = (x.group(1) if x else "" for x in (pm, em, bm))
CEN = r"\.chap\s*>\s*h1\s*,\s*\.subsec\s*>\s*h2\s*\{[^}]*text-align:\s*center"
check("print", "c .chap > h1 un .subsec > h2 centrā (A5 PDF)", re.search(CEN, pc) is not None)
check("print", "c .chap > h1 nav text-align: left", not re.search(r"\.chap\s*>\s*h1\s*\{[^}]*text-align:\s*left", pc))
check("print", "c h3 un .verse nemainīti (kreisajā pusē)", re.search(r"h3\s*\{[^}]*text-align:\s*left", pc) is not None and re.search(r"\.verse\s*\{[^}]*text-align:\s*left", pc) is not None)
check("print", "c šlokas treknas (.verse .sk 700)", re.search(r"\.verse \.sk[^{]*\{[^}]*font-weight:\s*700", bc) is not None)
check("epub", "c EPUB: nosaukumi centrā", re.search(CEN, ec) is not None)

# ---- A250 turpinājums: divas 7. nodaļas mantras ar tulkojumu — sānos ar līniju (datu karogs "side") ----
# S msg 10995: «шлоки мы не ставим по центру, они сбоку» — «oṁ apavitraḥ…» (7.1) un «oṁ puṣpe puṣpe…» (7.3) ir mantras kā pārējās 7. nodaļā.
import json  # noqa: E402
SIDE_STARTS = ("oṁ apavitraḥ", "oṁ puṣpe puṣpe")


def verses(n, sec=None, out=None):
    out = [] if out is None else out
    if isinstance(n, dict):
        if "subsections" in n and "id" in n:
            sec = n["id"]
        if n.get("type") == "verse":
            out.append((sec, n))
        for v in n.values():
            verses(v, sec, out)
    elif isinstance(n, list):
        for v in n:
            verses(v, sec, out)
    return out


for fn in sorted(f for f in os.listdir(os.path.join(ROOT, "data")) if re.fullmatch(r"book(\.[a-z-]+)?\.json", f)):
    vs = verses(json.load(open(os.path.join(ROOT, "data", fn), encoding="utf-8")))
    flagged = [v for s, v in vs if v.get("side")]
    want = [v for s, v in vs if s == "offering-bhoga" and v.get("translation") and v.get("sanskrit", "").startswith(SIDE_STARTS)]
    check(fn, "d karogs side:true tieši uz offering-bhoga mantrām ar tulkojumu (apavitraḥ, puṣpe puṣpe), nekur citur", len(flagged) == len(want) and all(v is w or v.get("side") for v, w in zip(flagged, want)) and all(v.get("side") is True for v in want), (len(flagged), len(want)))
fm = read("scripts/formats/build_formats.py")
check("print", "e drukas/EPUB būve karogu «side» neizmanto", '"side"' not in fm and "'side'" not in fm)
check("tsx", "d SectionContent: side → mantra-block", "item.side === true" in tsx)

# ---- lietotne ----
if len(sys.argv) > 1:
    from playwright.sync_api import sync_playwright  # noqa: E402
    import qa  # noqa: E402

    BASE = sys.argv[1].rstrip("/")
    PAGES = [("ru-iast", s) for s in ("offering-bhoga", "mangalacarana", "yamunastaka", "kartika-bhajans", "introduction", "jhulana-yatra-bhajans", "mangala-arati-songs", "gaura-arati-songs", "maha-abhiseka")] + \
            [("en", s) for s in ("offering-bhoga", "mangalacarana", "kartika-bhajans", "introduction")]
    SIDE_JS = r"""() => {
      const out = [];
      for (const [sub, start] of [['preparation', 'oṁ apavitraḥ'], ['flowers-purification', 'oṁ puṣpe puṣpe']]) {
        const h = document.getElementById(sub); const sec = h && (h.closest('section') || h.parentElement);
        const el = [...(sec || document).querySelectorAll('.sanskrit')].find(e => e.textContent.trim().startsWith(start));
        if (!el) { out.push({sub, err: 'nav'}); continue; }
        const ref = [...document.querySelectorAll('#preparation .mantra-block')].find(e => /keśavāya/.test(e.textContent));
        const cs = getComputedStyle(el), wrap = el.parentElement;
        out.push({sub, cls: el.className.toString(), ta: cs.textAlign, bl: parseFloat(cs.borderInlineStartWidth), fs: cs.fontSize, rfs: ref ? getComputedStyle(ref).fontSize : null,
                  w: +cs.fontWeight, chips: [...wrap.querySelectorAll('.verse-chips button')].length});
      }
      return out;
    }"""
    PROBE = r"""() => {
      const rgb = c => { const d = document.createElement('div'); d.style.color = c; document.body.appendChild(d); const v = getComputedStyle(d).color; d.remove(); return v; };
      const fg = rgb(getComputedStyle(document.documentElement).getPropertyValue('--rd-fg').trim() || '#1a1a1a');
      const heads = [...document.querySelectorAll('.reader-article h1.chapter-title, .reader-article h2.subchapter-title')].map(h => {
        const cs = getComputedStyle(h), r = document.createRange(); r.selectNodeContents(h);
        const rects = [...r.getClientRects()], hb = h.getBoundingClientRect();
        const l = Math.min(...rects.map(x => x.left)), rr = Math.max(...rects.map(x => x.right));
        const pad = parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
        return {t: h.textContent.slice(0, 30), num: !!h.querySelector('.heading-num'), ta: cs.textAlign, off: ((l + rr) / 2) - (hb.left + hb.right) / 2 - pad / 2, w: hb.width, tw: rr - l, nrect: rects.length};
      });
      const sk = [...document.querySelectorAll('.reader-article .sanskrit, .reader-article .mantra-block, .reader-article .verse-text, .mood-verse-sa, .reader-article .sa-inline.mantra-text')].map(e => {
        const cs = getComputedStyle(e);
        return {c: e.className.toString().slice(0, 40), w: +cs.fontWeight, col: cs.color, ta: cs.textAlign, t: e.textContent.slice(0, 20)};
      });
      const tr = [...document.querySelectorAll('.reader-article .translation')].map(e => +getComputedStyle(e).fontWeight);
      const toc = [...document.querySelectorAll('aside a, nav a')].slice(0, 0);
      return {fg, heads, sk, tr, h1count: document.querySelectorAll('.reader-article h1').length};
    }"""
    with sync_playwright() as p:
        for dev, eng, opts in qa.devices(["pixel7"]):
            b = getattr(p, eng).launch()
            for theme in ("light", "sepia", "night"):
                try:
                    c = b.new_context(service_workers="block", locale="ru-RU", **opts)
                    c.add_init_script("try{localStorage.setItem('ap.readerHintSeen','1');localStorage.setItem('installDismissed','true');}catch(e){}")
                    pg = c.new_page()
                    for lang, slug in PAGES:
                        tag = f"{dev} {theme} {lang}/{slug}"
                        pg.goto(f"{BASE}{qa.lang_prefix(lang)}/{slug}/", wait_until="networkidle")
                        qa.wait_app_ready(pg)
                        pg.wait_for_selector(".reader-article h1.chapter-title, .reader-article h1", state="attached", timeout=30000)
                        if theme != "light":
                            pg.evaluate(f"document.documentElement.setAttribute('data-reader-theme','{theme}')")
                        pg.wait_for_timeout(300)
                        d = pg.evaluate(PROBE)
                        hs = d["heads"]
                        check(dev, f"{tag}: ir nosaukumi (h1 + apakšnodaļu h2)", len(hs) >= 1, d["h1count"])
                        check(dev, f"{tag}: visi nodaļu/apakšnodaļu nosaukumi (ar numuru un bez) — text-align center", all(h["ta"] == "center" for h in hs), [(h["t"], h["ta"]) for h in hs if h["ta"] != "center"][:3])
                        # centrs reāli: īsie nosaukumi (viena rinda), kas ir šaurāki par konteineru
                        short = [h for h in hs if h["nrect"] and h["tw"] < h["w"] - 20]
                        check(dev, f"{tag}: īsie nosaukumi ar numuru vizuāli centrā (≤ 3 px)", all(abs(h["off"]) <= 3 for h in short), [(h["t"], round(h["off"], 1)) for h in short if abs(h["off"]) > 3][:3])
                        if theme == "light" and any(h["num"] for h in hs):
                            check(dev, f"{tag}: nosaukums ar numuru (.heading-num) iekšā ir centrā", all(h["ta"] == "center" for h in hs if h["num"]))
                        if (slug == "offering-bhoga" and theme == "light" and lang == "ru-iast"):
                            for r in pg.evaluate(SIDE_JS):
                                nm = f"{tag}: {r['sub']}"
                                check(dev, f"{nm} mantra ar tulkojumu ir .mantra-block (nav .verse-text)", not r.get("err") and "mantra-block" in r["cls"] and "verse-text" not in r["cls"], r)
                                check(dev, f"{nm} kreisajā pusē (nav center) ar līniju", not r.get("err") and r["ta"] != "center" and r["bl"] >= 1, r)
                                check(dev, f"{nm} izmērs kā pārējām 7. nodaļas mantrām, treknraksts", not r.get("err") and r["fs"] == r["rfs"] and r["w"] >= 700, r)
                                check(dev, f"{nm} pogas «пословно» un «перевод» paliek (2)", not r.get("err") and r["chips"] == 2, r)
                        sk = d["sk"]
                        if slug != "introduction":
                            check(dev, f"{tag}: ir šlokas/mantras", len(sk) > 0, len(sk))
                        check(dev, f"{tag}: visas šlokas/mantras ({len(sk)}) font-weight 700", all(s["w"] >= 700 for s in sk), [(s["c"], s["w"]) for s in sk if s["w"] < 700][:3])
                        if theme == "light":
                            check(dev, f"{tag}: gaišajā tēmā šlokas melnas #1a1a1a", all(s["col"] == "rgb(26, 26, 26)" for s in sk), [(s["c"], s["col"]) for s in sk if s["col"] != "rgb(26, 26, 26)"][:3])
                        else:
                            check(dev, f"{tag}: šlokas tēmas pamatteksta krāsā ({d['fg']})", all(s["col"] == d["fg"] for s in sk), [(s["c"], s["col"]) for s in sk if s["col"] != d["fg"]][:3])
                        mb = [s for s in sk if "mantra-block" in s["c"]]
                        check(dev, f"{tag}: mantras kreisajā pusē (nav center)", all(s["ta"] != "center" for s in mb), [s["ta"] for s in mb][:3])
                        check(dev, f"{tag}: tulkojums netiek treknināts (< 700)", all(w < 700 for w in d["tr"]), d["tr"][:3])
                    c.close()
                except Exception as e:  # noqa: BLE001
                    check(dev, f"{theme}", False, f"error: {e}")
            b.close()

print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if all(results) else 1)
