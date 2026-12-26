"""A95 — Satkirti msg 10431 (26.12.2026 13:48), «готово» nodaļai «Порядок подношения бхоги», versija 32 (S msg 10442 apstiprināja formu; ievada rindkopa par ačamanu/gāyatrī/āsanu — S msg 10460, S paša teksts msg 10472), burtiski:
«Всё, это готово для книги… за ночь её туда внедрить… главное, чтоб была одна стилистика этой книги…
У тебя там уже есть какая-то схема всех этих разделов, подразделов… Внедряем её в книгу».
Pieņemšanas kritēriji: (1) teksts = galīgā versija (29) vārds vārdā (40 numurēti soļi, sadaļas 7.1–7.9); (2) forma = kā pārējās nodaļās
(vienīgās atšķirības no S versijas 29 teksta — fixture: atsauces ar vietas vārdiem; «Стандарты» 8 «Радхе-Кришне»→«Радха-Кришне», «Радхи-Кришны»→«Радха-Кришны»;
«Стандарты» 7 — 28. solī «Шри Шри Радха-Кришны»; EN 28. solī «Śrī Śrī Rādhā-Kṛṣṇa»)
(esošie bloku tipi; sadaļu numurus veido lietotne, tāpēc virsraksti bez «7.x», atsauces uz punktiem — ar vietas vārdiem).

Pārbaude data/book.ru-iast.json, book.ru.json, book.json (EN) pret fixture s_a95_bhoga_offering.json (RU teksts no versijas faila):
  a) apakšnodaļu secība un nosaukumi (7.2–7.9);
  b) 40 soļi (instruction bloki) secībā, RU/ru-iast teksts (bez ⟦⟧) = versija; EN — tikpat soļu, katrs sadaļā pēc versijas;
  c) visas mantras secībā (ru-iast/EN — IAST rindas, ru — kirilicas translit.), katrai wbw (bez iekavām un bez «или»/«or» ārpus vā);
  d) ievads: 6 teksti, 4 apakšvirsraksti, vārdu tabula (5 rindas); nav «Другие варианты»/«Other variations», nav vecā ievada;
  e) «Настроение Гурудева»: 13 citāti nemainīti (SHA1 pret commit 8fec99e), izvietojums pa sadaļām; citās valodās nodaļa nemainīta;
  f) nav atsauču ar punktu numuriem («пункт», «раздел 7.»);
  g) wbw («Стандарты» 82): viena vārda viena nozīme visā nodaļā (izņemot homogrāfu «sa»); kuru — «окажите»/«please offer», kṛpayā — «по милости»/«by mercy»;
  h) scripts/moods/apply_moods.py + moods.json uz datu kopijas dod TIEŠI šo izvietojumu en/ru-iast (ru — līdz verse laukiem, ko ru failā raksta tikai skripts),
     citās valodās — veco apakšnodaļu struktūru (tulkošanas nakts tr.py palaiž apply_moods.py).
usage: python s_a95_bhoga_offering.py [data mape]
"""
import hashlib
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "translate"))
from iast_to_cyrillic import translit  # noqa: E402

DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "data")
FX = json.load(open(os.path.join(HERE, "s_a95_bhoga_offering.json"), encoding="utf-8"))
SID = "offering-bhoga"
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def strip(t):
    return re.sub(r"[⟦⟧]", "", t or "")


def h(e):
    return hashlib.sha1(json.dumps(e, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def sec_of(fn):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    return [s for s in d["sections"] if s["id"] == SID][0]


def all_blocks(sec):
    for b in sec["content"]:
        yield "", b
    for u in sec["subsections"]:
        for b in u["content"]:
            yield u["id"], b


for fn, lang in (("book.ru-iast.json", "ru-iast"), ("book.ru.json", "ru"), ("book.json", "en")):
    sec = sec_of(fn)
    subs = sec["subsections"]
    # a) apakšnodaļas
    check(fn, "a apakšnodaļu id secība (7.2–7.9)", [u["id"] for u in subs] == FX["sub_ids"], [u["id"] for u in subs])
    titles = FX["sub_titles_en"] if lang == "en" else FX["sub_titles_ru"]
    check(fn, "a apakšnodaļu nosaukumi", {u["id"]: u["title"] for u in subs} == titles, {u["id"]: u["title"] for u in subs})
    # b) soļi
    steps = [(uid, strip(b["content"])) for uid, b in all_blocks(sec) if b["type"] == "instruction"]
    check(fn, "b 40 soļi (instruction)", len(steps) == 40, len(steps))
    want_sub = [(sid, n) for sid, ns in FX["sub_steps"].items() for n in ns]
    check(fn, "b soļi pa sadaļām kā versijā", [s[0] for s in steps] == [w[0] for w in want_sub], [s[0] for s in steps][:5])
    if lang != "en":
        bad = [n for (sid, n), (_, t) in zip(want_sub, steps) if t != FX["steps"][str(n)]]
        check(fn, "b soļu teksts = versija vārds vārdā", not bad, bad)
    else:
        check(fn, "b EN soļi nav tukši", all(len(t) > 10 for _, t in steps), "")
    # c) mantras
    verses = [b for _, b in all_blocks(sec) if b["type"] == "verse"]
    got = [l for v in verses for l in v["sanskrit"].split("\n")]
    want = [translit(l) for l in FX["mantra_lines"]] if lang == "ru" else FX["mantra_lines"]
    check(fn, "c mantru rindas = versija secībā (44)", got == want, (len(got), len(want)))
    check(fn, "c mantru bloki = 23", len(verses) == len(FX["mantras"]), len(verses))
    check(fn, "c katrai mantrai ir wbw", all(v.get("wbw") for v in verses), "")
    check(fn, "c wbw bez iekavām", not any("(" in v["wbw"] or ")" in v["wbw"] for v in verses), "")
    meanings = [m.split(" — ", 1)[1] for v in verses for m in v["wbw"].rstrip(".").split("; ") if " — " in m]
    bad_or = [m for m in meanings if re.search(r"(^|[ ,])(или|либо|or|either)([ ,]|$)", m) and m not in ("или", "or")]
    check(fn, "c wbw nozīmēs nav «или»/«or»", not bad_or, bad_or)
    # d) ievads
    intro = [b for b in sec["content"] if b["type"] != "mood"]
    texts = [strip(b["content"]) for b in intro if b["type"] == "text"]
    subt = [b["content"] for b in intro if b["type"] == "subtitle"]
    tbl = [b for b in intro if b["type"] == "table"]
    check(fn, "d ievads: 7 teksti,4 apakšvirsraksti, 1 tabula", (len(texts), len(subt), len(tbl)) == (7, 4, 1), (len(texts), len(subt), len(tbl)))
    if lang != "en":
        guru_txt = [strip(b["content"]) for u in subs if u["id"] == "guru-ceremony" for b in u["content"] if b["type"] == "text"]
        q22 = [strip(b["content"]) for u in subs if u["id"] == "bhoga-procedure" for b in u["content"] if b["type"] == "text"]
        # ru failā latīņu IAST fragmenti ((pādya), (ācamanīya)) ir kirilicas translit. (kā visā grāmatas ru failā)
        exp6 = [re.sub(r"\(([a-zāīūṛṣṇṭḍśñḥṁ-]+)\)", lambda m: "(" + translit(m.group(1)) + ")", t) if lang == "ru" else t for t in FX["texts"][:7]]
        check(fn, "d ievada 7 teksti = versija", texts == exp6, texts)
        check(fn, "d sadaļu teksti («Церемония для Гурудева» ievads, citāts pie 22. soļa) = versija", guru_txt + q22 == FX["texts"][7:9], guru_txt + q22)
        check(fn, "d apakšvirsraksti = versija", subt == FX["subtitles"], subt)
        t = tbl[0] if tbl else {"header": [], "rows": []}
        check(fn, "d vārdu tabula = versija", t["header"] == FX["table"]["header"] and [r["cells"] for r in t["rows"]] == FX["table"]["rows"], t)
    else:
        check(fn, "d EN tabula 5 rindas", tbl and len(tbl[0]["rows"]) == 5, "")
    # S msg 10460 (26.12.2026): «пуджари, когда совершает ачаман, читает гаятри, это вне алтаря, а на алтаре… всегда делает это на асане» — rindkopa ievadā TIEŠI pirms «Первая панча-патра — личная.»
    cont = [(b["type"], strip(b.get("content", ""))) for b in intro]
    pi = [i for i, (ty, c) in enumerate(cont) if ty == "subtitle" and c in ("Первая панча-патра — личная.", "The first pañca-pātra is personal.")]
    note = cont[pi[0] - 1] if pi and pi[0] > 0 else ("", "")
    if lang != "en":
        check(fn, "d S 10460: ievadā pirms «Первая панча-патра» rindkopa par ačamanu/gāyatrī un āsanu", note[0] == "text" and "асан" in note[1] and "гаятри" in note[1] and "ачаман" in note[1], note)
        check(fn, "d S 10472: rindkopas formulējums burtiski (S paša teksts)", note == ("text", "Все действия, связанные с поклонением, включая ачаман, чтение гаятри и непосредственное служение Божествам, следует совершать на асане — коврике, предназначенном для служения."), note)
    else:
        check(fn, "d S 10460: EN ievadā pirms «first pañca-pātra» rindkopa par ācamana/gāyatrī un āsana", note[0] == "text" and "ācamana" in note[1] and "gāyatrī" in note[1] and "āsana" in note[1], note)
        check(fn, "d S 10472: EN rindkopas formulējums", note == ("text", "All activities connected with worship, including ācamana, chanting gāyatrī and direct service to the Deities, should be performed on an āsana, a mat intended for service."), note)
    _all = json.dumps(sec, ensure_ascii=False)
    check(fn, "d S 10466/10472: vecās frāzes (v30, v31) nav", "Личный ачаман пуджари совершает" not in _all and "Ачаман и чтение гаятри пуджари совершает" not in _all and "performs ācamana and chants" not in _all and "personal ācamana" not in _all, "")
    alltxt = json.dumps(sec, ensure_ascii=False)
    check(fn, "d nav «Другие варианты» / «Other variations»", "Другие варианты" not in alltxt and "Other variations" not in alltxt, "")
    old_markers = ["Порядок подношения пищи", "считать себя падшим", "Вымойте пол", "Мы должны предлагать", "We should offer the", "Clean floor", "падшим и недостойным"]
    check(fn, "d нет старого текста", not any(m in alltxt for m in old_markers), [m for m in old_markers if m in alltxt])
    # e) mood
    moods = [(uid, b) for uid, b in all_blocks(sec) if b["type"] == "mood"]
    place = {}
    hashes = {}
    for uid, b in moods:
        items = [b] + b.get("more", [])
        place[uid] = [[i["source"]["nr"], i["source"]["timecode"]] for i in items]
        for i in items:
            hashes[i["source"]["nr"] + "|" + i["source"]["timecode"]] = h({k: v for k, v in i.items() if k not in ("type", "more")})
    check(fn, "e 13 citāti kopā", sum(len(v) for v in place.values()) == 13, {k: len(v) for k, v in place.items()})
    check(fn, "e citātu izvietojums pa sadaļām", place == FX["mood_placement"], place)
    check(fn, "e citāti nemainīti burtiski (SHA1 pret 8fec99e)", hashes == FX["mood_hash"][lang], [k for k in hashes if hashes.get(k) != FX["mood_hash"][lang].get(k)])
    check(fn, "e mood bloks katras sadaļas sākumā", all((sec["content"] if uid == "" else [u for u in subs if u["id"] == uid][0]["content"])[0] is b for uid, b in moods), "")
    # f) atsauces
    if lang != "en":
        check(fn, "f nav «пункт» / «раздел 7.»", not re.search(r"пункт|раздел\w* 7\.", strip(alltxt)), re.findall(r"пункт\w*|раздел\w* 7\.\d", strip(alltxt)))

# g) wbw viena nozīme
import collections  # noqa: E402
for fn, lang in (("book.ru-iast.json", "ru-iast"), ("book.ru.json", "ru"), ("book.json", "en")):
    sec = sec_of(fn)
    mean = collections.defaultdict(set)
    for _, b in all_blocks(sec):
        if b["type"] == "verse":
            for part in b["wbw"].rstrip(".").split("; "):
                w, m = part.split(" — ", 1)
                mean[w].add(m)
    multi = {w: sorted(m) for w, m in mean.items() if len(m) > 1 and w not in ("sa", translit("sa"))}
    check(fn, "g viena vārda viena nozīme nodaļā", not multi, multi)
    for w, want in (("kuru", {"ru-iast": "окажите", "ru": "окажите", "en": "please offer"}), ("kṛpayā", {"ru-iast": "по милости", "ru": "по милости", "en": "by mercy"})):
        key = translit(w) if lang == "ru" else w
        check(fn, f"g {w} = «{want[lang]}»", mean.get(key) == {want[lang]}, mean.get(key))

# h) apply_moods.py + moods.json (A95)
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
tmp = tempfile.mkdtemp(prefix="a95_moods_")
try:
    os.makedirs(os.path.join(tmp, "scripts", "moods"))
    os.makedirs(os.path.join(tmp, "data"))
    for f in ("apply_moods.py", "moods.json"):
        shutil.copy(os.path.join(HERE, "..", "..", "scripts", "moods", f), os.path.join(tmp, "scripts", "moods", f))
    for f in os.listdir(DATA):
        if re.fullmatch(r"book(\.[a-z-]+)?\.json", f):
            shutil.copy(os.path.join(DATA, f), os.path.join(tmp, "data", f))
    r = subprocess.run([sys.executable, os.path.join(tmp, "scripts", "moods", "apply_moods.py")], capture_output=True, text=True, timeout=250)
    check("apply_moods.py", "h palaižas bez kļūdas", r.returncode == 0, r.stderr[-300:])

    def nostore(o):  # ru failā verse lauku rakstīs tikai skripts
        if isinstance(o, dict):
            return {k: nostore(v) for k, v in o.items() if k != "verse"}
        if isinstance(o, list):
            return [nostore(v) for v in o]
        return o
    for fn in ("book.ru-iast.json", "book.json", "book.ru.json"):
        got = [x for x in json.load(open(os.path.join(tmp, "data", fn), encoding="utf-8"))["sections"] if x["id"] == SID][0]
        cur = sec_of(fn)
        same = (nostore(got) == nostore(cur)) if fn == "book.ru.json" else got == cur
        check(fn, "h apply_moods.py dod tieši committēto nodaļas izvietojumu (en/ru-iast/ru)", same, "izvietojums atšķiras")
    for lang in FX["other_langs_sha"]:
        got = [x for x in json.load(open(os.path.join(tmp, "data", f"book.{lang}.json"), encoding="utf-8"))["sections"] if x["id"] == SID][0]
        pl = {}
        for uid, b in all_blocks(got):
            if b["type"] == "mood":
                pl[uid] = [[i["source"]["nr"], i["source"]["timecode"]] for i in [b] + b.get("more", [])]
        check(f"book.{lang}.json", "h apply_moods.py: apakšnodaļas un citātu izvietojums paliek vecais",
              [u["id"] for u in got["subsections"]] == FX["old_sub_ids"] and pl == FX["old_mood_placement"], (pl, [u["id"] for u in got["subsections"]]))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# citas valodas: nodaļa nemainīta (A95 — tikai RU + ru-iast + EN)
for lang, want in FX["other_langs_sha"].items():
    s = sec_of(f"book.{lang}.json")
    check(f"book.{lang}.json", "nodaļa paliek iepriekšējā versijā", h(s) == want, h(s))

print(f"A95: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
