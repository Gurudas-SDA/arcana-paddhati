"""A211 — Satkirti msg 9897 (25.12.2026, balss), burtiski:
«про гаятри-мантру можно здесь не писать, это 3.4. А вот 3.1, 3.2, 3.3 — здесь чётко говорится об оскорблениях. В муде Гурудева у нас молитва о прощении…
очень скудненько. Первая хорошо, а вторую можно убирать (про Говинда-кунду). Из этого твоего доклада очень много хороших цитат, которые ты можешь добавить
в муд Гурудева. Если надо, больше чем шесть цитат — как исключение для этой главы».
Pārbaude data/book*.json, nodaļa id prayers-forgiveness, bloks type=mood:
  a) en / ru / ru-iast: 7 citāti (izņēmums šai nodaļai, S 9897), secība (24а, no vienkāršiem uz cildenajiem; CA 5911 — galvenais, nemainīts; CA 10770 (Uddhava) PĒDĒJAIS):
     5911, 7927, 8088, 734, 17, 6505, 10770; nav CA 4480, nav gājatrī (CA 503);
  b) jaunajiem 5 avoti (nosaukums, datums, №, taimkods = tuvākā atzīme pirms fragmenta, transkripta un audio saite);
  c) EN burtiski (fixture s_a211_quotes.json) un EN rindkopas atrodamas transkripta lappusē public/transcripts/<nr>-en.html; RU burtiski no CA RU расшифровки;
  d) pants (verse) tikai pie CA 734 (aparādha-sahasrāṇi, HBV 8.439) un CA 7927 (vāñchā-kalpa…, Arcana-dīpikā); pie pārējiem nav; CA 10770 pants nemainīts;
  e) transkripta lappuses un lib/transcripts.json kartējums pieciem jaunajiem;
  f) izņemtajās valodās (lv, de, …): tikai galvenais citāts, jaunie gaida tulkojumu (nav aktīvas valodas, kā A203).
usage: python s_a211_prayers_forgiveness_mood.py
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
DATA = os.path.join(ROOT, "data")
ACTIVE = ["", ".ru", ".ru-iast"]
RETIRED = [".uk", ".de", ".es", ".fr", ".hu", ".it", ".lt", ".lv", ".pt"]
FX = json.load(open(os.path.join(HERE, "s_a211_quotes.json"), encoding="utf-8"))
ORDER = FX["order"]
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


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


for suf in ACTIVE + RETIRED:
    fn = f"book{suf}.json"
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    ch = find(d, "id", "prayers-forgiveness", [])
    check(fn, "nodaļa prayers-forgiveness vienreiz", len(ch) == 1, len(ch))
    ch = ch[0]
    ms = [b for b in ch["content"] if b.get("type") == "mood"]
    check(fn, "viens mood bloks", len(ms) == 1, len(ms))
    m = ms[0]
    qs = [m] + list(m.get("more") or [])
    nrs = [q["source"]["nr"] for q in qs]
    chtxt = json.dumps(ch, ensure_ascii=False)
    check(fn, "nav CA 4480 / Govinda-kuṇḍa un nav gājatrī (CA 503)", '"4480"' not in chtxt and "Govinda-kuṇḍa" not in chtxt and '"503"' not in chtxt, "")
    if suf in ACTIVE:
        check(fn, "a 7 citāti, secība 5911, 7927, 8088, 734, 17, 6505, 10770 (24а; Uddhava pēdējais; S 9897 izņēmums > 6)", nrs == ORDER, nrs)
        if nrs != ORDER:
            continue
        for q in qs:
            nr = q["source"]["nr"]
            if nr not in FX["new"]:
                continue
            e = FX["new"][nr]
            s = q["source"]
            check(fn, f"b CA {nr}: nosaukums, datums, taimkods", (s["title"], s["date"], s["timecode"]) == (e["title"], e["date"], e["timecode"]), s)
            check(fn, f"b CA {nr}: transkripta un audio saite", s.get("transcript_url") == e["transcript_url"] and s.get("audio_url") == e["audio_url"], s)
            if suf == "":
                check(fn, f"c CA {nr}: EN citāts burtiski, grāmatā translation tukšs", q["quote"] == e["en"] and not q.get("translation"), q["quote"][:80])
            else:
                check(fn, f"c CA {nr}: EN citāts datos burtiski un RU burtiski no CA RU расшифровки", q["quote"] == e["en"] and q.get("translation") == e["ru"], (q.get("translation") or "")[:80])
            check(fn, f"c CA {nr}: nav tehnisko rindu/atzīmju", not re.search(r"\[\d\d:\d\d:\d\d\]|\(\d+\)\s*$|─|VERSE NOT FOUND|ПРОВЕРЕН", q["quote"] + (q.get("translation") or "")), "")
            v = q.get("verse")
            if "verse" in e:
                x = e["verse"]
                want = {"sanskrit": x["sanskrit"], "translation": x["translation"]["en" if suf == "" else suf.lstrip(".")],
                        "ref": x["ref"]["en" if suf == "" else suf.lstrip(".")]}
                check(fn, f"d CA {nr}: pants (IAST + tulkojums + avots), nav wbw", v == want, v)
            else:
                check(fn, f"d CA {nr}: panta nav", not v, v)
        q10770 = qs[-1]
        check(fn, "d CA 10770 pants nemainīts (SB 10.47.63)", (q10770.get("verse") or {}).get("sanskrit", "").startswith("vande nanda-vraja-strīṇāṁ"), q10770.get("verse"))
    else:
        check(fn, "f izņemta valoda: tikai galvenais citāts (jaunie gaida tulkojumu, nav aktīva)", nrs == ["5911"], nrs)

tr = json.load(open(os.path.join(ROOT, "lib", "transcripts.json"), encoding="utf-8"))
for nr, e in FX["new"].items():
    check("transcripts", f"e CA {nr}: kartējums uz {nr}-en", tr.get(e["transcript_id"]) == f"{nr}-en", tr.get(e["transcript_id"]))
    pg = os.path.join(ROOT, "public", "transcripts", f"{nr}-en.html")
    check("transcripts", f"e CA {nr}: lappuse {nr}-en.html ir", os.path.exists(pg), "")
    if os.path.exists(pg):
        t = re.sub(r"</?(?:i|b|em|strong|span|u)(?: [^>]*)?>", "", open(pg, encoding="utf-8").read())
        t = norm(html.unescape(re.sub(r"<[^>]+>", " ", t)))
        for i, p in enumerate(e["en"].split("\n\n")):
            if p == "[…]":
                continue
            check("transcripts", f"c CA {nr}: EN rindkopa {i + 1} sakrīt ar transkriptu", norm(p) in t, p[:60])
check("transcripts", "a CA 4480 lappuses nav", not os.path.exists(os.path.join(ROOT, "public", "transcripts", "4480-en.html")), "")
print(f"A211: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
