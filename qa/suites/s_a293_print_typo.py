#!/usr/bin/env python3
"""A293 — Satkirti msg 12069 (31.12.2026), trīs punkti drukas PDF (RU ru-iast un EN; lietotne un EPUB — neskarti):
(1) zilbju dalījums pamattekstā: mīkstie pārnesumi U+00AD drukas HTML (hyphens:auto Chromium PDF nestrādā); NEdala mantras un IAST vārdus ar diakritiku,
    virsrakstus, saturu, vārdus < 6 burtiem; datu faili nemainīti;
(2) mantras/šlokas nedaudz lielākas par tekstu: 9,5–10 pt (viens izmērs visai grāmatai);
(3) tikai ievadnodaļās un «Заключении» (EN atbilstoši): rindkopas pirmās rindas atkāpe 4 mm, atstarpe starp rindkopām 0; pūdžari instrukcijās atstarpes paliek.
# tehniskais slieksnis Lipikāra, nav S noteikums: mantru izmērs 9,5 pt (S diapazons 9,5–10), pārnesumu min. 3+3 burti.
usage: python s_a293_print_typo.py [<drukas.pdf> ...]   (bez PDF — tikai HTML/CSS pārbaude)"""
import importlib.util
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SHY = "­"
results = []


def check(name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {'' if ok else str(info)[:400]}", flush=True)


spec = importlib.util.spec_from_file_location("bf_a293", REPO / "scripts" / "formats" / "build_formats.py")
bf = importlib.util.module_from_spec(spec)
sys.modules["bf_a293"] = bf
spec.loader.exec_module(bf)
css = bf.PRINT_CSS

# (2) mantru izmērs
m = re.search(r"\.verse \.sk\s*\{[^}]*font-size:\s*([\d.]+)pt", css)
check("CSS: .verse .sk (mantras/šlokas) 9,5–10 pt", bool(m) and 9.5 <= float(m.group(1)) <= 10.0, m and m.group(1))
m = re.search(r"html\s*\{\s*font-size:\s*([\d.]+)pt", css)
check("CSS: pamatteksts paliek 9 pt", bool(m) and abs(float(m.group(1)) - 9.0) < 0.01, m and m.group(1))

# (4) S msg 12073 + Lipikāra apskate: tulkojums nedrīkst būt break-inside:avoid (tukša ceturtdaļa lappuses apakšā); pants nedalās un paliek ar tulkojuma pirmajām 2 rindām
check("CSS: .verse .tr bez break-inside:avoid", not re.search(r"\.verse \.tr\s*\{[^}]*break-inside:\s*avoid", css))
check("CSS: pants .verse .sk — break-inside:avoid un break-after:avoid", bool(re.search(r"\.verse \.sk\s*\{[^}]*break-inside:\s*avoid[^}]*break-after:\s*avoid", css)))
check("CSS: orphans:2 un widows:2 (tulkojuma pirmās 2 rindas ar pantu)", bool(re.search(r"body\s*\{[^}]*orphans:\s*2;\s*widows:\s*2", css)))

# (6) S msg 12081: «Слова гурудева делай на 9» — citātu rāmja teksts 9 pt; uzraksts «СЛОВА ГУРУДЕВА» un avota rinda paliek mazāki kā bija (6,0 un 6,5 pt)
m = re.search(r"\.mood\s*\{[^}]*font-size:\s*([\d.]+)pt", css)
check("CSS: .mood (Слова Гурудева) teksts 9 pt", bool(m) and abs(float(m.group(1)) - 9.0) < 0.01, m and m.group(1))
m = re.search(r"\.mood \.ml\s*\{[^}]*font-size:\s*([\d.]+)pt", css)
check("CSS: uzraksts «СЛОВА ГУРУДЕВА» paliek 6 pt", bool(m) and abs(float(m.group(1)) - 6.0) < 0.1, m and m.group(1))
m = re.search(r"\.mood \.ms[^{]*\{[^}]*font-size:\s*([\d.]+)pt", css)
check("CSS: avota rinda zem citāta paliek 6,5 pt", bool(m) and abs(float(m.group(1)) - 6.5) < 0.1, m and m.group(1))

# (3) atkāpe ievadnodaļās
m = re.search(r"\.lit\b[^{]*\{[^}]*text-indent:\s*4mm", css)
check("CSS: .lit rindkopas text-indent 4mm", bool(m))
m = re.search(r"\.lit\b[^{]*\{[^}]*margin:\s*0\s*[;}]", css)
check("CSS: .lit rindkopām margin 0", bool(m))

furl = {k: "x.ttf" for k in ("regular", "bold", "italic", "bolditalic")}
for lang in ("ru-iast", "en"):
    ed = bf.Edition(lang)
    html = bf.print_html(ed, furl)
    body = html[html.index("<body>"):]
    # (3) klase .lit tikai nenumurētām nodaļām (ievads, noslēgums)
    secs = re.findall(r'<section class="(chap[^"]*)" id="s(\d+)"', body)
    lit = {int(i) for c, i in secs if " lit" in c}
    want = {si for si, n in enumerate(ed.nums) if n is None and ed.book["sections"][si].get("layout") != "portraits"}
    check(f"{lang}: .lit tieši ievadnodaļām un noslēgumam ({len(want)})", lit == want and len(want) >= 5, (sorted(lit), sorted(want)))
    # (7) nedalāmā atstarpe pirms « — » (rinda nesākas ar domuzīmi)
    txt_nodes = re.sub(r"<[^>]*>", "\x00", body[body.index("</style>") if "</style>" in body else 0:])
    sp_dash = len(re.findall(r"[^\s\x00] +—", txt_nodes))
    check(f"{lang}: pirms «—» pēc vārda ir nedalāma atstarpe (parastu ' —' nav)", sp_dash == 0 and body.count(" —") > 100, (sp_dash, body.count(" —")))
    # (1) mīkstie pārnesumi
    check(f"{lang}: pamattekstā ir mīkstie pārnesumi (U+00AD) ≥ 3000", body.count(SHY) >= 3000, body.count(SHY))
    # kur nedrīkst: virsraksti, saturs, mantras, IAST, īsi vārdi
    bad = []
    for tag in ("h1", "h2", "h3"):
        for t in re.findall(rf"<{tag}[ >].*?</{tag}>", body, re.S):
            if SHY in t:
                bad.append((tag, t[:60]))
    for blk in re.findall(r'<div class="toc">.*?</ol></div>', body, re.S) + re.findall(r'<div class="ix" id="ix">.*', body, re.S):
        if SHY in blk:
            bad.append(("toc/ix", ""))
    for blk in re.findall(r'<div class="sk[^"]*"[^>]*>.*?</div>', body, re.S):
        if SHY in blk:
            bad.append(("sk", blk[:60]))
    for blk in re.findall(r'<b class="sa">.*?</b>', body):
        if SHY in blk:
            bad.append(("b.sa", blk[:60]))
    check(f"{lang}: nav pārnesumu virsrakstos, saturā, rādītājā, mantrās", not bad, bad[:3])
    # (5) zilbes dalīt TIKAI tekstā, kas izlīdzināts pa abām malām: nav pantu tulkojumos (.tr), «Слова Гурудева» (.mood), pas-pa-ras sarakstos, tabulās
    free = []
    for cls in ("tr", "mood", "pairs", "pvl", "dt", "cl", "bl", "list", "wbw"):
        for m_ in re.finditer(rf'<(p|div|table|ul|ol) class="[^"]*\b{cls}\b[^"]*"[^>]*>', body):
            tag = m_.group(1)
            depth, pos = 1, m_.end()
            for t_ in re.finditer(rf"<(/?){tag}\b[^>]*>", body[pos:]):
                depth += -1 if t_.group(1) else 1
                if depth == 0:
                    seg = body[pos:pos + t_.start()]
                    break
            else:
                seg = body[pos:pos + 3000]
            if SHY in seg:
                free.append((cls, seg[:50]))
                break
    check(f"{lang}: nav pārnesumu tekstā ar brīvu labo malu (tulkojumi, Gurudeva vārdi, tabulas, saraksti)", not free, free[:3])
    words = re.findall(r"[^\s<>]*" + SHY + r"[^\s<>]*", re.sub(r"<[^>]+>", " ", body))
    short = [w for w in words if len(re.sub(r"[^A-Za-zА-Яа-яЁё]", "", w.replace(SHY, ""))) < 6]
    # vārds ar pārnesumiem sastāv tikai no vienas rakstības burtiem (IAST/diakritika neiet iekšā)
    diac = [w for w in words if re.search("[̀-ͯ]|[^\\W\\d_]", w.replace(SHY, "")) and re.search(r"[āīūṛṝḷṅñṭḍṇśṣḥṁ]", w.replace(SHY, "").lower())]
    check(f"{lang}: nav pārnesumu vārdos < 6 burtiem un IAST vārdos ar diakritiku", not short and not diac, (short[:3], diac[:3]))
    # pārnesums nedrīkst atstāt < 3 burtus malā
    edge = [w for w in words if re.match(r"^[A-Za-zА-Яа-яЁё]{0,2}" + SHY, w) or re.search(SHY + r"[A-Za-zА-Яа-яЁё]{0,2}$", w)]
    check(f"{lang}: pirms/pēc pārnesuma vismaz 3 burti", not edge, edge[:3])

# datu faili nav mainīti (nekas nerakstīts data/)
import subprocess
st = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", "data"], capture_output=True, text=True).stdout.strip()
check("datu faili data/ nemainīti", st == "", st)

# PDF
paths = sys.argv[1:]
if paths:
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz  # type: ignore
    for pth in paths:
        name = Path(pth).name
        doc = fitz.open(pth)
        txt = "".join(p.get_text() for p in doc)
        check(f"{name}: PDF tekstā nav U+00AD (meklēšana/kopēšana nesalūst)", SHY not in txt, txt.count(SHY))
        # vārdi, kas nesalūst: izvēlēti vārdi atrodami ar meklēšanu
        probe = ("Chaitanya", "Academy") if "EN" in name else ("Академия", "Чайтанья")
        check(f"{name}: meklēšana atrod parastus vārdus {probe}", all(txt.count(w) > 0 or txt.replace("-\n", "").count(w) > 0 for w in probe))
        # lappuses apakšā vārds nedrīkst dalīties ar pārnesumu (S msg 12073 paraugs 41. lpp. «все-»): pēdējā pamatteksta rinda nebeidzas ar U+2010
        MMP = 72 / 25.4
        bad_end = []
        for pno, pg in enumerate(doc):
            if pno < 4:
                continue
            ln = []
            for b in pg.get_text("dict")["blocks"]:
                for l in b.get("lines", []):
                    t = "".join(s["text"] for s in l["spans"]).rstrip()
                    if t and 18 * MMP < l["bbox"][1] and l["bbox"][3] < 192 * MMP:
                        ln.append((l["bbox"][3], t))
            if ln and max(ln)[1].endswith("‐"):
                bad_end.append(pno + 1)
        check(f"{name}: neviena lappuse nebeidzas ar vārda pārnesumu", not bad_end, bad_end[:10])
        # lapas ar tukšumu apakšā > 1/4 teksta lauka: ne vairāk kā pirms A293 (9 pt versija 95942cd: RU 51, EN 43) # tehniskais slieksnis Lipikāra
        gaps = 0
        for pno, pg in enumerate(doc):
            if pno < 5:
                continue
            ys = [l["bbox"][3] for b in pg.get_text("dict")["blocks"] for l in b.get("lines", [])
                  if "".join(s["text"] for s in l["spans"]).strip() and 18 * MMP < l["bbox"][1] and l["bbox"][3] < 192 * MMP]
            if ys and max(ys) < (191 - 43) * MMP:
                gaps += 1
        # īpatsvars (lapu kļūst vairāk): pirms A293 RU 14,0 %, EN 12,5 %; robeža 14 %  # tehniskais slieksnis Lipikāra, nav S noteikums
        check(f"{name}: lapas ar tukšumu > 1/4 ≤ 14 % no lapām", gaps / len(doc) <= 0.14, f"{gaps}/{len(doc)} = {100 * gaps / len(doc):.1f} %")
        # rinda nedrīkst sākties ar domuzīmi «—» (izņemot rindkopas / tiešās runas sākumu: iepriekšējā rinda beidzas ar pieturzīmi)
        dash = 0
        for pno, pg in enumerate(doc):
            if pno < 5:
                continue
            for b in pg.get_text("dict")["blocks"]:
                prev = ""
                for l in b.get("lines", []):
                    t = "".join(s["text"] for s in l["spans"]).strip()
                    if t.startswith("— ") and prev and not re.search(r"[.!?»”’:;…\")]$", prev):
                        dash += 1
                    prev = t
        # (vientuļa «—» tabulas šūnā netiek skaitīta; ≤ 2 = rinda, ko lauž pēc mantras defises)  # tehniskais slieksnis Lipikāra, nav S noteikums
        check(f"{name}: rindu sākumā «—» pēc vārda (nav rindkopas sākums) ≤ 2 (bija RU 32, EN 62)", dash <= 2, dash)
        ends = len(re.findall("[a-zа-яё]{3}[-‐]\n[a-zа-яё]{3}", txt))
        check(f"{name}: PDF ir rindu beigu pārnesumi (≥ 150)", ends >= 150, ends)
sys.exit(0 if results and all(results) else 1)
