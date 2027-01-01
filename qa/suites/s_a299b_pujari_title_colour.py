"""А299b, S msg 12358 / 12363 (31.12.2026), burtiski:
«Памятка пуджари короткая, там, где подготовка, тем же цветом, что 7 и 11»
«А сейчас памятка полная, тоже эти названия сделать тем же самым цветом».
Pieņemšana: abās kartītēs (7.10 pilnā, 7.11 īsā) sešu daļu nosaukumi («Подготовка», «Гурудев», «Божества», «Предложение», «После предложения», «Махапрасад»)
ir TĀDĀ PAŠĀ krāsā kā apakšnodaļas numurs (7.10., 7.11.): lietotnē tā pati krāsa (--ap-num, tātad visās tēmās), drukā/EPUB — tā pati krāsa kā .num.
Nekas cits nemainās (svars, slīpums, izmērs, teksts).
# tehniskais slieksnis Lipikāra, nav S noteikums: CSS atlasītāju nosaukumi.
usage: python s_a299b_pujari_title_colour.py
"""
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def colour(block):
    m = re.search(r"(?<![-\w])color:\s*([^;]+);", block or "")
    return m.group(1).strip() if m else None


css = read("app/globals.css")
num = re.search(r"\.heading-num\s*\{([^}]*)\}", css)
num_col = colour(num and num.group(1))
check("globals.css", "numura krāsa .heading-num = var(--ap-num)", num_col == "var(--ap-num)", num_col)

# lietotne: pilnā kartīte (h3.checklist-title), īsā (.checklist-compact-title) — krāsa = numura krāsa (mainīgais → arī tumšā un citas tēmas)
m = re.search(r"\.reader-article h3\.checklist-title\[class\]\s*\{([^}]*)\}", css)
check("globals.css", "7.10 pilnā: nosaukuma krāsa = numura krāsa (var(--ap-num))", colour(m and m.group(1)) == num_col, colour(m and m.group(1)))
# (lietotnes lasītāja noteikums «.reader-article :is(.text-[#2C1810])» krāsu pārkrāso — nosaukumam jābūt ar lielāku svaru: .reader-article ar prefiksu)
m = re.search(r"\.reader-article \.checklist-compact \.checklist-compact-title\s*\{([^}]*)\}", css)
check("globals.css", "7.11 īsā: nosaukuma krāsa = numura krāsa (var(--ap-num))", colour(m and m.group(1)) == num_col, colour(m and m.group(1)))
# nevienā tēmā nav pārrakstīta
over = re.findall(r"[^{}]*checklist(?:-compact)?-title[^{}]*\{[^}]*\}", css)
check("globals.css", "nosaukumu krāsu nepārraksta neviens cits noteikums (tēmas)", len([o for o in over if colour(o.split("{", 1)[1])]) == 2, len(over))

# druka / EPUB (BASE_CSS kopīgs): .num krāsa; .cl h3 un .cl-c .clt tāda pati
bf = read("scripts/formats/build_formats.py")
m = re.search(r"^\.num\s*\{([^}]*)\}", bf, re.M)
pnum = colour(m and m.group(1))
check("build_formats.py", "druka/EPUB: .num krāsa nolasīta", bool(pnum), pnum)
m = re.search(r"^\.cl h3\s*\{([^}]*)\}", bf, re.M)
check("build_formats.py", "druka/EPUB 7.10 pilnā: .cl h3 krāsa = .num krāsa", colour(m and m.group(1)) == pnum, colour(m and m.group(1)))
m = re.search(r"^\.cl-c \.clt\s*\{([^}]*)\}", bf, re.M)
check("build_formats.py", "druka/EPUB 7.11 īsā: .cl-c .clt krāsa = .num krāsa", colour(m and m.group(1)) == pnum, colour(m and m.group(1)))
m = re.search(r"^\.cl-c \.clt\s*\{([^}]*)\}", bf, re.M)
g = m.group(1) if m else ""
check("build_formats.py", "7.11 nosaukums: svars/slīpums/izmērs nemainīti (700, italic, 115%)", "font-weight: 700" in g and "italic" in g and "115%" in g, g)
m = re.search(r"^\.cl h3\s*\{([^}]*)\}", bf, re.M)
g = m.group(1) if m else ""
check("build_formats.py", "7.10 nosaukums: trekns kursīvs kā 7.11 (A321, S msg 12860: «сделать такой же и в полной памятке»)", "font-weight: 700" in g and "italic" in g, g)
epub = bf.split("EPUB_CSS = ", 1)[1].split('"""', 2)[1] if "EPUB_CSS = " in bf else ""
check("build_formats.py", "EPUB CSS nepārraksta nosaukumu/numura krāsu atsevišķi", not re.search(r"\.clt|\.cl h3|\.num\b", epub), epub[:100])

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
# rakstība vienādota A294c: sagaidāmajās grāmatas vērtībās «маха-прасад» (ar defisi, pēc Vedabase RU / «Арчана-дипика» RU); S burtiskie citāti docstringā — oriģinālā rakstībā
