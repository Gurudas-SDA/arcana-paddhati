"""A203 — Satkirti msg 9789, 9792, 9795 (25.12.2026), burtiski:
9789: nodaļā «Молитвы о прощении оскорблений» pievienot citātu no lekcijas CA № 10770 (2026-11-03, «Uddhava kunda katha», 00:27:01).
9792: «в конце ты приведи эту молитву на санскрите и перевод, без пословного перевода, просто её перевод. И там „перевод BBT“ — такое не пиши»
9795: «вторая цитата есть о Говинда-кунде, что я прошу прощения у Говинды. Она не в кассу, она не в тему. Убери эту цитату»
Pārbaude data/book*.json, nodaļa id prayers-forgiveness, bloks type=mood:
  a) CA 4480 («So with a great honor… Govinda-kuṇḍa») nav nevienā valodā, nedz transkripta lappuses, nedz saites;
  b) 1. citāts (CA 5911) paliek; 2. citāts = CA 10770 — EN/RU/RU-IAST (aktīvās valodas, lib/languages.json bez replacedBy): burtiski S norādītais
     (vairākas «(..)» pēc kārtas = viena), source nr/datums/taimkods/transkripta un audio saite;
  c) pēc Gurudeva vārdiem lūgšana: 4 rindas IAST + tulkojums + «Шримад-Бхагаватам, 10.47.63» (RU) / EN burtiski no vedabase.io;
     bez пословного (wbw) un bez «BBT»/«ББТ» nekur nodaļā; lūgšana ir atsevišķs lauks `verse` (nav Gurudeva citāta daļa);
  d) transkripta lappuse 10770-en.html ir un lib/transcripts.json uz to norāda; 4480-en.html nav.
usage: python s_a203_prayers_forgiveness_quotes.py
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "data")
LANGS = ["", ".ru", ".ru-iast", ".uk", ".de", ".es", ".fr", ".hu", ".it", ".lt", ".lv", ".pt"]
ACTIVE = ["", ".ru", ".ru-iast"]  # en, ru, ru-iast (the rest are retired — lib/languages.json «replacedBy»; no translation of the new quote)
EN_Q = ("So, those who want to enter into the nitya-sevā of Rādhā-Kṛṣṇa, if you think, \"Oh, I'm a gopī, I'm a gopī, I'm already there,\" then it will be "
        "aparādha, because we are (..) very far away from that level. (..) It is disrespectful, actually. There (..) the mahābhāva of Vraja-gopīs is so high, "
        "it is inconceivable, even for a great eternal associate like Uddhava. So, what to speak of the very sinful and fallen persons of Kali-yuga? "
        "So, from the prayers of Uddhava, then we develop some perspective, put some perspective on this subject.")
RU_Q = ("Итак, если те, кто хочет войти в нитья-севу Радхи и Кришны, думают: «О, я гопи, я гопи, я уже там», — это будет апарадхой, потому что мы (..) очень далеки от "
        "этого уровня. (..) На самом деле это проявление неуважения. Там (..) махабхава враджа-гопи настолько возвышенна, что непостижима даже для великого вечного "
        "спутника, такого как Уддхава. Что же тогда говорить о крайне греховных и падших людях Кали-юги? Итак, благодаря молитвам Уддхавы мы начинаем лучше понимать "
        "этот вопрос и видеть его в правильной перспективе.")
SA = "vande nanda-vraja-strīṇāṁ\npāda-reṇum abhīkṣṇaśaḥ\nyāsāṁ hari-kathodgītaṁ\npunāti bhuvana-trayam"
V_EN = ("I repeatedly offer my respects to the dust from the feet of the women of Nanda Mahārāja’s cowherd village. "
        "When these gopīs loudly chant the glories of Śrī Kṛṣṇa, the vibration purifies the three worlds.")  # vedabase.io/en/library/sb/10/47/63/
V_RU = ("Я вновь и вновь в почтении склоняюсь перед пылью со стоп женщин из пастушеской деревни Махараджи Нанды. Когда эти женщины, гопи, громко поют славу "
        "Шри Кришне, звуки их песен очищают все три мира.")
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def find(n, key, val, out):
    if isinstance(n, dict):
        if n.get(key) == val:
            out.append(n)
        for v in n.values():
            find(v, key, val, out)
    elif isinstance(n, list):
        for v in n:
            find(v, key, val, out)
    return out


for suf in LANGS:
    fn = f"book{suf}.json"
    raw = open(os.path.join(DATA, fn), encoding="utf-8").read()
    d = json.loads(raw)
    ch = find(d, "id", "prayers-forgiveness", [])
    check(fn, "nodaļa prayers-forgiveness vienreiz", len(ch) == 1, len(ch))
    ch = ch[0]
    moods = [b for b in ch["content"] if b.get("type") == "mood"]
    check(fn, "viens mood bloks", len(moods) == 1, len(moods))
    mood = moods[0]
    chtxt = json.dumps(ch, ensure_ascii=False)
    check(fn, "a CA 4480 / Govinda-kuṇḍa citāta nav", '"4480"' not in chtxt and "Govinda-kuṇḍa" not in chtxt and "Говинда-кунд" not in chtxt
          and "1o-6-BnNr2og3qpbKCdDMNj3I68pC9EAn" not in chtxt, "")
    check(fn, "b 1. citāts = CA 5911", mood["source"]["nr"] == "5911", mood["source"].get("nr"))
    check(fn, "c nodaļā nav BBT/ББТ un nav пословного (wbw) pie lūgšanas", not re.search(r"BBT|ББТ", chtxt), "")
    more = mood.get("more") or []
    if suf in ACTIVE:
        # A211 (S msg 9897): pēc CA 10770 pievienoti 5 citāti PIRMS tā — CA 10770 (Uddhava) ir pēdējais (24а); pārējo pārbauda s_a211
        check(fn, "b CA 10770 = pēdējais citāts (more[-1]); A211: kopā 6 more", len(more) == 6 and more[-1]["source"]["nr"] == "10770", len(more))
        a = more[-1]
        s = a["source"]
        check(fn, "b avots CA 10770, 2026-11-03, 00:27:01", (s["nr"], s["date"], s["timecode"]) == ("10770", "2026-11-03", "00:27:01"), s)
        check(fn, "b transkripta un audio saite", s["transcript_url"].endswith("1twH9oDRCmA20vl9qDjshkfbht1cAgcqm/view")
              and s["audio_url"].endswith("11I7Q0nIIfQktOWpu0dcf7tuyBE8tq13M/view"), s)
        check(fn, "b EN citāts burtiski (viena «(..)» pēc kārtas)", a["quote"] == EN_Q, a["quote"][:80])
        if suf == "":
            check(fn, "b EN grāmatā translation tukšs", not a.get("translation"), a.get("translation"))
        else:
            check(fn, "b RU tulkojums burtiski no RU расшифровки", a["translation"] == RU_Q, a["translation"][:80])
        v = a.get("verse") or {}
        check(fn, "c lūgšana: verse {sanskrit, translation, ref} un nekas cits (nav wbw)", sorted(v) == ["ref", "sanskrit", "translation"], sorted(v))
        check(fn, "c Sanskrits 4 rindas IAST", v.get("sanskrit") == SA, v.get("sanskrit"))
        check(fn, "c tulkojums", v.get("translation") == (V_EN if suf == "" else V_RU), v.get("translation"))
        check(fn, "c avots", v.get("ref") == ("Śrīmad-Bhāgavatam 10.47.63" if suf == "" else "Шримад-Бхагаватам, 10.47.63"), v.get("ref"))
        check(fn, "c lūgšana nav Gurudeva citātā (quote nesatur pantu)", "vande nanda" not in a["quote"] and "10.47.63" not in a["quote"], "")
    else:
        check(fn, "retired valoda: 2. citāta (4480) nav, jaunais gaida tulkojumu (nav aktīva)", len(more) == 0, len(more))
tr = json.load(open(os.path.join(ROOT, "lib", "transcripts.json"), encoding="utf-8"))
check("transcripts", "d 10770 lappuse + kartējums", tr.get("1twH9oDRCmA20vl9qDjshkfbht1cAgcqm") == "10770-en"
      and os.path.exists(os.path.join(ROOT, "public", "transcripts", "10770-en.html")), "")
check("transcripts", "d 4480 lappuses nav", "1o-6-BnNr2og3qpbKCdDMNj3I68pC9EAn" not in tr
      and not os.path.exists(os.path.join(ROOT, "public", "transcripts", "4480-en.html")), "")
sys.exit(0 if all(res) else 1)
