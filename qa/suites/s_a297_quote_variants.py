#!/usr/bin/env python3
"""A297 — Satkirti msg 12206 (31.12.2026), burtiski: «пересказ… лучше тоже его держать, он как бы входит в книгу… в любой момент можешь ее поставить…
есть пересказ, есть цитата».

Drukas PDF (scripts/formats/build_formats.py --quotes; lietotne un EPUB — neskarti), pārslēgs «Слова Гурудева»:
  current (noklusējums) = kā bija fe1fd1c: pirmais citāts nodaļā, pārējie beigu sadaļā;
  retell = 7. nodaļā (offering-bhoga) pārstāsts «Настроение Гурудева» (data/pereskaz.ru.json, cdec98d izskats) rāmju vietā, piecas rindkopas izlaistas,
           citāti beigu sadaļā; pārējās sadaļas kā current; norādījums ar «:» turas kopā ar nākamo mantru;
  first = tikai pirmais citāts, bez beigu sadaļas; all = visi citāti nodaļā savā vietā, bez beigu sadaļas; none = bez citātiem un beigu sadaļas.
usage: python s_a297_quote_variants.py [<fe1fd1c.pdf> <current.pdf> ...]   (PDF pāri: teksts un lappušu skaits vienādi; bez PDF — tikai HTML pārbaude)"""
import importlib.util
import json
import re
import subprocess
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
    t = re.sub(r"<[^>]*>", "", h).replace("⟦", "").replace("⟧", "")   # (soft hyphens, word joiners and no-break spaces come from the print HTML)
    return " ".join(t.replace("­", "").replace("⁠", "").replace(" ", " ").split())


# (a) current = fe1fd1c: the same HTML as the code of fe1fd1c gives (the data are read from this checkout in both)
tmp = REPO / "scripts" / "formats" / "_bf_base_a297.py"
try:
    src = subprocess.run(["git", "-C", str(REPO), "show", "fe1fd1c:scripts/formats/build_formats.py"], capture_output=True, text=True, check=True).stdout
    tmp.write_text(src, encoding="utf-8")
    base = load(tmp, "bf_a297_base")
    for lang in ("ru-iast", "en"):
        h0 = base.print_html(base.Edition(lang), furl)
        _, h1 = html_of(lang, "current")
        check(f"{lang}: --quotes current = fe1fd1c (drukas HTML identisks)", h0 == h1, (len(h0), len(h1)))
        h2 = bf.print_html(bf.Edition(lang), furl)
        check(f"{lang}: bez parametra = current (vecais ceļš)", h2 == h1)
except Exception as e:  # noqa: BLE001
    check("fe1fd1c būves kods pieejams (git show)", False, e)
finally:
    tmp.unlink(missing_ok=True)

# (b) retell
rd = json.loads((REPO / "data" / "pereskaz.ru.json").read_text(encoding="utf-8"))
rt = rd["sections"]["offering-bhoga"]
try:
    src95 = subprocess.run(["git", "-C", str(REPO), "show", "cdec98d:scripts/formats/build_formats.py"], capture_output=True, text=True, check=True).stdout
    m = re.search(r"^PERESKAZ_A295 = (\[.*?^\])", src95, re.S | re.M)
    check("pārstāsts data/pereskaz.ru.json = cdec98d burtiski (7 rindkopas)", m and eval(m.group(1)) == rt["paragraphs"] and len(rt["paragraphs"]) == 7)
except subprocess.CalledProcessError:
    check("cdec98d pieejams salīdzināšanai", False)
check("piecas izlaižamās rindkopas", len(rt["drop_prefixes"]) == 5)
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
# direct quotes in the appendix: all `more` of the three blocks; the references of the appendix point to existing anchors
ap_c = h_c[h_c.index('id="ap"'):h_c.index('id="ix"')]
ap_r = h_r[h_r.index('id="ap"'):h_r.index('id="ix"')]
check("retell: beigu sadaļa (citāti) tāda pati kā current", ap_c == ap_r and len(ed_r.appendix) == len(ed_c.appendix) > 0, (len(ed_r.appendix), len(ed_c.appendix)))
refs = set(re.findall(r'href="#(m\d+)"', h_r))
ids = set(re.findall(r'id="(m\d+)"', h_r))
check("retell: atsauces uz izņemtajiem rāmjiem nav lauztas (visi #mN enkuri ir)", refs and refs <= ids, sorted(refs - ids))
mid7 = {mid for mid, si, sj, b in ed_r.appendix if si == sid}
check("retell: 7. nodaļas citāti ir beigu sadaļā (2 bloki: sākums, 7.7)", len(mid7) == 2 and all(f'id="{m_}"' in h_r for m_ in mid7), mid7)
# the other sections as in current
others_ok = all(chapter(h_r, i).replace("instr kp", "instr") == chapter(h_c, i) for i in range(len(ed_r.book["sections"])) if i != sid and f'<section class="chap" id="s{i}">' in h_r)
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
        check(f"PDF {Path(b).name}: lappušu skaits = fe1fd1c ({len(da)})", len(da) == len(db), (len(da), len(db)))
        check(f"PDF {Path(b).name}: teksts = fe1fd1c (katra lappuse)", ta == tb, [i + 1 for i, (x, y) in enumerate(zip(ta, tb)) if x != y][:10])
print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if results and all(results) else 1)
