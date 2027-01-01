#!/usr/bin/env python3
"""A297 — Satkirti msg 12206 (31.12.2026), burtiski: «пересказ… лучше тоже его держать, он как бы входит в книгу… в любой момент можешь ее поставить…
есть пересказ, есть цитата».

Drukas PDF (scripts/formats/build_formats.py --quotes; lietotne un EPUB — neskarti), pārslēgs «Слова Гурудева»:
  current (noklusējums) = kā bija: pirmais citāts nodaļā, pārējie beigu sadaļā;
  retell = 7. nodaļā (offering-bhoga) pārstāsts «Настроение Гурудева» (data/pereskaz.ru.json) rāmju vietā, piecas rindkopas izlaistas,
           citāti beigu sadaļā; pārējās sadaļas kā current; norādījums ar «:» turas kopā ar nākamo mantru;
  first = tikai pirmais citāts, bez beigu sadaļas; all = visi citāti nodaļā savā vietā, bez beigu sadaļas; none = bez citātiem un beigu sadaļas.
usage: python s_a297_quote_variants.py [<fe1fd1c.pdf> <current.pdf> ...]   (izvēles PDF pāri <vecā būve> <current>: teksts un lappušu skaits vienādi; bez PDF — tikai HTML pārbaude)"""
import importlib.util
import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
results = []


def check(name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {'' if ok else str(info)[:400]}", flush=True)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


bf = load(REPO / "scripts" / "formats" / "build_formats.py", "bf_a297")
furl = {k: "x.ttf" for k in ("regular", "bold", "italic", "bolditalic")}


def html_of(lang, mode=None):
    ed = bf.Edition(lang)
    if mode:
        ed.set_quotes(mode)   # (krīt, ja nav pārslēga)
    return ed, bf.print_html(ed, furl)


def frames(html):
    body = html[html.index("<body>"):]
    return len(re.findall(r'<div class="mood[ "]', body))


def flat(h):
    t = re.sub(r"<[^>]*>", "", re.sub(r"</p>|<br/>", " ", h)).replace("⟦", "").replace("⟧", "")   # (soft hyphens, word joiners and no-break spaces come from the print HTML)
    return " ".join(t.replace("­", "").replace("⁠", "").replace(" ", " ").split())


# (a) permanent: without the parameter = --quotes current (identical HTML), and current has no trace of the retelling (text, RETELL_CSS, «instr kp»)
for lang in ("ru-iast", "en"):
    _, h1 = html_of(lang, "current")
    h2 = bf.print_html(bf.Edition(lang), furl)
    check(f"{lang}: bez parametra = --quotes current (drukas HTML identisks)", h2 == h1, (len(h2), len(h1)))
    check(f"{lang}: current nav pārstāsta, RETELL_CSS un «instr kp»", "pr-l" not in h1 and ".mood.pr" not in h1 and "instr kp" not in h1 and 'class="mood pr"' not in h1)
    check(f"{lang}: bez parametra Edition.quotes = current", bf.Edition(lang).quotes == "current")

# (b) retell
rd = json.loads((REPO / "data" / "pereskaz.ru.json").read_text(encoding="utf-8"))
rt = rd["sections"]["offering-bhoga"]
RETELL_SHA = "63cde8717f8e04e9026f5d4d5c7a419a950a14666efc9fd3acb8a478a256c789"   # A322 (S 12875 «Годится, маха прасад»): 7th paragraph + sentence «Маха-прасад — нектар уст Кришны… ему служат.» (was 349f6c1a…)   # sha256 of "\n".join(paragraphs): the text S approved (A295 sample) + spelling only: A294c (S 12738: маха-прасад, прасадом) and A314 (S 12747: Vedabase RU/BBT: хари-катху, иштадева, махабхавы, Вриндадеви, Лакшмидеви; old 4d3ffbdc…)
check("pārstāsts data/pereskaz.ru.json: 7 rindkopas, sha256 = apstiprinātais teksts", len(rt["paragraphs"]) == 7 and hashlib.sha256("\n".join(rt["paragraphs"]).encode()).hexdigest() == RETELL_SHA)
check("izlaižamā rindkopa viena (A304: 4 noteikumi pārcelti uz 7.9)", len(rt["drop_prefixes"]) == 1)
ed_c, h_c = html_of("ru-iast", "current")
ed_r, h_r = html_of("ru-iast", "retell")
sid = next(i for i, s in enumerate(ed_r.book["sections"]) if s["id"] == "offering-bhoga")


def chapter(h, si):
    a = h.index(f'<section class="chap" id="s{si}">')
    nxt = re.search(r'<section class="(?:chap|part|ap)[ "]', h[a + 10:])
    return h[a:a + 10 + nxt.start()] if nxt else h[a:]


c7r, c7c = chapter(h_r, sid), chapter(h_c, sid)
t7 = flat(c7r)
pos = [t7.find(flat(x)) for x in rt["paragraphs"]]
check("retell: 7. nodaļā «Настроение Гурудева» un visas 7 rindkopas burtiski, secībā", "Настроение Гурудева" in t7 and all(p >= 0 for p in pos) and pos == sorted(pos), pos)
first_pos = c7r.find('<p class="pr-l">')
check("retell: pārstāsts nodaļas sākumā (pirms pirmās apakšnodaļas)", 0 < first_pos < c7r.find('<section class="subsec'), first_pos)
gone = [pre for pre in rt["drop_prefixes"] if pre.replace("⟦", "").replace("⟧", "") in t7]
check("retell: piecas izlaistās rindkopas 7. nodaļā nav", not gone, gone)
check("retell: current 7. nodaļā tās ir (kontrole)", all(pre.replace("⟦", "").replace("⟧", "") in flat(c7c) for pre in rt["drop_prefixes"]))
n_fr = len(re.findall(r'<div class="mood[ "]', c7r))
check("retell: 7. nodaļā rāmju «Слова Гурудева» nav, ir tikai pārstāsts (mood pr)", n_fr == 1 and 'class="mood pr"' in c7r, n_fr)
check("retell: nodaļas stils klasē, ne inline (style= nav)", "style=" not in c7r)
# direct quotes in the appendix: for the sections with a retelling ALL quotes of each block (the first one, then `more`); the rest of the appendix = current
ap_c = h_c[h_c.index('id="ap"'):h_c.index('id="ix"')]
ap_r = h_r[h_r.index('id="ap"'):h_r.index('id="ix"')]
refs = set(re.findall(r'href="#(m\d+)"', h_r))
ids = set(re.findall(r'id="(m\d+)"', h_r))
check("retell: atsauces uz izņemtajiem rāmjiem nav lauztas (visi #mN enkuri ir)", refs and refs <= ids, sorted(refs - ids))
blocks7 = [(n, b) for n, (si, sj, b) in enumerate(
    (si_, sj_, b_) for si_, s_ in enumerate(ed_r.book["sections"]) for sj_, nd in [(None, s_)] + list(enumerate(s_.get("subsections", [])))
    for b_ in nd.get("content", []) if b_.get("type") == "mood" and si_ == sid)]
mid7 = {ed_r.mood_ids[id(b)] for _, b in blocks7}
check("retell: 7. nodaļā 3 rāmji (sākums, 7.4, 7.7), visiem ir enkurs un ieraksts beigu sadaļā", len(blocks7) == 3 and all(m_ in ids for m_ in mid7) and mid7 <= {m_ for m_, *_ in ed_r.appendix}, mid7)
txt_ap = flat(ap_r)
bad = []
for n, b in blocks7:
    for k, q in enumerate([b] + b.get("more", [])):
        t = " ".join((q.get("translation") or q.get("quote", "")).split("\n\n"))
        c = txt_ap.count(flat(t))
        if c != 1:
            bad.append((n, k, c))
check("retell: 7. nodaļas trīs bloku VISI citāti (pirmais + more, arī 7.4 bez more) beigu sadaļā, katrs tieši vienreiz", not bad and sum(1 + len(b.get("more", [])) for _, b in blocks7) == 9, bad)   # 4 + 1 + 4 (A322, S 12872: 7.7 +CA 452; was 3)
# the order in a block: first quote, then `more`
ap7 = [x for x in ap_r.split('<div class="ap-block">') if any(f'href="#{m_}"' in x for m_ in mid7)]
order_ok = len(ap7) == 3
for (_, b), blk_html in zip(blocks7, sorted(ap7, key=lambda x: min(int(m_[1:]) for m_ in re.findall(r'href="#(m\d+)"', x)))):
    qs = [flat(" ".join((q.get("translation") or q.get("quote", "")).split("\n\n"))) for q in [b] + b.get("more", [])]
    ft = flat(blk_html)
    pos_q = [ft.find(q) for q in qs]
    order_ok = order_ok and all(p_ >= 0 for p_ in pos_q) and pos_q == sorted(pos_q)
check("retell: bloka citāti beigu sadaļā sākotnējā secībā (pirmais, tad more)", order_ok)


# A308 (S 12592): the retelling is now in 16 sections (data/pereskaz.ru.json), not only offering-bhoga: «the rest» = the sections WITHOUT a retelling (A311b: the test had gone stale)
retold_si = {i for i, s_ in enumerate(ed_r.book["sections"]) if s_["id"] in rd["sections"]}
mid_retold = {ed_r.mood_ids[id(b_)] for i in retold_si for nd in [ed_r.book["sections"][i]] + list(ed_r.book["sections"][i].get("subsections", []))
              for b_ in nd.get("content", []) if b_.get("type") == "mood"}


def ap_blocks(ap):
    return [x for x in ap.split('<div class="ap-block">')[1:] if not any(f'href="#{m_}"' in x for m_ in mid_retold)]


n_ap_r = len(ap_r.split('<div class="ap-block">')) - 1
check("retell: pārējās beigu sadaļas daļas (nodaļu bloki bez pārstāsta) = current; beigu sadaļā ir VISI pārstāstīto nodaļu bloki + bloki ar more citur",
      ap_blocks(ap_c) == ap_blocks(ap_r) and n_ap_r == len(mid_retold) + len(ap_blocks(ap_r)) and len(mid_retold) > 30, (len(ap_blocks(ap_c)), len(ap_blocks(ap_r)), n_ap_r, len(mid_retold)))   # A308: after A308 all blocks with more are in retold chapters, so «the rest» is 0 = 0
check("retell: current beigu sadaļā 7. nodaļas bloks bez more (7.4) nav", len([x for x in ap_c.split('<div class="ap-block">') if any(f'href="#{m_}"' in x for m_ in mid7)]) == 2)
toc_ok = 'href="#ap"' in h_r and 'id="ap"' in h_r
check("retell: beigu sadaļa ir saturā", toc_ok)
# the other sections as in current
others_ok = all(chapter(h_r, i).replace("instr kp", "instr") == chapter(h_c, i) for i in range(len(ed_r.book["sections"])) if i not in retold_si and f'<section class="chap" id="s{i}">' in h_r)
check("retell: pārējās nodaļas identiskas current", others_ok)
# the instruction with a colon stays with its mantra (only in retell)
kp_r = len(re.findall(r'<p class="instr kp">', h_r))
check("retell: norādījums ar «:» pirms mantras turas kopā (class instr kp), 7.3 «очистите цветы» iekļauts",
      kp_r >= 1 and any("очистите цветы" in flat(x) for x in re.findall(r'<p class="instr kp">(.*?)</p>', h_r, re.S)) and 'instr kp' not in h_c, kp_r)
# EN: nothing to retell → as current; EPUB untouched
_, h_en_c = html_of("en", "current")
_, h_en_r = html_of("en", "retell")
check("en: retell = current (pārstāsta nav)", h_en_c.split("</style>")[-1] == h_en_r.split("</style>")[-1].replace("instr kp", "instr"))
e1 = bf.Edition("ru-iast")
s1 = "".join(e1.section_html(i, x, epub=True) for i, x in enumerate(e1.book["sections"]))
e2 = bf.Edition("ru-iast")
e2.set_quotes("retell")
e2.print_mode = True
s2 = "".join(e2.section_html(i, x, epub=True) for i, x in enumerate(e2.book["sections"]))
e1.print_mode = True
s1 = "".join(e1.section_html(i, x, epub=True) for i, x in enumerate(e1.book["sections"]))
check("EPUB (epub=True) nemainās ar --quotes retell", s1 == s2)

# (c) first / all / none: quote counts from the data
for lang in ("ru-iast", "en"):
    ed0 = bf.Edition(lang)
    blocks = [b for s in ed0.book["sections"] for nd in [s] + s.get("subsections", []) for b in nd.get("content", []) if b.get("type") == "mood"]
    n_b, n_more = len(blocks), sum(len(b.get("more", [])) for b in blocks)
    check(f"{lang}: dati — {n_b} rāmji, {n_more} papildu citāti (kontrole)", n_b > 40 and n_more > 50, (n_b, n_more))
    for mode, want, ap in (("first", n_b, False), ("all", n_b + n_more, False), ("none", 0, False), ("current", n_b + n_more, True), ("retell", None, True)):
        ed, h = html_of(lang, mode)
        body = h[h.index("<body>"):]
        has_ap = 'id="ap"' in body
        n = frames(h)
        if want is not None:
            check(f"{lang}: {mode}: citātu rāmju {want} (nodaļās + beigu sadaļā)", n == want, n)
        check(f"{lang}: {mode}: beigu sadaļa {'ir' if ap else 'nav'} (arī saturā un atsaucēs)",
              has_ap == ap and (('href="#ap"' in body) == ap) and (ap or 'href="#m' not in body), (has_ap, 'href="#ap"' in body))

sys.argv_pdf = sys.argv[1:]
if len(sys.argv_pdf) >= 2:
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz  # type: ignore
    for a, b in zip(sys.argv_pdf[::2], sys.argv_pdf[1::2]):
        da, db = fitz.open(a), fitz.open(b)
        ta = [p.get_text() for p in da]
        tb = [p.get_text() for p in db]
        check(f"PDF {Path(b).name}: lappušu skaits = vecā būve ({len(da)})", len(da) == len(db), (len(da), len(db)))
        check(f"PDF {Path(b).name}: teksts = vecā būve (katra lappuse)", ta == tb, [i + 1 for i, (x, y) in enumerate(zip(ta, tb)) if x != y][:10])
print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if results and all(results) else 1)
