"""A95 — Satkirti msg 10431 (26.12.2026 13:48), «готово» nodaļai «Порядок подношения бхоги», versija 32 (S msg 10442 apstiprināja formu; ievada rindkopa par ačamanu/gāyatrī/āsanu — S msg 10460, S paša teksts msg 10472), burtiski:
«Всё, это готово для книги… за ночь её туда внедрить… главное, чтоб была одна стилистика этой книги…
У тебя там уже есть какая-то схема всех этих разделов, подразделов… Внедряем её в книгу».
A95 v39 (Satkirti «Закрыто» msg 10809, 27.12.2026; msg 10767, 10773–10782, 10788, 10789, 10794, 10803, 10804): teksts = «2026.12.27_А95 Порядок подношения бхоги — версия 39.md» burtiski
(izņemot tās pašas «Стандарты» 7/8 adaptācijas): 7.1 — 5.↔6. (rokas/zvaniņš, tad priekškars «звоня в колокольчик»), «śrī viṣṇu» atsevišķs pants + teksts «Произнося…»;
7.4 ievads «Все действия совершайте, звоня в колокольчик…»; 13., 19. «сопровождая слова мантры жестами рук»; 22. (pūšamā gliemežvāķa riņķi); 29. bez «трижды»; 32. bez «один раз/трижды»;
ievads 4 rindkopas, bez vārdu tabulas virsraksta; tabula (BEZ galvenes) + 3 panča-patru punkti — nodaļas BEIGĀS pēc 40. soļa; zīmējumi 5+6 (7.1), 1+2+4 (7.4 un 7.5) —
bloks «image-row» ar tiem pašiem parakstiem; 3. zīmējums netiek lietots. Tālāk (v32) — vēsturiskais apraksts:
Pieņemšanas kritēriji: (1) teksts = galīgā versija (29) vārds vārdā (40 numurēti soļi, sadaļas 7.1–7.9); (2) forma = kā pārējās nodaļās
(vienīgās atšķirības no S versijas 29 teksta — fixture: atsauces ar vietas vārdiem; «Стандарты» 8 «Радхе-Кришне»→«Радха-Кришне», «Радхи-Кришны»→«Радха-Кришны»;
«Стандарты» 7 — 28. solī «Шри Шри Радха-Кришны»; EN 28. solī «Śrī Śrī Rādhā-Kṛṣṇa»)
(esošie bloku tipi; sadaļu numurus veido lietotne, tāpēc virsraksti bez «7.x», atsauces uz punktiem — ar vietas vārdiem).

Pārbaude data/book.ru-iast.json, book.ru.json, book.json (EN) pret fixture s_a95_bhoga_offering.json (RU teksts no versijas faila):
  a) apakšnodaļu secība un nosaukumi (7.2–7.9);
  b) 42 soļi (instruction bloki; A303) secībā, RU/ru-iast teksts (bez ⟦⟧) = versija; EN — tikpat soļu, katrs sadaļā pēc versijas;
  c) visas mantras secībā (ru-iast/EN — IAST rindas, ru — kirilicas translit.), katrai wbw (bez iekavām un bez «или»/«or» ārpus vā);
  d) ievads: 6 teksti, 4 apakšvirsraksti, vārdu tabula (5 rindas); nav «Другие варианты»/«Other variations», nav vecā ievada;
  e) «Настроение Гурудева»: 8 citāti nemainīti (S msg 10651, 27.12.2026: «„Порядок подношения бхоги“, 7, „Настроение Гурудева“, 5 цитат: вторую убираем. 7.5 „Подношение Божествам“, „Настроение Гурудева“, 4 цитаты: все убираем.») (SHA1 pret commit 8fec99e), izvietojums pa sadaļām; citās valodās nodaļa nemainīta;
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


LAT = r"[A-Za-zāīūṛṝḷṅñṭḍṇśṣṁṃḥ][A-Za-zāīūṛṝḷṅñṭḍṇśṣṁṃḥ'’-]*(?: [A-Za-zāīūṛṝḷṅñṭḍṇśṣṁṃḥ'’-]+)*"


def ru_fix(t, lang):
    """ru faila Sanskrit (latīņu IAST fragmenti tekstā) = kirilicas translit., kā visā grāmatas ru failā."""
    return re.sub(LAT, lambda m: translit(m.group(0)), t) if lang == "ru" else t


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
    # A259 (S msg 11364/11367): aiz 7.9 — 7.10 «pujari-sheet» (saturu pārbauda s_a259)
    # A240 (S msg 10897): aiz 7.8 «Завершение» — papildu 7.9 «explanations» («Пояснения»; saturu pārbauda s_a240); šeit — 7.1–7.8 kā v39
    check(fn, "a apakšnodaļu id secība (7.2–7.11; A240: 7.9 «explanations»; A259: 7.10 «pujari-sheet»; A299 msg 12305: 7.11 «pujari-sheet-short» pēdējā)", [u["id"] for u in subs] == FX["sub_ids"] + ["explanations", "pujari-sheet", "pujari-sheet-short"], [u["id"] for u in subs])
    titles = FX["sub_titles_en"] if lang == "en" else FX["sub_titles_ru"]
    check(fn, "a apakšnodaļu nosaukumi (7.9 — A240)", {u["id"]: u["title"] for u in subs if u["id"] not in ("explanations", "pujari-sheet", "pujari-sheet-short")} == titles, {u["id"]: u["title"] for u in subs})
    # b) soļi
    steps = [(uid, strip(b["content"])) for uid, b in all_blocks(sec) if b["type"] == "instruction"]
    check(fn, "b 42 soļi (instruction; A303 msg 12441/12445: +2 soļi 7.1)", len(steps) == 42, len(steps))
    want_sub = [(sid, n) for sid, ns in FX["sub_steps"].items() for n in ns]
    check(fn, "b soļi pa sadaļām kā versijā", [s[0] for s in steps] == [w[0] for w in want_sub], [s[0] for s in steps][:5])
    if lang != "en":
        bad = [n for (sid, n), (_, t) in zip(want_sub, steps) if t != ru_fix(FX["steps"][str(n)], lang)]
        check(fn, "b soļu teksts = versija vārds vārdā", not bad, bad)
    else:
        check(fn, "b EN soļi nav tukši", all(len(t) > 10 for _, t in steps), "")
    # c) mantras
    verses = [b for _, b in all_blocks(sec) if b["type"] == "verse"]
    got = [l for v in verses for l in v["sanskrit"].split("\n")]
    want = [translit(l) for l in FX["mantra_lines"]] if lang == "ru" else FX["mantra_lines"]
    check(fn, "c mantru rindas = versija secībā (44)", got == want, (len(got), len(want)))
    check(fn, "c mantru bloki = 24 (v39: «śrī viṣṇu» atsevišķi)", len(verses) == len(FX["mantras"]), len(verses))
    check(fn, "c katrai mantrai ir wbw", all(v.get("wbw") for v in verses), "")
    check(fn, "c wbw bez iekavām", not any("(" in v["wbw"] or ")" in v["wbw"] for v in verses), "")
    meanings = [m.split(" — ", 1)[1] for v in verses for m in v["wbw"].rstrip(".").split("; ") if " — " in m]
    bad_or = [m for m in meanings if re.search(r"(^|[ ,])(или|либо|or|either)([ ,]|$)", m) and m not in ("или", "or")]
    check(fn, "c wbw nozīmēs nav «или»/«or»", not bad_or, bad_or)
    # d) ievads (A95 v39: 4 teksti, bez apakšvirsrakstiem un tabulas; tabula + 3 punkti — nodaļas BEIGĀS pēc 40. soļa)
    intro = [b for b in sec["content"] if b["type"] != "mood"]
    texts = [strip(b["content"]) for b in intro if b["type"] == "text"]
    # S msg 11250–11271, 29.12.2026 (A257): ievadā 5. teksts «Все действия поклонения совершайте, звоня в колокольчик.»
    check(fn, "d ievads: tikai 1 teksts (v39 «Вступление»; A304: pārējie → 7.9), bez apakšvirsrakstiem/tabulas/punktiem",
          [b["type"] for b in intro] == ["text"], [b["type"] for b in intro])  # A304 (S msg 12455/12469): 4 noteikumi → 7.9 (s_a304)
    if lang != "en":
        check(fn, "d ievada 1. teksts = v39 (A304: pārējie → 7.9)", texts == [ru_fix(t, lang) for t in FX["intro_texts"][:1]], texts)
        guru_txt = [strip(b["content"]) for u in subs if u["id"] == "guru-ceremony" for b in u["content"] if b["type"] == "text"]
        q22 = [strip(b["content"]) for u in subs if u["id"] == "bhoga-procedure" for b in u["content"] if b["type"] == "text"]
        check(fn, "d 7.4 bez text bloka (S msg 11265–11267, 29.12.2026: «Нет, убери оттуда (из 7.4)»)", guru_txt == [], guru_txt)
        check(fn, "d citāts pie 22. soļa nemainīts", q22 == ["«Я предлагаю эту пищу вместе с листьями туласи и водой»."], q22)
        prep = [u for u in subs if u["id"] == "preparation"][0]["content"]
        vt = [strip(b["content"]) for b in prep if b["type"] == "text"]
        check(fn, "d 7.1: «Произнося «śrī viṣṇu», окропите…» (v39)", vt == [ru_fix(FX["vishnu_text"], lang)], vt)
    else:
        check(fn, "d EN: ievadā tieši 1 teksts (A304: pārējie → 7.9, s_a304)", len(texts) == 1 and texts[0].startswith("Bhoga is offered"), texts)
    # A240 (S msg 10897): v39 tabula + 3 panča-patru punkti no nodaļas beigām pārcelti uz 7.9 «Пояснения» (8 rindas, marker none — s_a240);
    # 7.8 «Завершение» beidzas ar 40. soli «Вымойте тарелки…»
    last = [u for u in subs if u["id"] == "concluding-duties"][0]["content"]
    check(fn, "d A240: 7.8 beidzas ar 40. soli (instruction), bez tabulas un saraksta", [b["type"] for b in last] == ["instruction"] * 5, [b["type"] for b in last])
    # 5↔6 (7.1): 5. = rokas/zvaniņš, 6. = aizvērt priekškaru, zvanot zvaniņam (v39 msg 10788/10794)
    st5 = steps[6][1]  # A303: 7. solis (bija 5.)
    st6 = steps[7][1]
    if lang != "en":
        check(fn, "d 7.1: 7. punkts (A303) = «Очистите колокольчик водой…», 8. = «Звоня в колокольчик, закройте занавес алтаря»",
              st5.startswith("Очистите колокольчик") and st6 == "Звоня в колокольчик, закройте занавес алтаря.", (st5, st6))  # S msg 11254, 29.12.2026
        check(fn, "d p.29: «слив её» без «трижды»", "трижды" not in steps[30][1], steps[30][1])
        check(fn, "d p.32: v39 teksts bez «один раз»/«трижды зачерпните»", "один раз" not in steps[33][1] and "трижды зачерпните" not in steps[33][1], steps[33][1])
    else:
        check(fn, "d EN 7.1: 5. = purify hands/bell; 6. = close curtain ringing the bell", st5.startswith("Purify the bell") and "bell" in st6 and st6.startswith("While ringing the bell, close"), (st5, st6))  # S msg 11254, 29.12.2026
        check(fn, "d EN p.29, p.32 bez «three times»", "three times" not in steps[30][1] and "three times" not in steps[33][1], (steps[30][1], steps[33][1]))
    # zīmējumi (S 10767, 10773–10782, 10788, 10803): image-row bloki; pēc noteiktām mantrām; 3. zīmējums netiek lietots
    rows = [(uid, i, b) for uid in [u["id"] for u in subs] for i, b in enumerate([u for u in subs if u["id"] == uid][0]["content"]) if b["type"] == "image-row" and not any(("gesture-7-hands-over-bhoga" in x["src"] or "gesture-8-conch-sprinkle" in x["src"]) for x in b["images"])]  # A305c, A328: 7.5 vienattēla rindas (07, 08) — s_a305c, s_a328
    check(fn, "d 3 attēlu rindas (7.1, 7.4, 7.5)", [r[0] for r in rows] == ["preparation", "guru-ceremony", "bhoga-procedure"], [r[0] for r in rows])
    for (uid, i, b), spec in zip(rows, FX["images"]):
        cont = [u for u in subs if u["id"] == uid][0]["content"]
        prev = cont[i - 1]
        word = spec["after"].split(":")[1]
        want_prev = prev["type"] == "verse" and prev["sanskrit"].split("\n")[-1].startswith(word) if word != "āvāhayāmi" else prev["type"] == "verse" and prev["sanskrit"].startswith(word)
        check(fn, f"d attēlu rinda {uid} atrodas tūlīt aiz mantras «{word}»", want_prev or (lang == "ru" and prev["type"] == "verse"), prev)
        imgs = b["images"]
        check(fn, f"d {uid}: attēli secībā kā v39 ({len(spec['row'])} gab.), alt nav tukšs", [x["src"] for x in imgs] == [r[0] for r in spec["row"]] and all(x.get("alt") for x in imgs), [x["src"] for x in imgs])
        caps = [strip(x.get("caption", "")) for x in imgs]
        wantc = []
        for r in spec["row"]:
            c = r[1] + (" — " + r[2] if r[2] else "")
            wantc.append(c)
        if lang == "ru-iast":
            check(fn, f"d {uid}: paraksti = v39", caps == wantc, caps)
        elif lang == "ru":
            check(fn, f"d {uid}: paraksti = v39 (kirilicas translit.)", caps == [ru_fix(c, lang) for c in wantc], caps)
        else:
            check(fn, f"d {uid}: EN paraksti — Sanskrit rinda tā pati", [c.split(" — ")[0] for c in caps] == [r[1] for r in spec["row"]], caps)
    allsrc = {x["src"] for _, _, b in rows for x in b["images"]}
    check(fn, "d 3. zīmējums netiek lietots; tikai 1, 2, 4, 5, 6 (A282: 5, 6 — jaunie faili)", allsrc == {"bhoga/gesture-%s.jpg" % n for n in ("1-palms-up", "2-palms-down", "4-welcome", "5-water-palm-heart", "6-drops-on-head")}, allsrc)
    for src in allsrc:
        check(fn, f"d attēla fails {src} eksistē (public/media)", os.path.isfile(os.path.join(HERE, "..", "..", "public", "media", src)), src)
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
    check(fn, "e 9 citāti kopā (S msg 10651: ievadā 4 — otro (CA 565, 00:03:29) neliekam; 7.5 «Подношение Божествам» — nav «Настроение Гурудева»; A322 S 12872: +CA 452 7.7 beigās = 9)", sum(len(v) for v in place.values()) == 9, {k: len(v) for k, v in place.items()})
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
