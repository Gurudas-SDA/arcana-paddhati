"""A206 — Satkirti msg 9833 «Годится» (25.12.2026), paraugs «Отчёты/2026.12.25_А206 Образец — цитата со стихом.pdf»:
sadaļā «Арчана Шри Гуру» («Настроение Гурудева», CA 6872, 00:07:43) pants, ko Gurudevs izrunā pirms šiem vārdiem, tiek rādīts PIRMS tiem
(Хари-бхакти-виласа 4.344), tāda pati verse struktūra kā CA 10770 (A203), bez pašvārdu tulkojuma. Vispārīgs risinājums: verse.place = "before".
Pārbaude data/book.json (en), book.ru-iast.json (ru-iast), kā arī komponents/formāti:
  a) 1. citāts (galvenais, bloks arcana-sri-guru) ir CA 6872, 00:07:43; tā teksts baits baitā tas pats (SHA-256 no A205 stāvokļa);
  b) tam ir verse {sanskrit, translation, ref, place="before"}: IAST 2 rindas, tulkojums (EN — Måns Broo no transkripta 6872; RU — S apstiprinātais), avots Хари-бхакти-виласа / Hari-bhakti-vilāsa 4.344;
  c) CA 10770 (prayers-forgiveness, A203) verse joprojām PĒC citāta: nav place="before";
  d) komponents MoodBlock.tsx un build_formats.py apstrādā place="before" (verse pirms Gurudeva vārdiem, arī print/EPUB), lib/book.ts tips.
usage: python s_a206_verse_before_quote.py
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "data")
SA = "prathamaṁ tu guruṁ pūjya tataś caiva mamārcanam\nkurvan siddhim avāpnoti hy anyathā niṣphalaṁ bhavet"
EN_TR = "One should first worship the preceptor and then also myself. Doing so one attains perfection; doing otherwise will be fruitless."
RU_TR = "Тот, кто поклоняется сначала духовному учителю, а затем поклоняется Мне (Бхагавану), достигает совершенства. В противном случае его поклонение бесполезно."
SHA = {"en": "ad0d8deee3be816fa7a24744d7d182f599e3749fe2d7da7e0868049b1698d351", "ru-iast": "08e9aeec7a4116e024f587b87fb20be90d8e09bccd6a188ac7f7f881df2463c0", "ru": "08e9aeec7a4116e024f587b87fb20be90d8e09bccd6a188ac7f7f881df2463c0"}
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def nodes(b):
    for s in b["sections"]:
        yield s
        for u in s.get("subsections") or []:
            yield u


for lang, fn in (("en", "book.json"), ("ru-iast", "book.ru-iast.json")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    n = [x for x in nodes(d) if x["id"] == "arcana-sri-guru"]
    check(fn, "apakšsadaļa arcana-sri-guru vienreiz", len(n) == 1, len(n))
    m = [b for b in n[0]["content"] if b.get("type") == "mood"]
    check(fn, "viens mood bloks", len(m) == 1, len(m))
    m = m[0]
    s = m["source"]
    check(fn, "a galvenais citāts = CA 6872, 00:07:43", (s["nr"], s["timecode"]) == ("6872", "00:07:43"), s)
    text = m["quote"] if lang == "en" else m["translation"]
    check(fn, "a Gurudeva teksts baits baitā nemainīts (SHA-256)", hashlib.sha256(text.encode()).hexdigest() == SHA[lang], text[:60])
    v = m.get("verse") or {}
    check(fn, "b verse laukā {sanskrit, translation, ref, place}", sorted(v) == ["place", "ref", "sanskrit", "translation"], sorted(v))
    check(fn, "b place = before", v.get("place") == "before", v.get("place"))
    check(fn, "b Sanskrits 2 rindas IAST", v.get("sanskrit") == SA, v.get("sanskrit"))
    check(fn, "b tulkojums", v.get("translation") == (EN_TR if lang == "en" else RU_TR), v.get("translation"))
    check(fn, "b avots", v.get("ref") == ("Hari-bhakti-vilāsa 4.344" if lang == "en" else "Хари-бхакти-виласа, 4.344"), v.get("ref"))
    check(fn, "b nav пословного/BBT", "wbw" not in v and not re.search(r"BBT|ББТ", json.dumps(v, ensure_ascii=False)), "")
    pf = [x for x in nodes(d) if x["id"] == "prayers-forgiveness"][0]
    pm = [b for b in pf["content"] if b.get("type") == "mood"][0]
    pv = (pm.get("more") or [{}])[-1].get("verse") or {}   # A211: CA 10770 ir pēdējais (24а)
    check(fn, "c CA 10770 verse paliek PĒC citāta (nav place)", bool(pv) and "place" not in pv and "main" not in pv, pv)
    check(fn, "c CA 10770 verse nav galvenajam citātam (A206 2. daļa: galvenajam CA 5911 ir savs pants)", pm["source"]["nr"] != "10770", pm["source"]["nr"])
mb = open(os.path.join(ROOT, "components", "MoodBlock.tsx"), encoding="utf-8").read()
check("MoodBlock.tsx", "d place === \"before\" → verse pirms Gurudeva vārdiem", 'v.place === "before" && verseBox' in mb and 'v.place !== "before" && verseBox' in mb, "")
check("MoodBlock.tsx", "d galvenais citāts saņem verse (overlay + print panelis)", mb.count("verse={verse}") >= 2, mb.count("verse={verse}"))
check("SectionContent.tsx", "d mood bloka verse nodots komponentam", "verse={item.verse}" in open(os.path.join(ROOT, "components", "SectionContent.tsx"), encoding="utf-8").read(), "")
bf = open(os.path.join(ROOT, "scripts", "formats", "build_formats.py"), encoding="utf-8").read()
check("build_formats.py", "d print/EPUB: place before → verse pirms citāta", 'vv.get("place") == "before"' in bf and "out.insert(at," in bf, "")
check("book.ts", "d tips MoodVerse ar place", "place?: \"before\"" in open(os.path.join(ROOT, "lib", "book.ts"), encoding="utf-8").read(), "")
print(f"A206: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
