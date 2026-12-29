"""A270 — Satkirti msg 11492 (29.12.2026), burtiski (А262, тема 11): «Шриваса Тхакур сказал своему брату Шрираме Пандиту: „Принеси воду для абхишеки“. И они начали омывать Махапрабху,
а другие преданные воспевали „Пуруша-сукту“. Хороший вариант. Надо поставить это в „Настроение Гурудева“, где Чайтанью Махапрабху омывают, там, где пуджа идёт. Весь стих не ставь,
просто напиши, что воспевали „Пуруша-сукту“».
Pieņemšana: nodaļa 5 «Порядок арчаны», apakšnodaļa 5.8 «Снана (омовение)» (id 8-snana) — SĀKUMĀ jauns «Настроение Гурудева» bloks ar citātu CA 3047 («Sri Prem Prayojan - 2018-04-26 - Goura-Achar and Goura-Vichar»,
bloka sākums 00:55:52): VESELS fragments no «Śrīvāsa Ṭhākura … told his brother, Śrīrāma Paṇḍita, "Bring water for abhiṣeka"» līdz «…while other devotees were chanting Puruṣa-sūkta.» (stāstījums starp tiem —
Mukunda, Gadādhara Paṇḍita, sievietes pie Gaṅgā, abhiṣeka — ir par abhišeku, iekļauts pilnībā); Himna «sahasra-śīrṣā…» NAV (S 11492). S 11499: pievienots Caitanya-bhāgavata pants — verse lauks, place «before»: Madhya-khaṇḍa 9.30 («advaita-śrīvāsa-ādi yateka pradhāna / paḍiyā puruṣa-sūkta karāyena snāna»);
teksts un numurs pārbaudīti: wisdomlib (Bhumipati Dāsa) 2.9.30 un Versebase nr. 19387 (Śrī Caitanya-bhāgavata Madhya-khaṇḍa 2.9.30) — sakrīt; book.ru.json mood pantus neglabā. Izlīdzināts pēc «Стандарты» r.16: izņemti «(..)», «Oh,»/«О…», «was saying … he told»
dubultojums un divkāršie «they» (EN), RU «Гададхара Пандит» (uzruna). Saites uz atšifrējumu (script_en_url) un audio (dwnld_url) no DB. Transkripta lappuse public/transcripts/3047-en.html + kartējums.
Faili: data/book.json, data/book.ru.json, data/book.ru-iast.json, scripts/moods/moods.json.
# tehniskais slieksnis Lipikāra, nav S noteikums: nav — visas pārbaudes ir S vārdi un avoti.
usage: python s_a270_snana_srivasa_purusa_sukta.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

EN = ('Śrīvāsa Ṭhākura told his brother, Śrīrāma Paṇḍita, "Bring water for abhiṣeka." He told Mukunda, "Oh Mukunda, bring the paraphernalia for the pūjā." '
      '"Gadādhara Paṇḍita, bring some garlands and some change of clothes." And the ladies of the house were running to the Gaṅgā, and they were bringing pots and everything, '
      'and they arranged to do the abhiṣeka of Mahāprabhu. So then the devotees were pouring the water on Mahāprabhu, and His caraṇāmṛta was flowing everywhere '
      'while other devotees were chanting Puruṣa-sūkta.')
RU = ('Шриваса Тхакур сказал своему брату, Шрираме Пандиту: «Принеси воду для абхишеки». Он сказал Мукунде: «О, Мукунда, принеси всё необходимое для пуджи». '
      '«Гададхара Пандит, принеси гирлянды и свежие одежды». А женщины из дома побежали к Ганге, принесли горшки и всё необходимое и приготовились провести абхишеку Махапрабху. '
      'Затем преданные стали лить воду на Махапрабху, и Его чаранамрита текла повсюду, пока другие преданные воспевали Пуруша-сукту.')
SANSKRIT = "advaita-śrīvāsa-ādi yateka pradhāna\npaḍiyā puruṣa-sūkta karāyena snāna"
VERSE_EN = "All the exalted devotees, headed by Advaita and Śrīvāsa, bathed the Lord while reciting the Puruṣa-sūkta."
VERSE_RU = "Все старшие преданные во главе с Адвайтой и Шривасой омывали Господа, читая «Пуруша-сукту»."
REF_EN = "Śrī Caitanya-bhāgavata Madhya-khaṇḍa 9.30"
REF_RU = "Шри Чайтанья-бхагавата, Мадхья-кханда, 9.30"
G = "https://drive.google.com/file/d/%s/view"
SRC = {"title": "Sri Prem Prayojan - 2018-04-26 - Goura-Achar and Goura-Vichar", "date": "2018-04-26", "nr": "3047", "timecode": "00:55:52",
       "transcript_url": G % "1yF5GrMCPHM58hrX_IgGy2TV1NOo2GDSp", "audio_url": G % "1SLmpFlkt-A3J_ulkHYIhN_hXOOsXWW5X"}


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def nodes(b):
    for s in b["sections"]:
        yield s
        for u in s.get("subsections") or []:
            yield u


for fn, lang in (("book.json", None), ("book.ru.json", "ru"), ("book.ru-iast.json", "ru-iast")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    n = [x for x in nodes(d) if x["id"] == "8-snana"][0]
    moods = [b for b in n["content"] if b.get("type") == "mood"]
    check(fn, "5.8 «Снана» (8-snana): viens mood bloks apakšnodaļas sākumā", len(moods) == 1 and n["content"][0] is moods[0], len(moods))
    m = moods[0]
    check(fn, "citāts CA 3047: quote (EN) = galīgais teksts", m["quote"] == EN, m["quote"])
    if lang:
        check(fn, "RU translation = galīgais teksts", m["translation"] == RU, m["translation"])
    else:
        check(fn, "EN: translation tukšs", m["translation"] == "", m["translation"][:40])
    check(fn, "avots = DB dati", m["source"] == SRC, m["source"])
    check(fn, "nav «more»", "more" not in m, list(m))
    if lang == "ru":
        check(fn, "book.ru.json: mood pantus neglabā", "verse" not in m, m.get("verse"))
    else:
        want = {"sanskrit": SANSKRIT, "translation": VERSE_EN if lang is None else VERSE_RU, "ref": REF_EN if lang is None else REF_RU, "place": "before"}
        check(fn, "S 11499: verse = Caitanya-bhāgavata Madhya-khaṇḍa 9.30 (sanskrits, tulkojums, avots), place «before»", m.get("verse") == want, m.get("verse"))
    check(fn, "Himnas «sahasra-śīrṣā…» NAV (S 11492: «Весь стих не ставь»)", "sahasra" not in json.dumps(m, ensure_ascii=False).lower() and "сахасра" not in json.dumps(m, ensure_ascii=False).lower(), "")
    check(fn, "nav «(..)», «О…», «was saying»", "(..)" not in json.dumps(m, ensure_ascii=False) and "О…" not in json.dumps(m, ensure_ascii=False) and "was saying" not in m["quote"], "")
    check(fn, "«Пуруша-сукта»/«Puruṣa-sūkta» minēts, un «абхишека/abhiṣeka» minēts", ("Puruṣa-sūkta" in m["quote"]) and (lang is None or "Пуруша-сукту" in m["translation"]), "")
    check(fn, "pārējais 5.8 saturs nemainīts: aiz mood — subtitle", n["content"][1]["type"] == "subtitle", [c["type"] for c in n["content"]][:3])
    others = [x["id"] for x in nodes(d) if x["id"] != "8-snana" and any(q.get("source", {}).get("nr") == "3047" for b in x["content"] if b.get("type") == "mood" for q in [b] + (b.get("more") or []))]
    check(fn, "CA 3047 citāts nav citā apakšnodaļā", not others, others)

mj = json.load(open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8"))
e = [x for x in mj if x["target"] == "8-snana"]
check("moods.json", "viens ieraksts 8-snana", len(e) == 1, len(e))
e = e[0]
check("moods.json", "quote, translations ru / ru-iast = galīgais teksts; machine tukšs", e["quote"] == EN and e["translations"] == {"ru": RU, "ru-iast": RU} and e.get("machine") == [], "")
check("moods.json", "source = DB dati; nav more", e["source"] == SRC and not e.get("more"), e["source"])
check("moods.json", "verse: Caitanya-bhāgavata 9.30 (en/ru/ru-iast), place before; bez himnas", e.get("verse") == {"sanskrit": SANSKRIT, "ref": {"en": REF_EN, "ru": REF_RU, "ru-iast": REF_RU},
      "translation": {"en": VERSE_EN, "ru": VERSE_RU, "ru-iast": VERSE_RU}, "place": "before"}, e.get("verse"))

tr = json.load(open(os.path.join(ROOT, "lib", "transcripts.json"), encoding="utf-8"))
pg = os.path.join(ROOT, "public", "transcripts", "3047-en.html")
check("transcripts", "CA 3047: kartējums uz 3047-en un lappuse ir", tr.get("1yF5GrMCPHM58hrX_IgGy2TV1NOo2GDSp") == "3047-en" and os.path.exists(pg), tr.get("1yF5GrMCPHM58hrX_IgGy2TV1NOo2GDSp"))
if os.path.exists(pg):
    check("transcripts", "lappusē ir «Bring water for … abhiṣeka»", "Bring water for" in open(pg, encoding="utf-8").read(), "")
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
