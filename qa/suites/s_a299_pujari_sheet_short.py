"""А299, S msg 12305 (31.12.2026), burtiski: «памятка пуджари должна быть… в конце главы… полная одна и короткая… в приложении должен быть отдельный пункт:
памятка пуджари, короткая и полная».
Pieņemšana: 7. nodaļā «Предложение бхоги» — 7.10 «Памятка пуджари — полная» (id pujari-sheet; saturs nemainīts, EN «Pūjārī’s Quick Reference — full») un tūlīt aiz tās
PĒDĒJĀ 7.11 «Памятка пуджари — короткая» (id pujari-sheet-short; EN «… — short»): sešas rindas (Подготовка, Гурудев, Божества, Предложение, После предложения, Махапрасад),
saturs burtiski pēc «А281 Памятка пуджари — короткая, версия 10» (S apstiprināts); katra sadaļa vienā rindkopā, nosaukums trekns kursīvs ar kolu, teksts parastā svarā 400,
atdalītājs «·», bez lodītēm, līnija lūst tikai pie «·» (vienība nedalāma); ru, ru-iast, en (en: IAST, «close/open the curtain»); lietotne, druka, EPUB (viens kods);
drukā 7.11 seko tūlīt aiz 7.10 (nesāk jaunu lapu); 7.10 izskats nemainās. «Содержание» (lietotnē, drukā) ģenerē no datiem — arī 7.11.
# tehniskais slieksnis Lipikāra, nav S noteikums: bloka lauks `compact: true` (esošajā «checklist» blokā), apakšnodaļas id «pujari-sheet-short», CSS klašu nosaukumi.
usage: python s_a299_pujari_sheet_short.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

# v10 saturs (IAST; «A» = parasts teksts, kas tāds paliek visās valodās): (RU, EN, [vienības])
PARTS = [
    ("Подготовка", "Preparation", ["ācamana", "mānasa-snāna", "praṇāma", ("закрыть занавес", "close the curtain"), "puṣpa-śuddhi-mantra"]),
    ("Гурудев", "Gurudeva", ["eṣa puṣpāñjaliḥ", "idaṁ āsanaṁ", "svāgataṁ", "etat pādyaṁ", "idaṁ ācamanīyaṁ"]),
    ("Божества", "Deities", ["veṇu", "eṣa puṣpāñjaliḥ", "idaṁ āsanaṁ", "svāgataṁ", "etat pādyaṁ", "idaṁ ācamanīyaṁ"]),
    ("Предложение", "Offering", ["idaṁ naivedyaṁ", "gopāla-mantra", "kāma-gāyatrī", "gaura-gāyatrī"]),
    ("После предложения", "After the offering", ["idaṁ ācamanīyaṁ", "idaṁ tāmbūlaṁ", "idaṁ āsanaṁ", "veṇu"]),
    ("Маха-прасад", "Mahā-prasād", ["idaṁ mahā-prasādaṁ", "idaṁ ācamanīyaṁ", "idaṁ āsanaṁ", ("открыть занавес", "open the curtain")]),
]
# ru.json: nosaukumi kirilicē bez diakritikas kā 7.10 («Гопала-мантра», «ачамана»), mantru fragmenti — kā 7.1–7.10 mantrās (kirilica ar diakritiku)
RU_NAMES = {"ācamana": "ачамана", "mānasa-snāna": "манаса-снана", "praṇāma": "пранама", "puṣpa-śuddhi-mantra": "пушпа-шуддхи-мантра", "veṇu": "вену",
            "gopāla-mantra": "гопала-мантра", "kāma-gāyatrī": "кама-гаятри", "gaura-gāyatrī": "гаура-гаятри"}
TITLE = {"ru": "Памятка пуджари — полная", "en": "Pūjārī’s Quick Reference — full"}
TITLE_SHORT = {"ru": "Памятка пуджари — короткая", "en": "Pūjārī’s Quick Reference — short"}


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def load(fn):
    return json.load(open(os.path.join(DATA, fn), encoding="utf-8"))


def chapter(d):
    return [s for s in d["sections"] if s["id"] == "offering-bhoga"][0]


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def cyr_words(iast_ch, ru_ch):
    """IAST -> kirilica vārdu karte no 7.1–7.8 mantrām."""
    m = {}
    for xa, xb in zip(iast_ch["subsections"], ru_ch["subsections"]):
        va = [c for c in xa["content"] if c["type"] == "verse"]
        vb = [c for c in xb["content"] if c["type"] == "verse"]
        for p, q in zip(va, vb):
            for u, v in zip(p["sanskrit"].split("\n"), q["sanskrit"].split("\n")):
                for x, y in zip(u.split(), v.split()):
                    m[x] = y
    return m


CY = cyr_words(chapter(load("book.ru-iast.json")), chapter(load("book.ru.json")))


def unit(u, lang):
    if isinstance(u, tuple):
        return u[1] if lang == "en" else u[0]
    if lang == "ru":
        return "⟦" + (RU_NAMES[u] if u in RU_NAMES else " ".join(CY[w] for w in u.split())) + "⟧"
    return "⟦" + u + "⟧"


for fn, lang in (("book.ru.json", "ru"), ("book.ru-iast.json", "ru-iast"), ("book.json", "en")):
    d = load(fn)
    subs = chapter(d)["subsections"]
    ids = [s["id"] for s in subs]
    check(fn, "7.10 «pujari-sheet», tūlīt aiz tās PĒDĒJĀ 7.11 «pujari-sheet-short»; kopā 11 apakšnodaļas", len(subs) == 11 and ids[-3:] == ["explanations", "pujari-sheet", "pujari-sheet-short"], ids)
    if ids[-2:] != ["pujari-sheet", "pujari-sheet-short"]:
        continue
    tk = "en" if lang == "en" else "ru"
    full, short = subs[-2], subs[-1]
    check(fn, f"7.10 nosaukums «{TITLE[tk]}»", full["title"] == TITLE[tk], full["title"])
    check(fn, f"7.11 nosaukums «{TITLE_SHORT[tk]}»", short["title"] == TITLE_SHORT[tk], short["title"])
    check(fn, "7.10 saturs nemainīts: 6 «checklist» + beigu teksts, bez «compact»", [b["type"] for b in full["content"]] == ["checklist"] * 6 + ["text"] and not any(b.get("compact") for b in full["content"]))
    blocks = short["content"]
    check(fn, "7.11: tieši 6 «checklist» bloki ar compact: true (sešas rindas), nekā cita", len(blocks) == 6 and all(b.get("type") == "checklist" and b.get("compact") is True for b in blocks), [(b.get("type"), b.get("compact")) for b in blocks])
    check(fn, "7.11 sadaļu nosaukumi kā v10 (EN — kā esošajā EN 7.10)", [b.get("title") for b in blocks] == [p[1 if lang == "en" else 0] for p in PARTS], [b.get("title") for b in blocks])
    for part, b in zip(PARTS, blocks):
        want = " · ".join(unit(u, lang) for u in part[2])
        check(fn, f"«{part[1 if lang == 'en' else 0]}»: vienības burtiski kā v10, atdalītājs « · »", b.get("content") == want, f"{b.get('content')!r} != {want!r}")
    check(fn, "7.11 saturā nav rindu pārnesumu (katra sadaļa vienā rindkopā)", all("\n" not in b.get("content", "") for b in blocks))

# lietotne
bk = read("lib/book.ts")
check("book.ts", "bloka lauks `compact` aprakstīts «checklist» blokam", re.search(r"compact\??:\s*boolean", bk) is not None)
check("book.ts", "compactItems(): vienības pa « · » (kopīga loģika ar druku)", "export function compactItems" in bk)
sc = read("components/SectionContent.tsx")
m = re.search(r'case "checklist":(.*?)\n    case "list":', sc, re.S)
body = m.group(1) if m else ""
check("SectionContent.tsx", "«checklist» + compact: atsevišķs zars ar compactItems, nosaukums + kols", "item.compact" in body and "compactItems" in body and "checklist-compact" in body and "{\":\"}" in body.replace(" ", ""))
cpart = body.split("item.compact", 1)[1].split("className=\"checklist\">", 1)[0] if "item.compact" in body else ""
check("SectionContent.tsx", "compact zarā nav lodīšu (&bull;) un nav role=list", "&bull;" not in cpart and 'role="list"' not in cpart, cpart[:200])
css = read("app/globals.css")
m = re.search(r"\.checklist-compact-title[^{]*\{([^}]*)\}", css)
check("globals.css", "compact: sadaļas nosaukums trekns kursīvs (700 + italic)", bool(m) and "italic" in m.group(1) and re.search(r"font-weight:\s*700", m.group(1)) is not None, m and m.group(1))
m = re.search(r"\.checklist-compact \.sa-inline[^{]*\{([^}]*)\}", css)
check("globals.css", "compact: teksts svars 400, vienība nedalāma (white-space)", bool(m) and re.search(r"font-weight:\s*400\b", m.group(1)) is not None, m and m.group(1))
m = re.search(r"\.checklist-compact-item[^{]*\{([^}]*)\}", css)
check("globals.css", "compact: vienība white-space: nowrap (lūst tikai pie «·»)", bool(m) and "nowrap" in m.group(1), m and m.group(1))
m = re.search(r"\.checklist-compact-sep[^{]*\{([^}]*)\}", css)
check("globals.css", "compact: atdalītājs «·» tievs (400)", bool(m) and re.search(r"font-weight:\s*400\b", m.group(1)) is not None, m and m.group(1))
m = re.search(r"\.checklist\.checklist-compact \+ \.checklist\.checklist-compact\s*\{([^}]*)\}", css)
check("globals.css", "compact: mazas atstarpes starp rindām ar var(--space-…)", bool(m) and "var(--space-" in m.group(1), m and m.group(1))

# druka / EPUB
bf = read("scripts/formats/build_formats.py")
check("build_formats.py", "druka/EPUB: «sheet» (jauna lapa) tikai ne-compact checklistam — 7.11 seko tūlīt aiz 7.10", re.search(r'sheet = " sheet" if .*checklist.*compact', bf) is not None or re.search(r'sheet = " sheet" if .*compact', bf) is not None)
sys.path.insert(0, os.path.join(ROOT, "scripts", "formats"))
try:
    sys.dont_write_bytecode = True
    import build_formats as bfm  # noqa: E402
    check("build_formats.py", "compact_items() = vienības pa « · »", bfm.compact_items("⟦a b⟧ · c d · ⟦e⟧") == ["⟦a b⟧", "c d", "⟦e⟧"], bfm.compact_items("⟦a b⟧ · c d · ⟦e⟧"))
    for lang in ("ru", "ru-iast", "en"):
        ed = bfm.Edition(lang, include_app_only=True)   # A259c: karte ir tikai lietotnē; renderējam ar karogu izslēgtu
        sec = [s for s in ed.book["sections"] if s["id"] == "offering-bhoga"][0]
        sub = [x for x in sec["subsections"] if x["id"] == "pujari-sheet-short"][0]
        htm = [ed.block_html(b, False) for b in sub["content"]]
        check(f"druka {lang}", "6 compact bloki, katrs viena rindkopā ar nosaukumu (trekns kursīvs, kols) un nedalāmām vienībām", len(htm) == 6 and all(h.startswith('<div class="cl cl-c">') and h.count("<p") == 1 and 'class="clt"' in h and "cl-i" in h for h in htm), htm[:1])
        check(f"druka {lang}", "nav lodīšu (.cl-r) un nav <h3>", all("cl-r" not in h and "<h3" not in h for h in htm))
        first = htm[0]
        check(f"druka {lang}", "pirmā rinda: nosaukums + «:» + atdalītāji «·» starp vienībām (4 atdalītāji; A305: + praṇāma)", first.count('class="cl-s"') == 4 and re.search(r"<b class=\"clt\">[^<]*:</b>", first) is not None, first)
        full = [x for x in sec["subsections"] if x["id"] == "pujari-sheet"][0]
        check(f"druka {lang}", "7.10 bloks bez izmaiņām (cl ar h3, cl-r)", ed.block_html(full["content"][0], False).startswith('<div class="cl"><h3>'))
        # EPUB: tas pats block_html (epub=True) ģenerē to pašu bloku
        check(f"EPUB {lang}", "EPUB bloks = druka (viens kods)", [ed.block_html(b, True) for b in sub["content"]] == htm)
        toc_ids = [(si, sj) for si, s in enumerate(ed.book["sections"]) if s["id"] == "offering-bhoga" for sj, x in enumerate(s["subsections"]) if x["id"].startswith("pujari-sheet")]
        check(f"druka {lang}", "7.10 un 7.11 ir saturā (ed.label)", len(toc_ids) == 2 and all(re.match(r"\d+\.1[01]\b", ed.label(si, sj)) for si, sj in toc_ids), [ed.label(si, sj) for si, sj in toc_ids])
except Exception as e:  # noqa: BLE001
    check("build_formats.py", "importējams un 7.11 renderējams", False, repr(e))
m = re.search(r"\.cl-c\s*\{([^}]*)\}", bf)
check("build_formats.py", "druka: compact rindkopa — mazas atstarpes (margin)", bool(m) and "margin" in m.group(1), m and m.group(1))
m = re.search(r"\.cl-c \.clt\s*\{([^}]*)\}", bf)
check("build_formats.py", "druka: nosaukums trekns kursīvs", bool(m) and "italic" in m.group(1) and re.search(r"font-weight:\s*(700|bold)", m.group(1)) is not None, m and m.group(1))
m = re.search(r"\.cl-i\s*\{([^}]*)\}", bf)
check("build_formats.py", "druka: vienība white-space: nowrap", bool(m) and "nowrap" in m.group(1), m and m.group(1))
m = re.search(r"\.cl-c b\.sa[^{]*\{([^}]*)\}", bf) or re.search(r"\.cl-r b\.sa, \.cl-c b\.sa\s*\{([^}]*)\}", bf)
check("build_formats.py", "druka/EPUB: compact teksta svars 400 (b.sa)", bool(m) and re.search(r"font-weight:\s*400\b", m.group(1)) is not None, m and m.group(1))
check("build_formats.py", "druka: 7.10 sākas jaunā lapā kā līdz šim (.subsec.sheet)", len(re.findall(r"\.subsec\.sheet\s*\{[^}]*break-before: page", bf)) == 2)

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
# rakstība vienādota A294c: sagaidāmajās grāmatas vērtībās «маха-прасад» (ar defisi, pēc Vedabase RU / «Арчана-дипика» RU); S burtiskie citāti docstringā — oriģinālā rakstībā
