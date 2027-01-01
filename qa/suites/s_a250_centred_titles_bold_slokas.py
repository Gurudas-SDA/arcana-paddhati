#!/usr/bin/env python3
"""A250 — Satkirti 28.12.2026, burtiski:
msg 10992: «глава читается посередине, а не сбоку… и подглава тоже посередине»
msg 10995: «шлоки мы не ставим по центру, они сбоку… и семёрка тоже, цифра, посередине»
msg 11013: «жирный чёрный, как в нашей книге. У нас же в книге есть шлоки, которые чёрным написаны»
msg 11018: «все шлоки должны быть жирным шрифтом».
msg 11037 (28.12, ATCEĻ msg 10995 «шлоки мы не ставим по центру, они сбоку»): «Все шлоки должны быть по центру, всё должно быть по центру.»
msg 11040: «Мантры тоже по центру».
msg 11060 (28.12, par 7.7 «idaṁ mahā-prasādaṁ aiṁ gurave namaḥ … idaṁ mahā-prasādaṁ oṁ sarva-vrajavāsībhyo namaḥ»): «оно отцентрализовано, и оно так плохо смотрится. Лучше бы каждое
  начало предложения… на одной линии. Посередине, по центру окей эта шлока, но начинается слово с каждого предложения на одной линии» — mantru SARAKSTS (≥ 3 rindas, viens bloks,
  visas sākas ar to pašu vārdu): bloks lapas vidū, rindu sākumi vienā kreisajā līnijā (lietotne, drukas PDF, EPUB); parastie panti un 1–2 rindu mantras paliek centrētas pa rindām.
msg 11063: «подглава, например, 7.6 «После трапезы Господа», у неё потом идёт пробел, и начинается там «Очистите руки». Можешь сделать пробел чуть больше, на один пробел больше,
  чтобы она всё-таки визуально хорошо смотрелась» — atstarpe starp apakšnodaļas nosaukumu un pirmo saturu dubultota (drukā 2,5 → 5 mm, EPUB 0,5 → 1 em, lietotnē 16 → 32 px); virs nosaukuma nemainīta.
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
      and re.search(r"\.mantra-block(?:\[class\])?\s*\{[^}]*text-align:\s*center", blk, re.S) is not None)
# A250g: the base `.mantra-block` rule (origin/main, s126 B) keeps its three old declarations outside the markers; the A250 block overrides them
# (.mantra-block[class]: text-align centre, no margin / padding / rule at the inline start) — the computed result is checked per device below.
check("css", "b mantrai nav kreisās atkāpes un līnijas (a250 blokā .mantra-block[class]: margin/padding/border-inline-start 0)",
      re.search(r"\.mantra-block\[class\]\s*\{[^}]*margin-inline-start:\s*0[^}]*padding-inline-start:\s*0[^}]*border-inline-start:\s*0", blk, re.S) is not None)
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

# ---- A250d (msg 11060): mantru saraksts — bloks centrā, rindu sākumi vienā līnijā ----
check("css", "f msg 11060: .sanskrit.mantra-list = display:table, margin-inline:auto, text-align:left",
      re.search(r"\.sanskrit\.mantra-list\s*\{[^}]*display:\s*table[^}]*margin-inline:\s*auto[^}]*text-align:\s*left", blk, re.S) is not None)
check("css", "f msg 11060: .mantra-list p text-align:left (rindas sākas pie vienas līnijas)", re.search(r"\.sanskrit\.mantra-list p\s*\{[^}]*text-align:\s*left", blk, re.S) is not None)
check("tsx", "f msg 11060: SectionContent izmanto isMantraList → klase mantra-list", "isMantraList(item.sanskrit)" in tsx and "mantra-list" in tsx and "export function isMantraList" in read("lib/book.ts"))
check("print", "f msg 11060: drukas/EPUB .verse .sk.mantra-list (display:table, text-align:left)", re.search(r"\.verse \.sk\.mantra-list\s*\{[^}]*display:\s*table[^}]*text-align:\s*left", bc) is not None
      and re.search(r"\.verse \.sk\.mantra-list p\s*\{[^}]*margin:\s*0;[^}]*text-align:\s*left", bc) is not None)
check("print", "f msg 11060: build_formats is_mantra_list → .sk klase mantra-list", "def is_mantra_list" in bf and "mantra-list" in bf and "is_mantra_list(sk)" in bf)
import importlib.util  # noqa: E402
_sp = importlib.util.spec_from_file_location("build_formats_a250d", os.path.join(ROOT, "scripts", "formats", "build_formats.py"))
_bf = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_bf)
LIST77 = "\n".join(f"idaṁ mahā-prasādaṁ {w} namaḥ" for w in ("aiṁ gurave", "oṁ sarva-sakhībhyo", "oṁ vṛndāyai", "oṁ paurṇamāsyai", "oṁ sarva-vaiṣṇavebhyo", "oṁ sarva-vaiṣṇavībhyo", "oṁ sarva-vrajavāsībhyo"))
check("print", "f msg 11060: 7.7 saraksts (7 rindas) atpazīts, 2 rindas un panti ar stanzām — nē",
      _bf.is_mantra_list(LIST77) and not _bf.is_mantra_list("\n".join(LIST77.split("\n")[:2])) and not _bf.is_mantra_list(LIST77.replace("\n", "\n\n", 1)))


def _walk_sk(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "sanskrit" and isinstance(v, str):
                out.append(v)
            else:
                _walk_sk(v, out)
    elif isinstance(o, list):
        for v in o:
            _walk_sk(v, out)


# msg 11060 «visur»: noteikums bez ierobežojuma uz sākuma rindu; datos tas ķer TIKAI sešus īstos sarakstus (nekad parastus pantus)
EXPECT_LISTS = {  # pirmā rinda (IAST) -> rindu skaits
    "idaṁ ācamanīyaṁ aiṁ gurave namaḥ": 3, "eṣa danta-kāṣṭhaḥ aiṁ gurave namaḥ": 3, "idaṁ mahā-prasādaṁ nirmālyādikam aiṁ śrī gurave namaḥ": 7,
    "idaṁ naivedyaṁ aiṁ gurave namaḥ": 3, "idaṁ tāmbūlaṁ aiṁ gurave namaḥ": 3, "idaṁ mahā-prasādaṁ aiṁ gurave namaḥ": 7}
for fn in sorted(f for f in os.listdir(os.path.join(ROOT, "data")) if re.fullmatch(r"book(\.[a-z-]+)?\.json", f)):
    _all = []
    _walk_sk(json.loads(read("data/" + fn)), _all)
    _got = [x for x in _all if _bf.is_mantra_list(x)]
    if fn == "book.ru.json":  # kirilicas avots, lietotnē netiek lietots: tikai skaits
        check(fn, "f msg 11060: mantru sarakstu bloku skaits datos = 6", len(_got) == 6, len(_got))
        continue
    _firsts = {x.split("\n")[0]: len(x.split("\n")) for x in _got}
    check(fn, "f msg 11060: datos ķer tieši 6 sarakstus (3 un 7 rindu), nevienu parastu pantu", _firsts == EXPECT_LISTS and len(_got) == 6, (len(_got), sorted(set(_firsts) ^ set(EXPECT_LISTS))))
# msg 11063: atstarpe zem apakšnodaļas nosaukuma dubultota
check("css", "g msg 11063: lietotne h2.subchapter-title margin-bottom 2rem (bija 1rem)", re.search(r"h2\.subchapter-title\s*\{[^}]*margin-bottom:\s*(?:2rem|var\(--space-32\))", blk, re.S) is not None)
check("print", "g msg 11063: druka .subsec > h2 margin-bottom 5mm (bija 2,5 mm)", re.search(r"\.subsec\s*>\s*h2\s*\{[^}]*margin-bottom:\s*5mm", pc) is not None)
check("epub", "g msg 11063: EPUB .subsec > h2 margin-bottom 1em (bija 0,5 em)", re.search(r"\.subsec\s*>\s*h2\s*\{[^}]*margin-bottom:\s*1em", ec) is not None)
check("print", "g msg 11063: atstarpe virs nosaukuma nemainīta (h2 margin 6mm 0 …)", re.search(r"\nh2\s*\{[^}]*margin:\s*6mm 0 2\.5mm 0", pc) is not None)

# ---- lietotne ----
if len(sys.argv) > 1:
    from playwright.sync_api import sync_playwright  # noqa: E402
    import qa  # noqa: E402

    BASE = sys.argv[1].rstrip("/")
    PAGES = [("ru-iast", s) for s in ("offering-bhoga", "daily-duties-brahma-muhurta", "mangalacarana", "yamunastaka", "kartika-bhajans", "introduction", "jhulana-yatra-bhajans", "mangala-arati-songs", "gaura-arati-songs", "maha-abhiseka", "daily-deity-schedule", "arcana-procedure", "arcana-sri-guru")] + \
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
    LIST_JS = r"""([first, last]) => {
      const el = [...document.querySelectorAll('.sanskrit')].find(e => e.textContent.trim().startsWith(first) && e.textContent.includes(last));
      if (!el) return {err: 'nav'};
      const cs = getComputedStyle(el), art = el.closest('.reader-article').getBoundingClientRect(), r = el.getBoundingClientRect();
      const lefts = [];
      for (const p of el.querySelectorAll('p')) for (const n of p.childNodes) {
        if (n.nodeType !== 3 || !n.textContent.trim()) continue;
        const rg = document.createRange(); rg.setStart(n, 0); rg.setEnd(n, 1); lefts.push(rg.getClientRects()[0].left);
      }
      const h = [...document.querySelectorAll('h2.subchapter-title')].find(x => /Предложение маха-прасада|Предложите маха-прасад|Offer mah/.test(x.textContent));
      return {ml: el.classList.contains('mantra-list'), disp: cs.display, ta: cs.textAlign, nlines: lefts.length, spread: Math.max(...lefts) - Math.min(...lefts), off: (r.left + r.right) / 2 - (art.left + art.right) / 2, right: r.right, vw: innerWidth, w: r.width, aw: art.width,
              gap: h ? h.nextElementSibling.getBoundingClientRect().top - h.getBoundingClientRect().bottom : null};
    }"""
    # msg 11060: seši saraksti — (lapa, pirmā rinda, pēdējās rindas fragments, rindu skaits)
    LISTS = [("daily-deity-schedule", "idaṁ ācamanīyaṁ aiṁ gurave namaḥ", "ācamanīyaṁ", 3), ("daily-deity-schedule", "eṣa danta-kāṣṭhaḥ aiṁ gurave namaḥ", "danta-kāṣṭhaḥ", 3),
             ("arcana-procedure", "idaṁ mahā-prasādaṁ nirmālyādikam aiṁ śrī gurave namaḥ", "nirmālyādikam", 7), ("arcana-sri-guru", "idaṁ naivedyaṁ aiṁ gurave namaḥ", "naivedyaṁ", 3),
             ("arcana-sri-guru", "idaṁ tāmbūlaṁ aiṁ gurave namaḥ", "tāmbūlaṁ", 3), ("offering-bhoga", "idaṁ mahā-prasādaṁ aiṁ gurave namaḥ", "sarva-vrajavāsībhyo", 7)]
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
        return {ml: e.classList.contains("mantra-list"), c: e.className.toString().slice(0, 40), w: +cs.fontWeight, col: cs.color, ta: cs.textAlign, t: e.textContent.slice(0, 20)};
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
                        if theme == "light" and lang == "ru-iast":
                            for ls, first, last, nl in [x for x in LISTS if x[0] == slug]:
                                L = pg.evaluate(LIST_JS, [first, last])
                                check(dev, f"{tag}: msg 11060 mantru saraksts «{first[:22]}…» — bloks (display:table), {nl} rindas, sākumi vienā līnijā (≤ 1 px), bloks lapas vidū (≤ 3 px)",
                                      not L.get("err") and L["ml"] and L["disp"] == "table" and L["ta"] == "left" and L["nlines"] == nl and L["spread"] <= 1 and abs(L["off"]) <= 3, L)
                                check(dev, f"{tag}: msg 11060 «{first[:22]}…» garā rinda neiziet ārpus ekrāna", not L.get("err") and L["right"] <= L["vw"], L)
                        if slug == "offering-bhoga" and theme == "light" and lang == "ru-iast":
                            check(dev, f"{tag}: msg 11063 atstarpe zem apakšnodaļas nosaukuma ≥ 28 px (bija 16)", (lambda L: not L.get("err") and L["gap"] is not None and L["gap"] >= 28)(pg.evaluate(LIST_JS, LISTS[-1][1:3])), "gap")
                        sk = d["sk"]
                        if slug != "introduction":
                            check(dev, f"{tag}: ir šlokas/mantras", len(sk) > 0, len(sk))
                        check(dev, f"{tag}: visas šlokas/mantras ({len(sk)}) font-weight 700", all(s["w"] >= 700 for s in sk), [(s["c"], s["w"]) for s in sk if s["w"] < 700][:3])
                        if theme == "light":
                            check(dev, f"{tag}: gaišajā tēmā šlokas melnas #1a1a1a", all(s["col"] == "rgb(26, 26, 26)" for s in sk), [(s["c"], s["col"]) for s in sk if s["col"] != "rgb(26, 26, 26)"][:3])
                        else:
                            check(dev, f"{tag}: šlokas tēmas pamatteksta krāsā ({d['fg']})", all(s["col"] == d["fg"] for s in sk), [(s["c"], s["col"]) for s in sk if s["col"] != d["fg"]][:3])
                        mb = [s for s in sk if "mantra-block" in s["c"]]
                        blk_sk = [x for x in sk if ("sanskrit" in x["c"] or "mood-verse-sa" in x["c"]) and not x["ml"]]  # mantra-list = msg 11060: block centred, rows on one left line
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
