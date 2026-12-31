"""А259c, S msg 12394 (31.12.2026), burtiski: «Это годится, полная памятка… Эти памятки в книгу не включаем. В приложение включаем. В книгу не включаем».
Pieņemšana: 7.10 «Памятка пуджари — полная» un 7.11 «— короткая» paliek LIETOTNĒ, bet NEIET drukas PDF un EPUB (ru, ru-iast, en): ne tekstā, ne saturā;
cita apakšnodaļu numerācija nemainās (abas ir 7. nodaļas pēdējās). Viens datu karogs apakšnodaļā `appOnly: true`, ko build_formats.py izlaiž vienā vietā (Edition.__init__).
Lietotnē pilnajā kartītē (7.10) VIENĀDA atstarpe starp visām darbībām (arī tur, kur bija `checklist-gap`), atstarpe pēc daļas nosaukuma kā S apstiprinātajā paraugā
(variants 3, 2,1 mm starp rindām; nosaukuma h3 apakšmala 2,5 mm sakrīt ar rindas 2,1 mm — paraugā redzamā atstarpe; lietotnē tā pati proporcija).
Īsā kartīte izskatā nemainās.
# tehniskais slieksnis Lipikāra, nav S noteikums: karoga nosaukums `appOnly`, CSS atlasītāju nosaukumi, atstarpju vērtības (S paraugs: 2,1 / 0,7 mm).
usage: python s_a259c_pujari_app_only.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []
SHEETS = ("pujari-sheet", "pujari-sheet-short")


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def sec7(book):
    return next(s for s in book["sections"] if s["id"] == "offering-bhoga")


FILES = ("book.ru.json", "book.ru-iast.json", "book.json")
for fn in FILES:
    b = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    subs = sec7(b)["subsections"]
    flagged = [u["id"] for u in subs if u.get("appOnly") is True]
    check(fn, "karogs appOnly: true tieši abām (7.10, 7.11)", flagged == list(SHEETS), flagged)
    allflag = [(s["id"], u["id"]) for s in b["sections"] for u in s.get("subsections", []) if u.get("appOnly") and u["id"] not in SHEETS]
    check(fn, "nevienai citai apakšnodaļai nav appOnly", not allflag, allflag)
    check(fn, "abas paliek datos (lietotnē), 7.10 un 7.11 ir pēdējās; kopā 11", [u["id"] for u in subs][-2:] == list(SHEETS) and len(subs) == 11, [u["id"] for u in subs])

# lietotne: lib/book.ts zina karogu un NEfiltrē (kartītes paliek lietotnē)
bt = read("lib/book.ts")
check("book.ts", "Subsection.appOnly aprakstīts", re.search(r"appOnly\?:\s*boolean", bt) is not None)
check("lib+components+app", "lietotne apakšnodaļas pēc appOnly nefiltrē", not re.search(r"filter\([^)]*appOnly", bt + read("components/SectionContent.tsx")))

# druka / EPUB
bf = read("scripts/formats/build_formats.py")
check("build_formats.py", "viena agrīna vieta: Edition.__init__ izlaiž appOnly", len(re.findall(r"appOnly", bf)) >= 1 and re.search(r"def __init__.*?appOnly", bf, re.S) is not None)
sys.path.insert(0, os.path.join(ROOT, "scripts", "formats"))
try:
    import build_formats as bfm  # noqa: E402
    os.environ.setdefault("ARCANA_DATA_DIR", DATA)
    for lang in ("ru", "ru-iast", "en"):
        ed = bfm.Edition(lang)
        si = next(i for i, s in enumerate(ed.book["sections"]) if s["id"] == "offering-bhoga")
        ids = [u["id"] for u in ed.book["sections"][si]["subsections"]]
        check(lang, "druka/EPUB: 7. nodaļā 9 apakšnodaļas, kartīšu nav", len(ids) == 9 and not set(ids) & set(SHEETS), ids)
        for epub in (False, True):
            h = ed.section_html(si, ed.book["sections"][si], epub=epub)
            check(lang, f"{'EPUB' if epub else 'druka'}: sekcijas HTML bez kartītēm (.cl / .cl-c / .sheet)", not re.search(r'class="(?:cl|cl-c|cl-r)\b|subsec sheet|pujari', h), re.findall(r'class="cl[^"]*"', h)[:2])
        toc = " ".join(ed.label(i, j) for i, s in enumerate(ed.book["sections"]) for j in range(len(s.get("subsections", []))) if True)
        check(lang, "druka/EPUB: saturā un nosaukumos nav «Памятка пуджари» / «Pūjārī’s Quick Reference»", not re.search(r"Памятка пуджари|Pūjārī’s Quick Reference|Памятка пуджари", toc), "")
        # rādītājs
        idx = json.dumps(ed.index, ensure_ascii=False)
        check(lang, "druka/EPUB: rādītājā nav kartīšu", not re.search(r"Памятка пуджари|Quick Reference", idx), "")
except Exception as e:  # noqa: BLE001
    check("build_formats.py", "Edition importējams un būvējams", False, repr(e))

# izskats: lietotne (pilnā kartīte)
css = read("app/globals.css")
m_row = re.search(r"\.checklist-rows \.checklist-row \+ \.checklist-row\s*\{([^}]*)\}", css)
m_gap = re.search(r"\.checklist-rows \.checklist-row\.checklist-gap\s*\{([^}]*)\}", css)
m_title = re.search(r"\.reader-article h3\.checklist-title\[class\]\s*\{([^}]*)\}", css)


def prop(block, name):
    m = re.search(r"(?<![-\w])" + name + r":\s*([^;]+);", block or "")
    return m.group(1).strip() if m else None


row = prop(m_row and m_row.group(1), "margin-top")
check("globals.css", "starp visām darbībām viena atstarpe (checklist-gap neatšķiras)", bool(row) and (m_gap is None or prop(m_gap.group(1), "margin-top") in (None, row)), (row, m_gap and m_gap.group(1)))
check("globals.css", "starp darbībām ir lielāka nekā 4 px (S paraugs ~0,57 rindas)", row in ("var(--space-12)", "var(--space-8)"), row)
tm = prop(m_title and m_title.group(1), "margin")
parts = (tm or "").split()
check("globals.css", "atstarpe pēc daļas nosaukuma nav lielāka par S parauga proporciju (3. vērtība margin ≤ starp darbībām)", len(parts) >= 3 and parts[2] == row, tm)
check("globals.css", "daļas nosaukums = numura krāsa (var(--ap-num))", prop(m_title and m_title.group(1), "color") == "var(--ap-num)")
# izskats: druka (pilnā)
m = re.search(r"^\.cl-r\s*\{([^}]*)\}", bf, re.M)
check("build_formats.py", "druka/EPUB .cl-r margin-top 2.1mm", prop(m and m.group(1), "margin") is not None and "2.1mm" in prop(m.group(1), "margin"), m and m.group(1))
check("build_formats.py", "druka/EPUB .cl-r.gap atsevišķas atstarpes nav (un datos tukšā rinda to neliek)", re.search(r"^\.cl-r\.gap\s*\{", bf, re.M) is None)

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
