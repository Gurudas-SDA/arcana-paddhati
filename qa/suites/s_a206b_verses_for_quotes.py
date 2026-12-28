"""A206 2. daļa — Satkirti msg 9824, 9833 (25.12.2026): pie Gurudeva citātiem, kas balstās uz pantu, — pats pants (IAST + tulkojums + avots).
Pārbaude data/book.json (en) un data/book.ru-iast.json (ru-iast) + scripts/moods/moods.json pret fixture s_a206b_verses.json:
  a) katram sarakstā esošajam citātam (apakšnodaļa, №, taimkods) ir tieši paredzētais pants/panti: sanskrits (IAST pa padām), tulkojums (EN / RU), avots, place («before» vai pēc citāta);
  b) Gurudeva teksti baits baitā nemainīti: visu 276 mood ierakstu SHA-256 (en — quote, ru-iast — translation) = pirms izmaiņas;
  c) pantus (verse) saņem TIKAI saraksta citāti + A203 (CA 10770) un A206 1. daļa (CA 6872); #29 (tas pats pants tajā pašā logā kā #27) — bez panta;
  d) tulkojumos nav artefaktu: nesapārotas pēdiņas, zvaigznītes, paragrāfu numuri;
  e) kods: verse var būt saraksts — MoodBlock.tsx, lib/book.ts, build_formats.py, apply_moods.py, night_sync.py.
usage: python s_a206b_verses_for_quotes.py
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
DATA = os.path.join(ROOT, "data")
fx = json.load(open(os.path.join(HERE, "s_a206b_verses.json"), encoding="utf-8"))
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def nodes(b):
    for s in b["sections"]:
        yield s
        for u in s.get("subsections") or []:
            yield u


# A95, S msg 10431 (26.12.2026): «Порядок предложения бхоги» pārbūvēta (en, ru-iast) — mood citāti pārvietoti uz jaunajām apakšnodaļām.
# SHA atslēgas (apakšnodaļa|№ blokā) šajiem citātiem tiek pārrēķinātas uz vecajām pozīcijām; citāta teksts nemainās.
# A95q (S msg 10651, 27.12.2026): offering-bhoga bez CA 565 (vecā pozīcija 1) — pārējie pozīcijas 1–3 = vecās 2–4; 7.5 bhoga-procedure bez citātiem.
A95_OLD = {("guru-ceremony", 0): ("bhoga-procedure", 0), ("offering-bhoga", 1): ("offering-bhoga", 2), ("offering-bhoga", 2): ("offering-bhoga", 3),
           ("offering-bhoga", 3): ("offering-bhoga", 4),
           ("maha-prasad-distribution", 0): ("bhoga-procedure", 4), ("maha-prasad-distribution", 1): ("maha-prasad-distribution", 0),
           ("maha-prasad-distribution", 2): ("maha-prasad-distribution", 1)}


def vlist(v):
    return [] if not v else v if isinstance(v, list) else [v]


def balanced(s, lang):
    """Quote marks in pairs: ru-iast «» and „“; en “” (a single ‘ ’ is also an apostrophe — not counted)."""
    if lang == "en":
        return s.count("“") == s.count("”")
    return s.count("«") == s.count("»") and s.count("„") == s.count("“")


with_verse = {}
for lang, fn in (("en", "book.json"), ("ru-iast", "book.ru-iast.json")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    by = {n["id"]: n for n in nodes(d)}
    sha = {}
    for n in nodes(d):
        for m in n["content"]:
            if m.get("type") != "mood":
                continue
            for i, q in enumerate([m] + (m.get("more") or [])):
                t = q["quote"] if lang == "en" else q["translation"]
                oid, oi = A95_OLD.get((n["id"], i), (n["id"], i))
                k = f"{lang}|{oid}|{oi}|{q['source']['nr']}|{q['source'].get('timecode')}"
                sha[k] = hashlib.sha256(t.encode()).hexdigest()[:16]
                if q.get("verse"):
                    with_verse[(lang, n["id"], str(q["source"]["nr"]), q["source"].get("timecode"), q["quote"][:20])] = vlist(q["verse"])
    exp = {k: v for k, v in fx["sha"].items() if k.startswith(lang + "|")}
    check(fn, "b Gurudeva teksti baits baitā nemainīti (SHA-256, %d ieraksti)" % len(exp), sha == exp, [k for k in exp if sha.get(k) != exp[k]][:3])
    for r in fx["records"]:
        n = by[r["target"]]
        m = [c for c in n["content"] if c.get("type") == "mood"][0]
        qs = [q for q in [m] + (m.get("more") or []) if str(q["source"]["nr"]) == r["nr"] and q["source"].get("timecode") == r["timecode"]
              and q["quote"].startswith(r.get("qstart") or "")]
        where = f"{fn} #{r['idx']} {r['target']} CA {r['nr']} {r['timecode']}"
        check(where, "a citāts atrasts vienreiz", len(qs) == 1, len(qs))
        if len(qs) != 1:
            continue
        got = vlist(qs[0].get("verse"))
        want = []
        for v in r["verses"]:
            o = {"sanskrit": v["sanskrit"], "translation": v["translation"][lang], "ref": v["ref"][lang]}
            if v.get("place"):
                o["place"] = v["place"]
            want.append(o)
        check(where, "a pants/panti (IAST, tulkojums, avots, place)", got == want, f"{len(got)} no {len(want)}")
        check(where, "a verse formāts: viens = objekts, vairāki = saraksts", isinstance(qs[0].get("verse"), list) == (len(want) > 1), type(qs[0].get("verse")))
        for v in got:
            tr = v["translation"]
            check(where, "d nav artefaktu (*, ¶, nesapārotas pēdiņas)", "*" not in tr and "¶" not in tr and "\n" not in tr and balanced(tr, lang) and "  " not in tr, tr[:60])
            check(where, "a IAST bez kirilicas, pa padām (rindas)", not re.search(r"[А-Яа-я]", v["sanskrit"]) and len(v["sanskrit"].split("\n")) >= 2, v["sanskrit"][:40])
    allowed = {(r["target"], r["nr"], r["timecode"]) for r in fx["records"]} | {("arcana-sri-guru", "6872", "00:07:43"), ("prayers-forgiveness", "10770", None)}
    extra = [k for k in with_verse if k[0] == lang and (k[1], k[2], k[3]) not in allowed and not (k[1] == "prayers-forgiveness")]
    check(fn, "c panti tikai saraksta citātiem (+ CA 6872, CA 10770)", not extra, extra[:3])
    n29 = [k for k in with_verse if k[0] == lang and k[1] == "waking-the-lord" and k[2] == "896"]
    check(fn, "c #29 (CA 896) bez panta — tas pats pants tajā logā jau pie #27", not n29, n29)
    # one window: the same verse is not repeated for two quotes of one block
    for tid in {r["target"] for r in fx["records"]}:
        sa = [v["sanskrit"] for k, vs in with_verse.items() if k[0] == lang and k[1] == tid for v in vs]
        check(fn, f"c {tid}: viens pants vienā logā tikai vienreiz", len(sa) == len(set(sa)), "")

moods = json.load(open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8"))
mv = 0
for r in fx["records"]:
    # A95: moods.json var saturēt vairākus ierakstus vienam mērķim (viens bloks); meklējam visos
    cand = [y for x in moods if x["target"] == r["target"] for y in [x] + x.get("more", [])]
    q = [x for x in cand if str(x["source"]["nr"]) == r["nr"] and x["source"].get("timecode") == r["timecode"] and x["quote"].startswith(r.get("qstart") or "")]
    ok = len(q) == 1 and [(v["sanskrit"], v["translation"]["en"], v["translation"]["ru-iast"], v["ref"]["en"], v.get("place")) for v in vlist(q[0].get("verse"))] == \
        [(v["sanskrit"], v["translation"]["en"], v["translation"]["ru-iast"], v["ref"]["en"], v.get("place")) for v in r["verses"]]
    mv += ok
check("moods.json", "a visi %d citāti ar pantiem (ģeneratora avots)" % len(fx["records"]), mv == len(fx["records"]), f"{mv}")

src = {f: open(os.path.join(ROOT, f), encoding="utf-8").read() for f in ("components/MoodBlock.tsx", "lib/book.ts", "scripts/formats/build_formats.py", "scripts/moods/apply_moods.py", "scripts/translate/night_sync.py")}
check("MoodBlock.tsx", "e verse saraksts: moodVerses + place before/pēc", "moodVerses(verse)" in src["components/MoodBlock.tsx"] and 'v.place === "before" && verseBox' in src["components/MoodBlock.tsx"] and 'v.place !== "before" && verseBox' in src["components/MoodBlock.tsx"], "")
check("book.ts", "e MoodVerse | MoodVerse[] + moodVerses()", "verse?: MoodVerse | MoodVerse[]" in src["lib/book.ts"] and "export function moodVerses" in src["lib/book.ts"], "")
check("build_formats.py", "e print/EPUB: verse saraksts, before pirms citāta", "isinstance(v, list)" in src["scripts/formats/build_formats.py"] and 'vv.get("place") == "before"' in src["scripts/formats/build_formats.py"], "")
check("apply_moods.py", "e ģenerators: verse saraksts (has_verse, verse_for)", "def has_verse" in src["scripts/moods/apply_moods.py"] and "isinstance(v, list)" in src["scripts/moods/apply_moods.py"], "")
check("night_sync.py", "e tulkošana: verse saraksts (vlist)", "def vlist" in src["scripts/translate/night_sync.py"], "")
print(f"A206b: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
