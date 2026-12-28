#!/usr/bin/env python3
"""A250 — Satkirti 28.12.2026, burtiski:
msg 10992: «глава читается посередине, а не сбоку… и подглава тоже посередине»
msg 10995: «шлоки мы не ставим по центру, они сбоку… и семёрка тоже, цифра, посередине»
msg 11013: «жирный чёрный, как в нашей книге. У нас же в книге есть шлоки, которые чёрным написаны»
msg 11018: «все шлоки должны быть жирным шрифтом».
msg 11037 (28.12, ATCEĻ msg 10995 «шлоки мы не ставим по центру, они сбоку»): «Все шлоки должны быть по центру, всё должно быть по центру.»
msg 11040: «Мантры тоже по центру».
Pieņemšana:
  a) lietotne (RU-IAST un EN, visas pārbaudāmās nodaļas): nodaļas un apakšnodaļas nosaukums kopā ar numuru (h1/h2 ar .heading-num lasīšanas lapā;
     arī nodaļas bez numura — vienādi) ir centrā; satura rādītāja (Sidebar) nosaukumi nemainās (kreisajā pusē);
  b) lietotne: visas šlokas un mantras (.sanskrit, .mantra-block, .verse-text, panti «Настроение Гурудева» .mood-verse-sa) — font-weight 700 un
     lapas pamatteksta krāsā (gaišajā #1a1a1a; tumšajā — tās tēmas teksta krāsa); VISAS centrā (text-align center), mantrām nav kreisās atkāpes un līnijas
     (msg 11037); tulkojums un teksts nemainās (netiek treknināts, netiek centrēts); mantra, kas ir pati savā rindā (saraksta punkts, solis,
     šūna, rindkopa; `.mantra-alone`), ir centrā (msg 11040); mantra teikumā vai vienas rindas daļā paliek tekstā;
  c) drukas PDF (scripts/formats/build_formats.py PRINT_CSS): .chap > h1 un .subsec > h2 centrā; .verse .sk, .pv-l, .mood .mv-sa un .mantra-alone centrā;
     h3, .tr, .wbw nemainīti (kreisajā pusē); EPUB: tas pats, šlokas treknas.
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
check("css", "b mantras centrētas (.mantra-block / .sanskrit text-align: center)", re.search(r"\.sanskrit[^{]*\{[^}]*text-align:\s*center", blk, re.S) is not None
      and re.search(r"\.mantra-block\s*\{[^}]*text-align:\s*center", css, re.S) is not None)
check("css", "b mantrai nav kreisās atkāpes un līnijas (.mantra-block bez border-inline-start / margin-inline-start)", not re.search(r"\.mantra-block\s*\{[^}]*(border-inline-start|margin-inline-start)", css, re.S))
check("css", "b .mood-verse-sa centrēts", re.search(r"\.mood-verse-sa\[class\][^{]*\{[^}]*text-align:\s*center", blk, re.S) is not None)
check("css", "b .mantra-alone centrēts (msg 11040)", re.search(r"\.mantra-alone\s*\{[^}]*text-align:\s*center", blk, re.S) is not None)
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
check("print", "c šlokas centrā (.verse .sk, .pv-l, .mood .mv-sa) un .mantra-alone", re.search(r"\.verse \.sk,\s*\.pv-l,\s*\.mood \.mv-sa\s*\{[^}]*text-align:\s*center", bc) is not None and re.search(r"\.mantra-alone\s*\{[^}]*text-align:\s*center", bc) is not None)
check("print", "c šlokai nav kreisās atkāpes (.verse .sk padding-left) ne drukā, ne EPUB", not re.search(r"\.verse(\.mantra)? \.sk\s*\{[^}]*padding-left", pc + ec))
check("print", "c h3 un .verse nemainīti (kreisajā pusē)", re.search(r"h3\s*\{[^}]*text-align:\s*left", pc) is not None and re.search(r"\.verse\s*\{[^}]*text-align:\s*left", pc) is not None)
check("print", "c šlokas treknas (.verse .sk 700)", re.search(r"\.verse \.sk[^{]*\{[^}]*font-weight:\s*700", bc) is not None)
check("epub", "c EPUB: nosaukumi centrā", re.search(CEN, ec) is not None)

# ---- A250 (msg 11037): datu karogs "side" (7.1, 7.3 mantras sānos) atcelts ----
import json  # noqa: E402
for fn in sorted(f for f in os.listdir(os.path.join(ROOT, "data")) if re.fullmatch(r"book(\.[a-z-]+)?\.json", f)):
    check(fn, "d datos nav izkārtojuma karoga \"side\"", '"side"' not in read("data/" + fn))
check("tsx", "d SectionContent: nav item.side ceļa", "item.side" not in tsx and "side?:" not in read("lib/book.ts"))
check("tsx", "e Inline centre → .mantra-alone (msg 11040)", "mantra-alone" in tsx and "centre" in tsx)
fm = read("scripts/formats/build_formats.py")
check("print", "e drukas/EPUB būve: mantra pati savā rindā → .mantra-alone", "is_alone_mantra" in fm and 'class="mantra-alone"' in fm)

# ---- lietotne ----
if len(sys.argv) > 1:
    from playwright.sync_api import sync_playwright  # noqa: E402
    import qa  # noqa: E402

    BASE = sys.argv[1].rstrip("/")
    PAGES = [("ru-iast", s) for s in ("offering-bhoga", "daily-duties-brahma-muhurta", "mangalacarana", "yamunastaka", "kartika-bhajans", "introduction", "jhulana-yatra-bhajans", "mangala-arati-songs", "gaura-arati-songs", "maha-abhiseka")] + \
            [("en", s) for s in ("offering-bhoga", "mangalacarana", "kartika-bhajans", "introduction")]
    MANTRA_JS = r"""() => {
      const out = [];
      for (const [sub, start] of [['preparation', 'oṁ apavitraḥ'], ['flowers-purification', 'oṁ puṣpe puṣpe']]) {
        const h = document.getElementById(sub); const sec = h && (h.closest('section') || h.parentElement);
        const el = [...(sec || document).querySelectorAll('.sanskrit')].find(e => e.textContent.trim().startsWith(start));
        if (!el) { out.push({sub, err: 'nav'}); continue; }
        const cs = getComputedStyle(el), wrap = el.parentElement, art = el.closest('.reader-article').getBoundingClientRect(), r = el.getBoundingClientRect();
        const tr = wrap.querySelector('.verse-translation');
        out.push({sub, cls: el.className.toString(), ta: cs.textAlign, bl: parseFloat(cs.borderInlineStartWidth), ml: parseFloat(cs.marginInlineStart),
                  w: +cs.fontWeight, chips: [...wrap.querySelectorAll('.verse-chips button')].length, trta: tr ? getComputedStyle(tr).textAlign : null, right: r.right, vw: innerWidth});
      }
      const alone = [...document.querySelectorAll('.mantra-alone')].map(e => ({ta: getComputedStyle(e).textAlign, d: getComputedStyle(e).display, t: e.textContent.slice(0, 20)}));
      return {out, alone};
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
                            for r in pg.evaluate(MANTRA_JS)["out"]:
                                nm = f"{tag}: {r['sub']}"
                                check(dev, f"{nm} mantra ar tulkojumu ir centrā, bez kreisās līnijas un atkāpes (msg 11037)", not r.get("err") and r["ta"] == "center" and r["bl"] == 0 and r["ml"] == 0, r)
                                check(dev, f"{nm} treknraksts, pogas «пословно» un «перевод» paliek (2), tulkojums nav centrēts", not r.get("err") and r["w"] >= 700 and r["chips"] == 2 and r["trta"] != "center", r)
                                check(dev, f"{nm} garā rinda neiziet ārpus ekrāna", not r.get("err") and r["right"] <= r["vw"], r)
                        sk = d["sk"]
                        if slug != "introduction":
                            check(dev, f"{tag}: ir šlokas/mantras", len(sk) > 0, len(sk))
                        check(dev, f"{tag}: visas šlokas/mantras ({len(sk)}) font-weight 700", all(s["w"] >= 700 for s in sk), [(s["c"], s["w"]) for s in sk if s["w"] < 700][:3])
                        if theme == "light":
                            check(dev, f"{tag}: gaišajā tēmā šlokas melnas #1a1a1a", all(s["col"] == "rgb(26, 26, 26)" for s in sk), [(s["c"], s["col"]) for s in sk if s["col"] != "rgb(26, 26, 26)"][:3])
                        else:
                            check(dev, f"{tag}: šlokas tēmas pamatteksta krāsā ({d['fg']})", all(s["col"] == d["fg"] for s in sk), [(s["c"], s["col"]) for s in sk if s["col"] != d["fg"]][:3])
                        mb = [s for s in sk if "mantra-block" in s["c"]]
                        blk_sk = [x for x in sk if "sanskrit" in x["c"] or "mood-verse-sa" in x["c"]]
                        check(dev, f"{tag}: visas šlokas un mantras (.sanskrit) text-align center (msg 11037)", all(s["ta"] == "center" for s in blk_sk), [(s["c"], s["ta"]) for s in blk_sk if s["ta"] != "center"][:3])
                        if slug == "daily-duties-brahma-muhurta" or slug == "mangala-arati-songs":
                            al = pg.evaluate(MANTRA_JS)["alone"]
                            check(dev, f"{tag}: .mantra-alone centrā (msg 11040)", all(a["ta"] == "center" and a["d"] == "block" for a in al), al[:3])
                        check(dev, f"{tag}: tulkojums netiek treknināts (< 700)", all(w < 700 for w in d["tr"]), d["tr"][:3])
                    c.close()
                except Exception as e:  # noqa: BLE001
                    check(dev, f"{theme}", False, f"error: {e}")
            b.close()

print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if all(results) else 1)
