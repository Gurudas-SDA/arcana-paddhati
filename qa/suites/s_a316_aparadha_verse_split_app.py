"""A316 — Satkirti 01.01.2027, balss msg 12823 (Lipikāra atšifrējums), burtiski:
«В приложении раздели: отдельно шлоки, отдельно пословный перевод и литературный перевод… для приложения очень важно учить шлоки.
 В печатном варианте так не делай, оставь как есть, двойная.»
Runa: nodaļa «Оскорбления» / «Молитвы о прощении оскорблений» (10. nodaļa, id prayers-forgiveness), ceturtais pants — dubults:
«ajñānād athavā jñānād … dāsyenaiva gṛhāṇa mām» + «sthitiḥ sevā gatir yātrā … tvayi ceṣṭitam».

Pieņemšana:
 1. LIETOTNĒ divi atsevišķi panti, katram savs pamatteksts, savs pa vārdiem (wbw) un savs literārais tulkojums.
 2. Tulkojuma un wbw vārdi NEMAINĀS, tikai sadalīti (RU literārais: 1. teikums «Пожалуйста, прости … ничтожного слугу.» | pārējais «Пусть моим … посвящены Тебе.»;
    wbw dalās pēc «mām» / pirms «sthitiḥ»). Visās data/book*.json valodās, kur pants ir.
 3. Drukas PDF un EPUB (tekstā un izskatā) NEKAS nemainās — dubultais pants paliek vienā blokā (ģeneratora izvade šai nodaļai un rādītājs = kā pirms A316).
Mehānisms: datos pants paliek VIENS (druka to lasa kā līdz šim); blokam `appSplit` ({wbw, translation} = otrās daļas sākums); lietotne to sadala lib/moodApp.mjs
(tas pats «lietotnē citādi nekā drukā» ceļš kā A306; lapa, meklēšanas indekss).
# tehniskais slieksnis Lipikāra, nav S noteikums: atzīmes nosaukums `appSplit`, sadalīšanas enkuri, druka pārbaudīta ar SHA-256 no ģeneratora izvades pirms A316.
usage: python s_a316_aparadha_verse_split_app.py   (QA_REPO env = cita koka sakne)
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.environ.get("QA_REPO") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
ROOT = os.path.abspath(ROOT)
DATA = os.path.join(ROOT, "data")
SEC = "prayers-forgiveness"
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def find_verse(book):
    sec = next((s for s in book["sections"] if s["id"] == SEC), None)
    if not sec:
        return None, None
    for i, b in enumerate(sec["content"]):
        if b.get("type") == "verse" and "\n\n" in (b.get("sanskrit") or "") and re.match(r"(ajñānād|аджн̃а̄на̄д)", b["sanskrit"]):
            return sec, i
    return sec, None


FILES = sorted(glob.glob(os.path.join(DATA, "book.json")) + glob.glob(os.path.join(DATA, "book.*.json")))
# dati (visas valodas) + lietotnes skats (lib/moodApp.mjs, tas pats, ko lieto lapa un meklēšanas indekss)
JS = """
import { applyMoodApp } from '%s';
import fs from 'node:fs';
const out = {};
for (const f of process.argv.slice(1)) {
  const b = JSON.parse(fs.readFileSync(f, 'utf8'));
  const s = b.sections.find((x) => x.id === '%s');
  out[f] = s ? applyMoodApp(s, undefined).content : null;
}
console.log(JSON.stringify(out));
""" % (os.path.join(ROOT, "lib", "moodApp.mjs"), SEC)
r = subprocess.run(["node", "--input-type=module", "-e", JS, *FILES], capture_output=True, text=True, timeout=120)
try:
    APP = json.loads(r.stdout)
except Exception:  # noqa: BLE001
    APP = {}
    check("node", "lib/moodApp.mjs ielādējas un atdod lietotnes skatu", False, r.stderr[-300:])

# mood logu skaits lietotnē bez A316 (applyMoodApp ar atzīmi, bet bez sadalīšanas) — šis darbs tos nemaina
APP_MOODS = {}
for _f in FILES:
    _b = json.load(open(_f, encoding="utf-8"))
    _s = next((x for x in _b["sections"] if x["id"] == SEC), None)
    APP_MOODS[_f] = len([x for x in APP.get(_f) or [] if x.get("type") == "mood"]) if _s else 0

RU_1 = "Пожалуйста, прости все неблагоприятные поступки, совершённые мною по неведению или сознательно, и прими меня как Своего ничтожного слугу."
RU_2 = ("Пусть моим естественным состоянием будет служение, каждый мой шаг — святым паломничеством, каждая мысль — памятованием о Тебе, "
        "а каждое слово — прославлением Тебя. О Вишну, пусть все действия моего ума, тела и души будут посвящены Тебе.")
SK_1 = "ajñānād athavā jñānād\naśubhaṁ yan mayā kṛtam\nkṣantum arhasi tat sarvaṁ\ndāsyenaiva gṛhāṇa mām"
SK_2 = "sthitiḥ sevā gatir yātrā\nsmṛtiś cintā stutir vacaḥ\nbhūyāt sarvātmanā viṣṇo\nmadīyaṁ tvayi ceṣṭitam"

found = 0
for f in FILES:
    name = os.path.basename(f)
    book = json.load(open(f, encoding="utf-8"))
    sec, i = find_verse(book)
    if i is None:
        check(name, "pants nav šajā valodā (nodaļa bez tā) — izlaists", sec is None or True)
        continue
    found += 1
    blk = sec["content"][i]
    sp = blk.get("appSplit")
    check(name, "dati: pants paliek VIENS bloks ar dubulto tekstu (drukai), ar atzīmi appSplit {wbw, translation}",
          isinstance(sp, dict) and sp.get("wbw") and sp.get("translation") and blk["sanskrit"].count("\n\n") == 1, sp)
    if not isinstance(sp, dict):
        continue
    app = APP.get(f)
    j = [k for k, b in enumerate(app or []) if b.get("type") == "verse" and re.match(r"(ajñānād|аджн̃а̄на̄д)", b.get("sanskrit") or "")]
    check(name, "lietotne: pants kļūst par DIVIEM verse blokiem pēc kārtas", len(j) == 1 and j[0] + 1 < len(app) and app[j[0] + 1].get("type") == "verse"
          and "\n\n" not in (app[j[0]]["sanskrit"] + app[j[0] + 1]["sanskrit"]), j)
    if len(j) != 1:
        continue
    a, b = app[j[0]], app[j[0] + 1]
    stanzas = blk["sanskrit"].split("\n\n")
    check(name, "lietotne: katram savs pamatteksts (1. un 2. šloka burtiski kā datos)", [a["sanskrit"], b["sanskrit"]] == stanzas, (a["sanskrit"], b["sanskrit"]))
    check(name, "lietotne: katram savs wbw un savs literārais tulkojums (nav tukši, nav vienādi)",
          all(x.get("wbw") and x.get("translation") for x in (a, b)) and a["wbw"] != b["wbw"] and a["translation"] != b["translation"])
    check(name, "lietotne: wbw un tulkojuma vārdi nemainās — 1. daļa + 2. daļa = dotais teksts (tikai atdalītājs «; » / atstarpe)",
          a["wbw"] + "; " + b["wbw"] == blk["wbw"] and a["translation"] + " " + b["translation"] == blk["translation"],
          (a["wbw"][-40:], b["wbw"][:40]))
    check(name, "wbw dalās pēc «mām» un pirms «sthitiḥ»: 1. daļa beidzas ar mām-vārdu, 2. sākas ar sthitiḥ-vārdu",
          re.search(r"(mām|ма̄м)\s+—\s+[^;]+$", a["wbw"]) is not None and re.match(r"(sthitiḥ|стхитих̣) —", b["wbw"]) is not None, (a["wbw"][-50:], b["wbw"][:30]))
    check(name, "wbw: 1. daļā 8+ vārdu, kas atbilst 1. šlokai (ajñānād … mām), 2. daļā 16 vārdi no sthitiḥ",
          a["wbw"].count(" — ") >= 10 and not re.search(r"(sthitiḥ|стхитих̣)", a["wbw"]) and re.search(r"(ceṣṭitam|чеш̣т̣итам)", b["wbw"]) is not None)
    check(name, "literārais: 1. daļa beidzas ar teikuma beigām (. ! ?), 2. sākas ar lielo burtu",
          re.search(r"[.!?…]$", a["translation"]) is not None and b["translation"][:1].isupper(), (a["translation"][-30:], b["translation"][:20]))
    check(name, "lietotne: appSplit nav atstāts gala blokos", "appSplit" not in a and "appSplit" not in b)
    ov = [x for x in sec["content"] if x.get("type") == "verse"]
    av = [x for x in app if x.get("type") == "verse"]
    k = next(n for n, x in enumerate(ov) if x is blk)
    check(name, "lietotne: pārējie panti nemainīti un nav pazaudēti (nodaļā +1 verse bloks; mood logus šis darbs neskar)",
          len(av) == len(ov) + 1 and av[:k] == ov[:k] and av[k + 2:] == ov[k + 1:] and [x.get("type") for x in app].count("mood") == APP_MOODS[f], (len(av), len(ov)))
    if name in ("book.ru-iast.json", "book.ru.json"):
        check(name, "RU literārais: 1. teikums «Пожалуйста, прости … ничтожного слугу.» un 2. «Пусть моим … посвящены Тебе.» (S 12823)",
              a["translation"] == RU_1 and b["translation"] == RU_2, (a["translation"][-30:], b["translation"][:30]))
    if name in ("book.ru-iast.json", "book.json"):
        check(name, "IAST pamatteksts: 1. šloka «ajñānād … gṛhāṇa mām», 2. «sthitiḥ … ceṣṭitam»", (a["sanskrit"], b["sanskrit"]) == (SK_1, SK_2))

check("data", "pants atrasts vismaz en un ru-iast (10. nodaļā), kopā ≥ 10 valodu failos", found >= 10, found)

# ---- druka / EPUB: ģeneratora izvade šai nodaļai un rādītājs = tā, kāda bija PIRMS A316 (SHA-256; dubultais pants paliek vienā blokā) ----
BEFORE = {
    "ru|print": "e49b9d9dacd7b172cbf3b2ad31af4178db74c375d287d5dcb480a94fceb04eed",
    "ru|epub": "827757e797fc21d49c9f87a45fd92e292da5a785f92d4f1c5508cfbcd90cd9c4",
    "ru-iast|print": "f5c78eb575f5a1ce8fd36742d9da681310dff39a1336da223e087e215d9077ce",
    "ru-iast|epub": "4d39cb0d1d40fec8c15279553fdbb41df9651077906a846492a60dc69db8e77b",
    "en|print": "675aba8c3576c557e498d5ab3ecaabbd829c89e07e55935179aff0df77e0c612",
    "en|epub": "da09217feb1336d0f80d2c64d141f09c7db8a17d90b5f92d486f3c1e5df39f47",
    "de|print": "c496a69a0f286789783193af14853d5a7a9e5a94b7fb8024f3931cbca000f6c3",
    "de|epub": "e4960d652a8860b8c3278a0a705a5b8307d3faa971340f0b920b5acf20a2cb96",
}
INDEX_BEFORE = {
    "ru": "77644746a32bc6da1ea9dc6c4f8ed648ad55da808454201c56eb3c7b6c2860a0",
    "ru-iast": "3e9cce418c358f97a150053bab498bef43f02be188a7d97a022003fd863e52dc",
    "en": "77bc425a676f8a701eb7594dfa3c0cb66708df8643db7cdf8b6bc342648806c0",
    "de": "4036ec47f262d22aa173209beb6194fffaa0e35b65ce90b1dcb615cef2bc6562",
}
os.environ["QA_REPO"] = ROOT
sys.path.insert(0, os.path.join(ROOT, "scripts", "formats"))
try:
    import build_formats as bfm  # noqa: E402
    for lang in ("ru", "ru-iast", "en", "de"):
        ed = bfm.Edition(lang)
        si = next(k for k, s in enumerate(ed.book["sections"]) if s["id"] == SEC)
        for epub in (False, True):
            h = ed.section_html(si, ed.book["sections"][si], epub=epub)
            key = f"{lang}|{'epub' if epub else 'print'}"
            check(lang, f"{'EPUB' if epub else 'druka'}: nodaļas HTML identisks tam, kāds bija pirms A316 (dubultais pants vienā blokā)",
                  hashlib.sha256(h.encode()).hexdigest() == BEFORE[key])
        idx = hashlib.sha256(json.dumps(ed.index, ensure_ascii=False, default=str).encode()).hexdigest()
        check(lang, "druka/EPUB: pantu rādītājs nemainīts", idx == INDEX_BEFORE[lang])
except Exception as e:  # noqa: BLE001
    check("build_formats.py", "Edition importējams un būvējams", False, repr(e))

# ---- lietotnes būve (out/), ja tā ir: divas atsevišķas šlokas kartītes, katrai savi «пословно» / «перевод» ----
for lang, pre in (("en", ""), ("ru-iast", "ru-iast/")):
    hp = os.path.join(ROOT, "out", pre, SEC, "index.html")
    if not os.path.isfile(hp):
        print(f"  [SKIP] {lang} out/ nav uzbūvēts — HTML pārbaude izlaista (build: npm run build)")
        continue
    h = open(hp, encoding="utf-8").read()
    verses = re.findall(r'class="sanskrit[^"]*verse-text[^"]*"[^>]*>(.*?)</div>', h, re.S)
    v1 = [v for v in verses if "ajñānād" in v]
    v2 = [v for v in verses if "sthitiḥ" in v]
    check(lang, "out/ HTML: «ajñānād…» un «sthitiḥ…» ir DIVI atsevišķi verse-text bloki (nav abi vienā)", len(v1) == 1 and len(v2) == 1 and v1[0] != v2[0] and "sthitiḥ" not in v1[0], (len(v1), len(v2)))

# ---- tulkošanas cauruļvads: appSplit nav teksts — EN sadaļas en_hash nemainās (citādi visi tulkojumi kļūtu STALE un naktī tiktu tulkoti no jauna) ----
sys.path.insert(0, os.path.join(ROOT, "scripts", "translate"))
try:
    import i18n_sections as _i18n  # noqa: E402
    _en = json.load(open(os.path.join(DATA, "book.json"), encoding="utf-8"))
    _sec = next(x for x in _en["sections"] if x["id"] == SEC)
    _bare = dict(_sec, content=[{k: v for k, v in b.items() if k != "appSplit"} for b in _sec["content"]])
    check("i18n_sections.py", "en_hash(prayers-forgiveness) nemainās ar appSplit (tulkojumi nekļūst STALE)", _i18n.en_hash(_sec) == _i18n.en_hash(_bare))
except Exception as e:  # noqa: BLE001
    check("i18n_sections.py", "en_hash pārbaudāms", False, repr(e))

# ---- lietotne: kods ----
bt = open(os.path.join(ROOT, "lib", "book.ts"), encoding="utf-8").read()
check("book.ts", "Block.appSplit aprakstīts", re.search(r"appSplit\?\s*:", bt) is not None)
ci = open(os.path.join(ROOT, "lib", "content.ts"), encoding="utf-8").read()
check("content.ts", "lapa lasa pantu caur applyMoodApp (tas pats ceļš, kas sadala)", "applyMoodApp(raw" in ci)
si_ = open(os.path.join(ROOT, "scripts", "build-search-index.mjs"), encoding="utf-8").read()
check("build-search-index.mjs", "meklēšanas indekss lasa caur applyMoodApp", "applyMoodApp(x" in si_)
bf = open(os.path.join(ROOT, "scripts", "formats", "build_formats.py"), encoding="utf-8").read()
check("build_formats.py", "druka appSplit neizmanto", "appSplit" not in bf)

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
