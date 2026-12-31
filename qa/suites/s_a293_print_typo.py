#!/usr/bin/env python3
"""A293 — Satkirti msg 12069 (31.12.2026), trīs punkti drukas PDF (RU ru-iast un EN; lietotne un EPUB — neskarti):
(1) zilbju dalījums pamattekstā: mīkstie pārnesumi U+00AD drukas HTML (hyphens:auto Chromium PDF nestrādā); NEdala mantras un IAST vārdus ar diakritiku,
    virsrakstus, saturu, vārdus < 6 burtiem; datu faili nemainīti;
(2) mantras/šlokas nedaudz lielākas par tekstu: 9,5–10 pt (viens izmērs visai grāmatai);
(3) tikai ievadnodaļās un «Заключении» (EN atbilstoši): rindkopas pirmās rindas atkāpe 4 mm, atstarpe starp rindkopām 0; pūdžari instrukcijās atstarpes paliek.
# tehniskais slieksnis Lipikāra, nav S noteikums: mantru izmērs 9,5 pt (S diapazons 9,5–10), pārnesumu min. 3+3 burti.
usage: python s_a293_print_typo.py [<drukas.pdf> ...]   (bez PDF — tikai HTML/CSS pārbaude)"""
import importlib.util
import unicodedata
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SHY = "­"
results = []
EDS = {}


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
check("CSS: pantam nav break-after:avoid pret tulkojumu; rindu pāri (.pr) un ≤3 rindu bloks nedalās; kp", not re.search(r"\.verse \.sk\s*\{[^}]*break-after:\s*avoid", css) and ".verse .sk .pr" in css and ".sk.nb" in css and "p.kp" in css)
check("CSS: orphans:2 un widows:2 (tulkojuma pirmās 2 rindas ar pantu)", bool(re.search(r"body\s*\{[^}]*orphans:\s*2;\s*widows:\s*2", css)))

# (6) S msg 12081: «Слова гурудева делай на 9» — citātu rāmja teksts 9 pt; uzraksts «СЛОВА ГУРУДЕВА» un avota rinda paliek mazāki kā bija (6,0 un 6,5 pt)
m = re.search(r"\.mood\s*\{[^}]*font-size:\s*([\d.]+)pt", css)
check("CSS: .mood (Слова Гурудева) teksts 9 pt", bool(m) and abs(float(m.group(1)) - 9.0) < 0.01, m and m.group(1))
m = re.search(r"\.mood \.ml\s*\{[^}]*font-size:\s*([\d.]+)pt", css)
check("CSS: uzraksts «СЛОВА ГУРУДЕВА» paliek 6 pt", bool(m) and abs(float(m.group(1)) - 6.0) < 0.1, m and m.group(1))
m = re.search(r"\.mood \.ms[^{]*\{[^}]*font-size:\s*([\d.]+)pt", css)
check("CSS: avota rinda zem citāta paliek 6,5 pt", bool(m) and abs(float(m.group(1)) - 6.5) < 0.1, m and m.group(1))

# (9) S msg 1663: .mood un .verse .tr izlīdzināti
check("CSS: .mood text-align:justify, avota rinda/uzraksts pa kreisi", bool(re.search(r"\.mood\s*\{[^}]*text-align:\s*justify", css)) and bool(re.search(r"\.mood \.ms[^{]*\{[^}]*text-align:\s*left", css)))
check("CSS: .verse .tr izlīdzināts", bool(re.search(r"\.verse \.tr[^{]*\{[^}]*text-align:\s*justify", css)))

# (A293f, S msg 12113): rāmis «Слова Гурудева» dalās starp lapām; virsraksts/avota rinda nepaliek vieni
check("CSS: .mood nav break-inside:avoid (tikai .mood.short), orphans/widows 3", bool(re.search(r"\.mood\s*\{(?![^}]*break-inside:\s*avoid)", css)) and bool(re.search(r"\.mood\.short[^{]*\{[^}]*break-inside:\s*avoid", css))
      and bool(re.search(r"\.mood p[^{]*\{[^}]*orphans:\s*3;\s*widows:\s*3", css)))
check("CSS: rāmja fons/zelta līnija turpinās (box-decoration-break:clone), avota rinda ar break-before:avoid", "box-decoration-break: clone" in css and bool(re.search(r"\.mood \.ms[^{]*\{[^}]*break-before:\s*avoid", css)))

# (3) atkāpe ievadnodaļās
m = re.search(r"\.lit\b[^{]*\{[^}]*text-indent:\s*4mm", css)
check("CSS: .lit rindkopas text-indent 4mm", bool(m))
m = re.search(r"\.lit\b[^{]*\{[^}]*margin:\s*0\s*[;}]", css)
check("CSS: .lit rindkopām margin 0", bool(m))

furl = {k: "x.ttf" for k in ("regular", "bold", "italic", "bolditalic")}
for lang in ("ru-iast", "en"):
    ed = bf.Edition(lang)
    EDS[lang] = ed
    html = bf.print_html(ed, furl)
    body = html[html.index("<body>"):]
    # (A293f, S msg 12113, «Стандарты» 44а p.11) a line does not begin with «—»: every dash that follows a letter / punctuation WITHOUT a space has U+2060
    # (word joiner) before it, also across tag borders («</i>—»); a hyphen + nbsp + dash (a break after the hyphen) as well
    flat = re.sub(r"<(?:/?(?:p|div|li|td|th|tr|h[1-6]|section|ol|ul|table)|br)\b[^>]*>", "\n", body)
    flat = re.sub(r"<[^>]*>", "", flat)
    bare = re.findall(r".{12}(?<![\s⁠])—.{5}", flat)
    check(f"{lang}: HTML: pirms «—» bez atstarpes ir U+2060 (word joiner)", not bare and (lang != "en" or flat.count("⁠—") > 100),(len(bare), bare[:3], flat.count("⁠—")))
    hy = re.findall(r".{10}[-‐‑‒] —", flat)
    check(f"{lang}: HTML: «defise + nedalāma atstarpe + —» ar U+2060 starp defisi un atstarpi (RU 270 «sukīrtanānu- — следует»)", not hy, hy[:3])
    # (A293f p.2) the frame «Слова Гурудева» may be split between pages; only a short one stays whole
    check(f"{lang}: HTML: īsie rāmji ir klase .short (nedalāmi), citi dalās", 0 < body.count('class="mood short"') < body.count('class="mood'), (body.count('class="mood short"'), body.count('class="mood')))
    # (3) klase .lit tikai nenumurētām nodaļām (ievads, noslēgums)
    secs = re.findall(r'<section class="(chap[^"]*)" id="s(\d+)"', body)
    lit = {int(i) for c, i in secs if " lit" in c}
    want = {si for si, n in enumerate(ed.nums) if n is None and ed.book["sections"][si].get("layout") != "portraits"}
    check(f"{lang}: .lit tieši ievadnodaļām un noslēgumam ({len(want)})", lit == want and len(want) >= 5, (sorted(lit), sorted(want)))
    # (7) nedalāmā atstarpe pirms « — » (rinda nesākas ar domuzīmi)
    txt_nodes = re.sub(r"<[^>]*>", "\x00", body[body.index("</style>") if "</style>" in body else 0:])
    sp_dash = len(re.findall(r"[^\s\x00] +—", txt_nodes))
    check(f"{lang}: pirms «—» pēc vārda ir nedalāma atstarpe (parastu ' —' nav)", sp_dash == 0 and body.count(" —") > 100, (sp_dash, body.count(" —")))
    # (9) numurs nedalās no zīmes / saīsinājuma: «№ 10183», «No. 5», «с. 255», «гл. 7», «т. 1», «p. 12», «ch. 7»
    split_num = re.findall(r"(?:№|\bNo\.|\b(?:с|гл|т|стр|ст|рис|пп|лл|лекц|p|pp|ch|vol|Ch|Vol|Fig|fig)\.|\b(?:Lecture|lecture|лекция|лекции)) +\d", txt_nodes)
    check(f"{lang}: «№ N», «с. N», «гл. N», «т. N», «p. N» ar nedalāmu atstarpi", not split_num and body.count("№ ") > 20, (split_num[:3], body.count("№ ")))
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
    # (5) S msg 1663: pantu tulkojumi (.tr, .pv-v) un «Слова Гурudeva» rāmji — izlīdzināti pa platumu, AR zilbju pārnesumiem; avota rinda, uzraksts, mantras, saraksti, tabulas — nē
    def blocks(cls_re, tags="p|div"):
        res = []
        for m_ in re.finditer(rf'<({tags}) class="[^"]*\b(?:{cls_re})\b[^"]*"[^>]*>', body):
            tag, depth, pos = m_.group(1), 1, m_.end()
            seg = body[pos:pos + 3000]
            for t_ in re.finditer(rf"<(/?){tag}\b[^>]*>", body[pos:]):
                depth += -1 if t_.group(1) else 1
                if depth == 0:
                    seg = body[pos:pos + t_.start()]
                    break
            res.append(seg)
        return res
    tr_segs = blocks("tr")
    mood_segs = blocks("mood")
    n_tr = sum(1 for sg in tr_segs if SHY in sg)
    n_mood = sum(1 for sg in mood_segs if SHY in sg)
    check(f"{lang}: tulkojumos (.tr) ir zilbju pārnesumi ({n_tr} no {len(tr_segs)}) un Gurudeva rāmjos ({n_mood} no {len(mood_segs)})", n_tr > 100 and n_mood > 20, (n_tr, n_mood))
    free = [(c, sg[:50]) for c in ("ms", "ml", "mv-sa", "mv-ref", "pairs", "pvl", "dt", "cl", "bl", "list", "wbw") for sg in blocks(c, "p|div|table|ul|ol|span") if SHY in sg]
    check(f"{lang}: nav pārnesumu avota rindā, uzrakstā, mantrās, tabulās, sarakstos (brīva labā mala)", not free, free[:3])
    words = re.findall(r"[^\s<>]*" + SHY + r"[^\s<>]*", re.sub(r"<[^>]+>", " ", body))
    short = [w for w in words if len(re.sub(r"[^A-Za-zА-Яа-яЁё\u00c0-\u024f\u1e00-\u1eff]", "", w.replace(SHY, ""))) < 6]
    check(f"{lang}: nav pārnesumu vārdos < 6 burtiem", not short, short[:3])
    # IAST vārdi (ar diakritiku) dalās pēc sanskrita likuma: lūzums pirms līdzskaņa + patskaņa, aspirātus nedala, ≥ 2 burti abās pusēs
    VOW = "aāiīuūṛṝḷḹeo"
    iast_bad, n_iast = [], 0
    for w in words:
        w0 = unicodedata.normalize("NFC", w)
        parts_ = [pt for pt in re.split("[—–]", w0) if re.search(r"[āīūṛṝḷṅñṭḍṇśṣḥṁ]", pt.lower())]   # (an English word joined by a dash is not IAST)
        for run in (r_ for pt in parts_ for r_ in re.findall(r"[^\W\d_]+(?:" + SHY + r"[^\W\d_]+)+", pt)):
            n_iast += 1
            pcs = run.split(SHY)
            for a_, b_ in zip(pcs, pcs[1:]):
                bu = b_.lower()
                m2 = re.match(r"(kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|.)(.)(.?)", bu)
                ok_next = bool(m2) and (m2.group(2) in VOW or (m2.group(2) in "ryvl" and m2.group(3) in VOW))   # C+vowel or C+r/y/v/l+vowel (vi-gra-ha)
                semi_after_c = bool(m2) and m2.group(1) in ("r", "y", "v", "l") and a_[-1].lower() not in VOW + "ṁṃḥ"
                if len(a_) < 2 or len(b_) < 2 or not ok_next or semi_after_c or m2.group(1)[0] in VOW + "ṁṃḥ" or (a_[-1].lower() + bu[0]) in ("kh", "gh", "ch", "jh", "ṭh", "ḍh", "th", "dh", "ph", "bh"):
                    iast_bad.append("·".join(pcs))
    hy_comp = [pt for w in words for pt in re.split("[—–]", w) if SHY in pt and re.search(r"[āīūṛṝḷṅñṭḍṇśṣḥṁ]", pt.lower()) and re.search("[a-zāīūṛṝḷṅñṭḍṇśṣḥṁ]-[a-zāīūṛṝḷṅñṭḍṇśṣḥṁ]", pt.lower())]
    check(f"{lang}: IAST vārdi ar defisi («sac-cid-ānanda-vigraha») nedalās citur kā pie defises", not hy_comp, hy_comp[:3])
    check(f"{lang}: IAST vārdi dalās pēc sanskrita likuma ({n_iast} vārdi; lūzums pirms līdzskaņa + patskaņa, bh/kh… nedala, ≥ 2 burti)", n_iast > 30 and not iast_bad, (n_iast, iast_bad[:4]))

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
                    if t.startswith("—") and len(t) > 1 and prev and not re.search(r"[.!?»”’:;…\")]$", prev):   # A293f: also a dash with NO space («—already»)
                        dash += 1
                    prev = t
        check(f"{name}: neviena rinda nesākas ar «—» (arī bez atstarpes; rindkopas sākums/tiešā runa — drīkst) (S msg 12113: 44а p.11)", dash == 0, dash)
        txt_wj = "".join(p.get_text() for p in doc)
        check(f"{name}: PDF teksta slānī nav neredzamo U+2060 / U+00AD (meklēšana, kopēšana)", "⁠" not in txt_wj and SHY not in txt_wj, (txt_wj.count("⁠"), txt_wj.count(SHY)))
        # (8) S msg 12089 (BBT): pants lappuses robežā tiek dalīts tikai pa rindu pāriem — nekad 1 vientuļa rinda; virsraksts nepaliek viens apakšā
        def body_lines(pg):
            out_ = []
            for b in pg.get_text("dict")["blocks"]:
                for l in b.get("lines", []):
                    t = "".join(s["text"] for s in l["spans"]).strip()
                    if t and 18 * MMP < l["bbox"][1] and l["bbox"][3] < 192 * MMP:
                        out_.append((l["bbox"][1], l["bbox"][3], t, max(round(s["size"], 1) for s in l["spans"]), min(round(s["size"], 1) for s in l["spans"])))
            return sorted(out_)

        def run(lines, from_end):
            n_ = 0
            for ln_ in (reversed(lines) if from_end else lines):
                if ln_[3] == 9.5 and ln_[4] == 9.5:
                    n_ += 1
                else:
                    break
            return n_

        lone, heads = [], []
        pages_l = [body_lines(pg) for pg in doc]
        for pno in range(5, len(doc) - 1):
            a_, b_ = pages_l[pno], pages_l[pno + 1]
            if a_ and b_:
                la, lb = run(a_, True), run(b_, False)
                if la and lb and (la < 2 or lb < 2 or la + lb < 4):
                    lone.append((pno + 1, la, lb))
                if a_[-1][3] in (11.2, 15.3) and len(a_) > 1:   # (a page with only a chapter title = a chapter without own text, not a stranded heading)
                    heads.append(pno + 1)
        check(f"{name}: pants lappuses robežā netiek dalīts 1+n (tikai ≥2 un ≥2 rindas, kopā ≥4)", not lone, lone[:8])
        check(f"{name}: virsraksts nepaliek viens lappuses apakšā", not heads, heads[:8])
        if "EN" not in name:
            i41 = next(i for i in range(5, len(doc)) if "Итак, что такое виграха" in " ".join(doc[i].get_text().split()))
            last_bottom = max(l[1] for l in pages_l[i41]) / MMP
            check(f"{name}: 41. lpp. («Итак, что такое виграха») baltums apakšā < 2 rindas (teksta apakša ≥ 182 mm)", last_bottom >= 182, round(last_bottom, 1))
        # (10) robi izlīdzinātajās šaurajās rindās (tulkojumi slīprakstā, Gurudeva rāmji): atstarpe starp vārdiem > 2,5× parastās (0,26 em)
        wide, nlines = [], 0
        for pno, pg in enumerate(doc):
            if pno < 5:
                continue
            left_m = (21 if (pno + 1) % 2 == 1 else 15) * MMP
            for b in pg.get_text("rawdict")["blocks"]:
                lns = b.get("lines", [])
                for li, l in enumerate(lns[:-1]):    # (last line of a block is ragged)
                    sp = l["spans"]
                    if not sp or round(sp[0]["size"], 1) != 9.0 or any("Bold" in s["font"] for s in sp):
                        continue
                    italic = all("Italic" in s["font"] for s in sp)
                    if not italic and l["bbox"][0] - left_m < 4.5 * MMP + 0.1:
                        continue
                    nlines += 1
                    gaps = [(c["bbox"][2] - c["bbox"][0]) for s in sp for c in s["chars"] if c["c"] in "  "]
                    if gaps and max(gaps) > 2.5 * 0.26 * 9.0:
                        txt_l = "".join(c["c"] for s in sp for c in s["chars"])
                        wide.append((round(max(gaps) / (0.26 * 9.0), 1), pno + 1, txt_l[:50]))
        wide.sort(reverse=True)
        print(f"  [INFO] {name}: izlīdzinātas rindas {nlines}, ar robu > 2,5× parastās atstarpes: {len(wide)}; sliktākās 3: {wide[:3]}", flush=True)
        check(f"{name}: sliktākais robs < 5× parastās atstarpes", not wide or wide[0][0] < 5.0, wide[:3])
        # (A293f, S msg 12113, «Стандарты» 44а p.8: «страница заполняется до низа») tukšas lapas un rāmja uzraksts / avota rinda
        MIN_Y, MAX_Y = 19 * MMP, 191 * MMP
        lab = EDS["en" if "EN" in name else "ru-iast"].ui["mood.words"].upper()
        GOLD = (0.7216, 0.5255, 0.0431)

        def gold(pg):
            return sorted((dr["rect"].y0, dr["rect"].y1) for dr in pg.get_drawings()
                          if dr.get("fill") and all(abs(a_ - b_) < 0.02 for a_, b_ in zip(dr["fill"], GOLD)))
        # lapa ar vairāk nekā 45 % tukšuma apakšā — izņemot nodaļas/daļas beigas (nākamā lapa sākas ar virsrakstu ≥ 14 pt), 7.10 jaunā lapā, lapas ar attēliem, pēdējo lapu
        # tehniskais slieksnis Lipikāra, nav S noteikums: 45 % (S: «страница заполняется до низа»)
        gap_pages, title_only = [], []
        for pno in range(5, len(doc) - 1):
            ln_ = pages_l[pno]
            nx_ = pages_l[pno + 1]
            if not ln_ or not nx_ or doc[pno].get_images() or doc[pno + 1].get_images():   # (the next page starts with a picture that did not fit)
                continue
            if any(l_[3] >= 17 for l_ in ln_) or any(l_[3] >= 17 for l_ in nx_) or nx_[0][3] >= 14 or re.match(r"7\.10\b", nx_[0][2]):   # (part title pages: 18 pt)
                continue
            if max(l_[1] for l_ in ln_) < MAX_Y - 0.45 * (MAX_Y - MIN_Y):
                gap_pages.append(pno + 1)
            # nodaļas virsraksts viens pats lapā (nākamā lapa nav nodaļa) — bez 15.3 pt virsraksta nākamās nodaļas
            if any(l_[3] >= 15 for l_ in ln_) and len(ln_) <= 3:
                title_only.append(pno + 1)
        check(f"{name}: nav lapu ar > 45 % tukšuma apakšā (nodaļas beigas, 7.10, attēlu lapas izņemtas)", not gap_pages, gap_pages[:25])
        check(f"{name}: nodaļas virsraksta lapa nav tukša (virsraksts nepaliek viens)", not title_only, title_only[:10])
        alone_lab, alone_src, blank_box = [], [], []
        for pno in range(5, len(doc)):
            for (y0_, y1_) in gold(doc[pno]):
                inn = [l_ for l_ in pages_l[pno] if l_[0] >= y0_ - 1 and l_[1] <= y1_ + 1]
                has_lab = any(l_[2].upper() == lab for l_ in inn)
                has_src = any(abs(l_[3] - 6.5) < 0.1 for l_ in inn)
                n_txt = sum(1 for l_ in inn if l_[3] > 8)
                # tukša smilškrāsas josla rāmja apakšā (rāmis stiepjas līdz lapas apakšai, bet teksts beidzas augstāk; būve to nokrāso baltu) > 6 mm  # tehniskais slieksnis Lipikāra, nav S noteikums
                white = [g_["rect"].y0 for g_ in doc[pno].get_drawings() if g_.get("fill") == (1.0, 1.0, 1.0) and abs(g_["rect"].y1 - y1_) < 3]
                y1_ = min([y1_] + white)
                if inn and y1_ - max(l_[1] for l_ in inn) > 6 * MMP:
                    blank_box.append((pno + 1, round((y1_ - max(l_[1] for l_ in inn)) / MMP)))
                if has_lab and not has_src and n_txt < 3:
                    alone_lab.append((pno + 1, n_txt))
                if not has_lab and has_src and y0_ < MIN_Y + 3 * MMP and n_txt < 2:
                    alone_src.append((pno + 1, n_txt))
        check(f"{name}: rāmja apakšā nav tukšas smilškrāsas joslas > 6 mm", not blank_box, blank_box[:10])
        check(f"{name}: rāmja uzraksts nepaliek viens lapas apakšā (≥ 3 teksta rindas, ja rāmis turpinās)", not alone_lab, alone_lab[:8])
        check(f"{name}: avota rinda nav viena nākamajā lapā (≥ 2 pēdējās teksta rindas kopā ar to)", not alone_src, alone_src[:8])
        ends = len(re.findall("[a-zа-яё]{3}[-‐]\n[a-zа-яё]{3}", txt))
        check(f"{name}: PDF ir rindu beigu pārnesumi (≥ 150)", ends >= 150, ends)
sys.exit(0 if results and all(results) else 1)
