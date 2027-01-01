"""A259 — Satkirti msg 11364, 11367 (29.12.2026), burtiski: «идеально… это пойдёт в эталон книги… добавим подраздел… туда вставляется вот эта наша разработка»;
nosaukums «Памятка пуджари»; tāda apakšnodaļa būs arī citās nodaļās. Avots: «2026.12.29_А259 Предложение бхоги — листок, версия 13» (Satkirti apstiprināts vārds vārdā).
Pieņemšana: 7. nodaļā «Предложение бхоги» jauna PĒDĒJĀ apakšnodaļa 7.10 «Памятка пуджари» (pēc 7.9 «Пояснения»): daļas Подготовка, Гурудев, Божества, Предложение,
После предложения, Махапрасад; mantras, darbības un «3×/1×/8×/10×» kā lapā v13; beigās «Открыть занавес» un «× — количество предложений воды»; ru, ru-iast un en
(en — «Pūjārī’s Quick Reference», daļas un darbības kā EN 7. nodaļā). Mantru teksts burts burtā sakrīt ar 7.1–7.8 mantrām. Izskats pēc lapas: daļas nosaukums tievā kursīvā pa kreisi,
katrai mantrai un darbībai punkts, mantras treknrakstā, darbības un «— 3×» tievā; Гопала-мантра uzreiz zem idaṁ naivedyaṁ, atstarpe pirms Кама-гаятри; atkārtoti lietojams bloks «checklist»
(lietotne un drukas PDF/EPUB).
# tehniskais slieksnis Lipikāra, nav S noteikums: bloka tips «checklist», grupu atdalītājs (tukša rinda), apakšnodaļas id «pujari-sheet»; izskata pārbaude — pēc klasēm/tokeniem.
usage: python s_a259_pujari_sheet.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

NB = " "
# Lapas v13 saturs. Rinda: ("m", mantra IAST (rindas «\n» kā lapā), skaits) vai ("a", RU, EN, skaits). Grupas atdala atstarpe.
PARTS = [
    ("Подготовка", "Preparation", [
        [("m", "oṁ keśavāya namaḥ · oṁ nārāyaṇāya namaḥ · oṁ mādhavāya namaḥ", None),
         ("m", "oṁ apavitraḥ pavitro vā sarvāvasthāṁ gato 'pi vā\nyaḥ smaret puṇḍarīkākṣaṁ sa bāhyābhyantara-śuciḥ\nśrī viṣṇu śrī viṣṇu śrī viṣṇu", None)],
        [("a", "Совершить поклон (вне алтаря)", "Offer obeisances (outside the altar)", None)],   # A305b (S msg 12481): atsevišķa darbība pēc mantras; A321 (S msg 12860): «в скобках обязательно: вне алтаря»
        [("a", "Закрыть занавес", "Close the curtain", None)],
        [("m", "oṁ puṣpe puṣpe mahā-puṣpe supuṣpe puṣpa-sambhave\npuṣpa-cayāvakīrṇe ca huṁ phaṭ svāhā", None)],
    ]),
    ("Гурудев", "Gurudeva", [
        [("m", "eṣa puṣpāñjaliḥ aiṁ gurave namaḥ", None),
         ("m", "idaṁ āsanaṁ aiṁ gurave namaḥ", None),
         ("m", "āvāhayāmi sthāpayāmi prabho kṛpayā svāgataṁ kuru", None),
         ("m", "etat pādyaṁ aiṁ gurave namaḥ", 3),
         ("m", "idaṁ ācamanīyaṁ aiṁ gurave namaḥ", 3)],
    ]),
    ("Божества", "Deities", [
        [("a", "Снять флейту", "Take the flute", None)],
        [("m", "eṣa puṣpāñjaliḥ klīṁ gaurāya svāhā śrīṁ klīṁ rādhā-kṛṣṇābhyāṁ namaḥ", None),
         ("m", "idaṁ āsanaṁ klīṁ gaurāya svāhā śrīṁ klīṁ rādhā-kṛṣṇābhyāṁ namaḥ", None),
         ("m", "āvāhayāmi sthāpayāmi prabho kṛpayā svāgataṁ kuru", None),
         ("m", "etat pādyaṁ klīṁ gaurāya svāhā śrīṁ klīṁ rādhā-kṛṣṇābhyāṁ namaḥ", 3),
         ("m", "idaṁ ācamanīyaṁ klīṁ gaurāya svāhā śrīṁ klīṁ rādhā-kṛṣṇābhyāṁ namaḥ", 3)],
    ]),
    ("Предложение", "Offering", [
        [("m", "idaṁ naivedyaṁ sa-tulasī-pānīya-jalaṁ\nklīṁ gaurāya svāhā śrīṁ klīṁ rādhā-kṛṣṇābhyāṁ namaḥ", None),
         ("a", "Гопала-мантра", "Gopāla-mantra", 8)],
        [("a", "Кама-гаятри", "Kāma-gāyatrī", 10),
         ("a", "Гаура-гаятри", "Gaura-gāyatrī", 10)],
    ]),
    ("После предложения", "After the offering", [
        [("m", "idaṁ ācamanīyaṁ klīṁ gaurāya svāhā śrīṁ klīṁ rādhā-kṛṣṇābhyāṁ namaḥ", 3),
         ("m", "idaṁ tāmbūlaṁ klīṁ gaurāya svāhā śrīṁ klīṁ rādhā-kṛṣṇābhyāṁ namaḥ", 1),
         ("m", "idaṁ āsanaṁ klīṁ gaurāya svāhā śrīṁ klīṁ rādhā-kṛṣṇābhyāṁ namaḥ", None)],
        [("a", "Вернуть флейту", "Return the flute", None)],
        [("m", "eṣa veṇuḥ klīṁ kṛṣṇāya namaḥ", None)],
    ]),
    ("Маха-прасад", "Mahā-prasād", [
        [("m", "idaṁ mahā-prasādaṁ aiṁ gurave namaḥ", 1),
         ("m", "idaṁ mahā-prasādaṁ oṁ sarva-sakhībhyo namaḥ", 1),
         ("m", "idaṁ mahā-prasādaṁ oṁ vṛndāyai namaḥ", 1),
         ("m", "idaṁ mahā-prasādaṁ oṁ paurṇamāsyai namaḥ", 1),
         ("m", "idaṁ mahā-prasādaṁ oṁ sarva-vaiṣṇavebhyo namaḥ", 1),
         ("m", "idaṁ mahā-prasādaṁ oṁ sarva-vaiṣṇavībhyo namaḥ", 1),
         ("m", "idaṁ mahā-prasādaṁ oṁ sarva-vrajavāsībhyo namaḥ", 1),
         ("m", "idaṁ ācamanīyaṁ aiṁ gurave namaḥ", 3),
         ("m", "idaṁ āsanaṁ aiṁ gurave namaḥ", None)],
        [("a", "Открыть занавес", "Open the curtain", None)],
    ]),
]
TITLE = {"ru": "Памятка пуджари — полная", "en": "Pūjārī’s Quick Reference — full"}  # A299 (S msg 12305): «— полная» / «— full»
NOTE = {"ru": "× — количество предложений воды", "en": "× — number of offerings of water"}


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def chapter(d):
    return [s for s in d["sections"] if s["id"] == "offering-bhoga"][0]


def cyr_map(iast_ch, ru_ch):
    """IAST -> kirilica vārdu karte no 7.1–7.8 mantrām (kirilicas grāmatā mantras ir kirilicā, tās pašas kā nodaļā)."""
    m = {}
    for xa, xb in zip(iast_ch["subsections"], ru_ch["subsections"]):
        va = [c for c in xa["content"] if c["type"] == "verse"]
        vb = [c for c in xb["content"] if c["type"] == "verse"]
        for p, q in zip(va, vb):
            for u, v in zip(p["sanskrit"].split("\n"), q["sanskrit"].split("\n")):
                for x, y in zip(u.split(), v.split()):
                    m[x] = y
    return m


def to_cyr(text, m):
    return "\n".join(" ".join(m.get(w, w) if w != "·" else w for w in line.split(" ")) for line in text.split("\n"))


def expected_content(part, lang, m):
    """Gaidāmais bloka `content` no lapas v13: mantras ⟦…⟧, darbības tekstā, « — N×», grupas atdala tukša rinda."""
    groups = []
    for g in part[2]:
        rows = []
        for r in g:
            if r[0] == "m":
                txt = "⟦" + (to_cyr(r[1], m) if lang == "ru" else r[1]) + "⟧"
                n = r[2]
            else:
                txt = r[1] if lang != "en" else r[2]
                n = r[3]
            rows.append(txt + (f"{NB}–{NB}{n}×" if n else ""))   # A259d (S msg 12488): īsāka svītra (en dash), nedalāma abās pusēs
        groups.append("\n".join(rows))
    return "\n\n".join(groups)


def norm_words(s):
    return s.replace("⟦", "").replace("⟧", "").split()


def contains_seq(hay, needle):
    n = len(needle)
    return any(hay[i:i + n] == needle for i in range(len(hay) - n + 1))


a = chapter(json.load(open(os.path.join(DATA, "book.ru-iast.json"), encoding="utf-8")))
ru_ch = chapter(json.load(open(os.path.join(DATA, "book.ru.json"), encoding="utf-8")))
CY = cyr_map(a, ru_ch)

for fn, lang in (("book.ru.json", "ru"), ("book.ru-iast.json", "ru-iast"), ("book.json", "en")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    ch = chapter(d)
    subs = ch["subsections"]
    last = subs[-2]  # A299 (S msg 12305): 7.10 vairs nav pēdējā — aiz tās 7.11 «pujari-sheet-short» (saturu pārbauda s_a299)
    ok_last = last["id"] == "pujari-sheet" and len(subs) == 11 and subs[-3]["id"] == "explanations" and subs[-1]["id"] == "pujari-sheet-short"
    check(fn, "7.10 tūlīt pēc 7.9 «Пояснения», aiz tās tikai 7.11 (id pujari-sheet; A299 msg 12305)", ok_last, [s["id"] for s in subs][-3:])
    if last["id"] != "pujari-sheet":
        check(fn, "7.10 nosaukums", False, last["title"])
        continue
    tkey = "en" if lang == "en" else "ru"
    check(fn, f"7.10 nosaukums «{TITLE[tkey]}»", last["title"] == TITLE[tkey], last["title"])
    blocks = last["content"]
    cl = [b for b in blocks if b.get("type") == "checklist"]
    check(fn, "6 daļas = 6 «checklist» bloki, tad viens beigu teksts «× — …»", len(cl) == 6 and [b["type"] for b in blocks] == ["checklist"] * 6 + ["text"], [b["type"] for b in blocks])
    check(fn, "daļu nosaukumi pēc lapas secībā", [b.get("title") for b in cl] == [p[1 if lang == "en" else 0] for p in PARTS], [b.get("title") for b in cl])
    for part, b in zip(PARTS, cl):
        want = expected_content(part, "en" if lang == "en" else ("ru" if lang == "ru" else "ru-iast"), CY)
        check(fn, f"«{part[1 if lang == 'en' else 0]}»: mantras, darbības, skaitļi un atstarpes kā lapā v13", b.get("content") == want, f"{b.get('content')!r} != {want!r}")
    if blocks and blocks[-1].get("type") == "text":
        check(fn, "beigu rinda «× — …»", blocks[-1].get("content") == NOTE[tkey], blocks[-1].get("content"))
    # mantras burts burtā = 7.1–7.8 mantras (rindu pārnesumi neskaitās)
    verses = [[w for ln in v["sanskrit"].split("\n") for w in ln.split()] for s in subs[:8] for v in s["content"] if v.get("type") == "verse"]
    bad = []
    for b in cl:
        for run in re.findall(r"⟦([^⟦⟧]*)⟧", b.get("content", "")):
            for piece in run.split(" · "):
                for line in piece.split("\n"):
                    w = line.split()
                    if not any(contains_seq(v, w) for v in verses):
                        bad.append(line)
    check(fn, "katra lapas mantras rinda burts burtā ir 7.1–7.8 mantrās", not bad, bad)
    check(fn, "nav ⟦…⟧ ārpus mantrām (darbības un « — N×» ir parasts teksts)", all(not re.search(r"[⟦⟧]", re.sub(r"⟦[^⟦⟧]*⟧", "", b.get("content", ""))) for b in cl))

# bloka tips ir realizēts lietotnē un drukas/EPUB būvē, un ir stils ar dizaina mainīgajiem
def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


sc = read("components/SectionContent.tsx")
check("SectionContent.tsx", "bloks «checklist» ir (daļas virsraksts + rindas, ⟦⟧ treknrakstā)", 'case "checklist"' in sc and "checklistRows" in sc)
css = read("app/globals.css")
m_title = re.search(r"\.checklist-title[^{]*\{([^}]*)\}", css)
check("globals.css", "daļas nosaukums: trekns kursīvs kā īsajā (A321, S msg 12860), pa kreisi", bool(m_title) and "italic" in m_title.group(1) and re.search(r"font-weight:\s*700", m_title.group(1)) and "text-align: left" in m_title.group(1), m_title and m_title.group(1))
# A259c (S msg 12394): atsevišķa «grupu» atstarpe atcelta — viena atstarpe starp visām darbībām (saturs s_a259c), ar dizaina mainīgo
m_gap = re.search(r"\.checklist-rows \.checklist-row \+ \.checklist-row\s*\{([^}]*)\}", css)
check("globals.css", "atstarpe starp darbībām — ar dizaina mainīgo var(--space-…)", bool(m_gap) and "var(--space-" in m_gap.group(1), m_gap and m_gap.group(1))
bf = read("scripts/formats/build_formats.py")
check("build_formats.py", "drukas/EPUB: bloks «checklist» ar «nosaukums nepaliek viens lapas apakšā»", 't == "checklist"' in bf and re.search(r"\.cl h3[^{]*\{[^}]*break-after:\s*avoid", bf) is not None)

# A259 izskata labojumi (koordinatora 29.12): «— 3×» nekad viens jaunā rindā; drukā 7.10 jaunā lapā, daļa netiek pārrauta, mantru rindas sākas vienā x, atstarpe pirms «× — …»
check("book.ts", "«— N×» nedalāms abās pusēs: nedalāma atstarpe pirms svītras, U+2060 aiz tās (lietotne; 31.12 telefonā «–» un «3×» bija dažādās rindās)", '"\\u00a0–\\u2060\\u00a0$1"' in read("lib/book.ts"), "")
sys.path.insert(0, os.path.join(ROOT, "scripts", "formats"))
try:
    import build_formats as bfm  # noqa: E402
    for fn in ("book.ru.json", "book.ru-iast.json", "book.json"):
        sub = [x for x in chapter(json.load(open(os.path.join(DATA, fn), encoding="utf-8")))["subsections"] if x["id"] == "pujari-sheet"]
        rows = [r["text"] for b in (sub[0]["content"] if sub else []) if b.get("type") == "checklist" for r in bfm.checklist_rows(b["content"])]
        counted = [t for t in rows if t.endswith("×")]
        check(fn, "druka/EPUB: visas «— N×» rindas beidzas ar nedalāmu «\u00a0—\u00a0N×»", len(counted) >= 10 and all(re.search(r"\S\u00a0–\u00a0\d+×$", t) for t in counted), [t[-12:] for t in counted])
except Exception as e:  # noqa: BLE001
    check("build_formats.py", "importējams", False, repr(e))
m = re.search(r"\.subsec\.sheet\s*\{([^}]*)\}", bf)
check("build_formats.py", "drukā 7.10 (apakšnodaļa ar checklist) sākas jaunā lapā", 'sheet = " sheet"' in bf and bool(m) and "break-before: page" in m.group(1), m and m.group(1))
check("build_formats.py", "EPUB: arī jauna lapa", len(re.findall(r"\.subsec\.sheet\s*\{[^}]*break-before: page", bf)) == 2)
check("build_formats.py", "daļa netiek pārrauta (.cl break-inside: avoid)", re.search(r"\.cl\s*\{[^}]*break-inside:\s*avoid", bf) is not None)
m = re.search(r"\.cl-r::before\s*\{([^}]*)\}", bf)
check("build_formats.py", "punkts ar fiksētu platumu — visas mantras rindas sākas vienā x", bool(m) and "inline-block" in m.group(1) and re.search(r"width:\s*1\.1em", m.group(1)) and "text-indent: 0" in m.group(1), m and m.group(1))
m = re.search(r"\n\.cl\s*\{[^}]*font-size:\s*(\d+)%", bf)
check("build_formats.py", "drukā bloka burts samazināts ne vairāk kā par 5 % (95–100 %)", bool(m) and 95 <= int(m.group(1)) <= 100, m and m.group(1))
m = re.search(r"\.cl \+ p\s*\{([^}]*)\}", bf)
check("build_formats.py", "drukā maza atstarpe pirms «× — …» (margin-top)", bool(m) and "margin-top" in m.group(1), m and m.group(1))

# А259, S msg 12262/12266 («шрифт сделать простой, не толстый, на мантры»): в памятке мантры — обычный вес 400 (лист, печать, EPUB); в остальной книге вес мантр не меняется
# tehniskais slieksnis Lipikāra, nav S noteikums: svars 400 tiek pārbaudīts pēc CSS noteikumiem (lietotne, drukas/EPUB BASE_CSS)
m = re.search(r"\n\.checklist \.sa-inline\s*\{([^}]*)\}", css)
check("globals.css", "lietotne: checklist mantras svars 400 (msg 12262/12266)", bool(m) and re.search(r"font-weight:\s*400\b", m.group(1)) is not None, m and m.group(1))
m = re.search(r"\n\.cl-r b\.sa\s*\{([^}]*)\}", bf)
check("build_formats.py", "druka/EPUB: .cl-r b.sa svars 400 (msg 12262/12266)", bool(m) and re.search(r"font-weight:\s*400\b", m.group(1)) is not None, m and m.group(1))
# druka un EPUB lieto vienu BASE_CSS; EPUB_CSS neatgriež treknrakstu checklistā
m = re.search(r'EPUB_CSS = """(.*?)"""', bf, re.S)
check("build_formats.py", "EPUB_CSS neatgriež treknrakstu checklist mantrām", bool(m) and not re.search(r"\.cl[^{]*\{[^}]*font-weight:\s*(700|bold|600|500)", m.group(1)), "")
# pārējā grāmata nemainās: parastā mantra/⟦⟧
m = re.search(r"\n\.sa-inline\s*\{([^}]*)\}", css)
check("globals.css", "⟦⟧ .sa-inline pamatsvars joprojām 700", bool(m) and re.search(r"font-weight:\s*700\b", m.group(1)) is not None, m and m.group(1))
m = re.search(r"\n\.reader-article \.sanskrit,\n\.reader-article \.mantra-block\[class\],[^{]*\{([^}]*)\}", css)
check("globals.css", "verse/mantra bloks joprojām 700", bool(m) and re.search(r"font-weight:\s*700\b", m.group(1)) is not None, m and m.group(1))
check("build_formats.py", "druka: b.sa un .verse .sk joprojām 700", re.search(r"\nb\.sa\s*\{[^}]*font-weight:\s*700", bf) is not None and re.search(r"\n\.verse \.sk, \.pv-l\s*\{[^}]*font-weight:\s*700", bf) is not None)
check("build_formats.py", "druka: checklist mantru svars tikai .cl-r (nav globāla b.sa maiņa)", len(re.findall(r"font-weight:\s*400", re.search(r"\nb\.sa\s*\{([^}]*)\}", bf).group(1))) == 0)

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
# rakstība vienādota A294c: sagaidāmajās grāmatas vērtībās «маха-прасад» (ar defisi, pēc Vedabase RU / «Арчана-дипика» RU); S burtiskie citāti docstringā — oriģinālā rakstībā
