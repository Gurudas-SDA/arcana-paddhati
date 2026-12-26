"""A211 — Satkirti msg 9897, 9927, 9931 (25.12.2026, balss), burtiski:
9897: «…В муде Гурудева у нас молитва о прощении… очень скудненько. Первая хорошо, а вторую можно убирать (про Говинда-кунду). Из этого твоего доклада очень много хороших цитат,
      которые ты можешь добавить в муд Гурудева. Если надо, больше чем шесть цитат — как исключение для этой главы».
9927: «…осознанная сева-апарадха, она переходит в нама-апарадху. Там очень классные вещи были насчёт сева-апарадхи и нама-апарадхи… ты по максимуму их запиши в муд Гурудева…»
9931: «как освободиться от нама-апарадхи не пиши, не в тему… Все цитаты касательно сева-апарадхи, служения Божествам… святое имя освобождает — это другие темы… джива-апарадха — не пиши это всё.
      Только что касается сева-апарадхи».
10169 (A221, 26.12.2026): «Пятая цитата: „скаредным“… нехорошо звучит, замени его на… скупым».
«Стандарты» 16 (S 9916/9920/9923): в «Настроении Гурудева» устную речь сглаживаем — нет «(..)», «[…]», многоточий на месте пауз, оговорок, повторов, обрывков; смысл и порядок не меняем, ничего не добавляем.
Pārbaude data/book*.json, nodaļa id prayers-forgiveness, bloks type=mood (fixture s_a211_quotes.json: katram citātam «orig» = oriģināls no CA docx un «en»/«ru» = nogludināts):
  a) en / ru / ru-iast: 11 citāti (izņēmums šai nodaļai, S 9897/9927), secība 5911 (galvenais), 578, 387, 567, 587, 3864, 7392, 8088, 734, 6505, 10770 (24а; Uddhava pēdējais);
     nav CA 4480, gājatrī (503), CA 17, 7927, 5421, 10212 (nav sevā-aparādha / nāma-aparādha, S 9931);
  b) avoti (nosaukums, datums, №, taimkods, transkripta un audio saite); c) EN un RU = nogludinātais teksts; nav «(..)», «[…]», «...», «…», «(^)» nevienā citātā;
  d) nogludinātais nepievieno domu: ≥ 85 % EN vārdu veidu ir oriģinālā; oriģināla EN rindkopas atrodamas transkripta lappusē public/transcripts/<nr>-en.html;
  e) pants (verse) tikai pie CA 734 (aparādha-sahasrāṇi, HBV 8.439), CA 5911 un CA 10770 pants nemainīts; pārējiem nav;
  f) izņemtajās valodās: tikai galvenais citāts (jaunie gaida tulkojumu, nav aktīva valoda, kā A203);
  g) transkripta lappuses un lib/transcripts.json kartējums.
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
Q = FX["q"]
MARKS = re.compile(r"\(\.\.\)|\(\.\?\.\)|\(\^\)|\[…\]|\[\.\.\.\]|\.\.\.|…|\[\d\d:\d\d:\d\d\]|─|VERSE NOT FOUND|ПРОВЕРЕН")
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


def toks(s):
    return set(re.findall(r"[^\W\d_]+", s.lower()))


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
    if suf in (".ru", ".ru-iast"):
        check(fn, "h nekur grāmatā nav «скаредн…», 5. citāts «Быть скупым» (S 10169)", "скаредн" not in json.dumps(d, ensure_ascii=False).lower() and len(qs) > 4 and (qs[4].get("translation") or "").startswith("Быть скупым"), "")
    check(fn, "nav CA 4480 / Govinda-kuṇḍa, gājatrī (503), 17, 7927, 5421, 10212", not re.search(r'"nr": "(4480|503|17|7927|5421|10212)"', chtxt) and "Govinda-kuṇḍa" not in chtxt, "")
    if suf in ACTIVE:
        check(fn, "a 11 citāti, secība " + ", ".join(ORDER) + " (24а; Uddhava pēdējais; S 9897/9927 izņēmums > 6)", nrs == ORDER, nrs)
        if nrs != ORDER:
            continue
        for q in qs:
            nr = q["source"]["nr"]
            e = Q[nr]
            s = q["source"]
            check(fn, f"b CA {nr}: nosaukums, datums, taimkods", (s["title"], s["date"], s["timecode"]) == (e["title"], e["date"], e["timecode"]), s)
            check(fn, f"b CA {nr}: transkripta un audio saite", s.get("transcript_url") == e["transcript_url"] and s.get("audio_url") == e["audio_url"], s)
            if suf == "":
                check(fn, f"c CA {nr}: EN nogludināts teksts, grāmatā translation tukšs", q["quote"] == e["en"] and not q.get("translation"), q["quote"][:80])
            else:
                check(fn, f"c CA {nr}: EN dati un RU = nogludinātais teksts", q["quote"] == e["en"] and q.get("translation") == e["ru"], (q.get("translation") or "")[:80])
            txt = q["quote"] + "\n" + (q.get("translation") or "")
            check(fn, f"c CA {nr}: nav «(..)», «[…]», daudzpunkšu, tehnisko rindu", not MARKS.search(txt), MARKS.search(txt) and MARKS.search(txt).group(0))
            v = q.get("verse")
            if nr == "734":
                x = e["verse"]
                k = "en" if suf == "" else suf.lstrip(".")
                check(fn, "e CA 734: pants (IAST + tulkojums + avots), nav wbw", v == {"sanskrit": x["sanskrit"], "translation": x["translation"][k], "ref": x["ref"][k]}, v)
            elif nr == "5911" and suf == ".ru":
                pass   # retired «ru» (kirilica) — A206: bez panta, kā līdz šim
            elif nr == "5911":
                check(fn, "e CA 5911: pants nemainīts (Stotra-ratna, place before)", bool(v) and v.get("place") == "before" and v["sanskrit"].startswith("aparādha-sahasra-bhājanaṁ"), v)
            elif nr == "10770":
                check(fn, "e CA 10770: pants nemainīts (SB 10.47.63)", bool(v) and v["sanskrit"].startswith("vande nanda-vraja-strīṇāṁ"), v)
            else:
                check(fn, f"e CA {nr}: panta nav", not v, v)
        if suf == "":
            for nr in ORDER:
                e = Q[nr]
                oe, ne = toks(e["orig_en"]), toks(e["en"])
                extra = sorted(ne - oe)
                check(fn, f"d CA {nr}: nogludinātais EN nepievieno vārdus (≥ 85 % veidu ir oriģinālā)", len(extra) <= 0.15 * len(ne), extra)
    else:
        check(fn, "f izņemta valoda: tikai galvenais citāts (jaunie gaida tulkojumu, nav aktīva)", nrs == ["5911"], nrs)

tr = json.load(open(os.path.join(ROOT, "lib", "transcripts.json"), encoding="utf-8"))
for nr in ORDER:
    e = Q[nr]
    pg = os.path.join(ROOT, "public", "transcripts", f"{nr}-en.html")
    tid = e["transcript_url"].split("/d/")[1].split("/")[0]
    if nr == "5911":
        continue
    check("transcripts", f"g CA {nr}: kartējums uz {nr}-en un lappuse ir", tr.get(tid) == f"{nr}-en" and os.path.exists(pg), tr.get(tid))
    if os.path.exists(pg):
        t = re.sub(r"</?(?:i|b|em|strong|span|u)(?: [^>]*)?>", "", open(pg, encoding="utf-8").read())
        t = norm(html.unescape(re.sub(r"<[^>]+>", " ", t)))
        for i, p in enumerate(e["orig_en"].split("\n\n")):
            if p == "[…]":
                continue
            check("transcripts", f"d CA {nr}: oriģināla EN rindkopa {i + 1} sakrīt ar transkriptu", norm(p) in t, p[:60])
for nr in ("4480", "17", "7927"):
    check("transcripts", f"a CA {nr}: lappuses nav", not os.path.exists(os.path.join(ROOT, "public", "transcripts", f"{nr}-en.html")), "")
print(f"A211: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
