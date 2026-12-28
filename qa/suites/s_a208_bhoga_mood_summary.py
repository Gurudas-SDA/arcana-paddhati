"""A208 — Satkirti msg 9857 (24.12.2026): apakšnodaļā «Порядок предложения бхоги» → «Настроение Гурудева»
daršana 2025-11-25 (Д-1) pirmā rindkopa (00:00) un sekojošais «[…]» izņemti, to vietā viens kopsavilkums bez kvadrātiekavām (S msg 9860);
otrā rindkopa (no 09:32) paliek baits baitā. Pārbaude strādā neatkarīgi no tā, vai citāts ir galvenais vai «more» sarakstā.
Pārbaude: 12 grāmatas datnēs (data/book*.json), scripts/moods/moods.json (citāts + translations), qa/snapshots/main_quotes.json:
  a) izņemtā rindkopa (atslēgvārdi zemāk) nav nekur šajos failos (publiskie transkripti public/transcripts — ārpus pārbaudes);
  b) citāts = EN kopsavilkums + «\\n\\n» + otrā rindkopa («So this is the, um, ceremony…»); nav «[…]»;
  c) tulkojums sākas ar kopsavilkumu (ru/ru-iast — krieviski; pārējās, atceltās valodas — angliski) + «\\n\\n» + otrā rindkopa;
  d) source.timecode = «09:32».
usage: python s_a208_bhoga_mood_summary.py
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "data")
LANGS = ["", ".ru", ".ru-iast", ".uk", ".de", ".es", ".fr", ".hu", ".it", ".lt", ".lv", ".pt"]
GONE = re.compile(r"Dh[yj][aā]n\w*[cč]andr|Д[гх]ьян\w*чандр|R[aā]dh[aā]k[aā]nt|Радхакант")
EN = "It is Gurudeva who offers the bhoga to the Deity, and the pūjārī only assists him — that is the mood."
RU = "Бхогу Божеству предлагает Гурудев, а пуджари только помогает ему — таково это настроение."
SECOND_ENS = ("So this is the ceremony for offering mahā-prasāda correctly", "So this is the, um, ceremony for offering mahā-prasāda correctly")  # A212: nogludināts (en/ru/ru-iast) / vecais (atceltās valodas)
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def entries(n, out):
    """dicts with a 'quote' of the daršana 2025-11-25 whose second paragraph is SECOND_EN (main quote or «more» item)."""
    if isinstance(n, dict):
        if isinstance(n.get("quote"), str) and (n.get("source") or {}).get("date") == "2025-11-25" and any(s in n["quote"] for s in SECOND_ENS):
            out.append(n)
        for v in n.values():
            entries(v, out)
    elif isinstance(n, list):
        for v in n:
            entries(v, out)
    return out


def translations(e):
    """{lang: text} from 'translation' (str — book file; dict — moods.json «more») or 'translations' (dict — moods.json main)."""
    t = e.get("translations") or e.get("translation")
    return t if isinstance(t, dict) else {}


def check_entry(where, e, lang=None):
    q = e["quote"]
    check(where, "b citāts = kopsavilkums + «\\n\\n» + otrā rindkopa", q.startswith(tuple(EN + "\n\n" + s for s in SECOND_ENS)), q[:60])
    check(where, "b nav «[…]»", "[…]" not in q, "")
    check(where, "d timecode = 09:32", e["source"].get("timecode") == "09:32", e["source"].get("timecode"))
    trs = {lang: e["translation"]} if lang and isinstance(e.get("translation"), str) else translations(e)
    for lg, tr in trs.items():
        if not tr:
            continue
        want = RU if lg in ("ru", "ru-iast") else EN
        check(where, f"c tulkojums {lg} sākas ar kopsavilkumu + «\\n\\n», nav «[…]»", tr.startswith(want + "\n\n") and "[…]" not in tr, tr[:60])


for suf in LANGS:
    fn = f"book{suf}.json"
    raw = open(os.path.join(DATA, fn), encoding="utf-8").read()
    check(fn, "a izņemtā rindkopa nav", not GONE.search(raw), "")
    found = entries(json.loads(raw), [])
    check(fn, "citāts atrasts vienreiz", len(found) == 1, len(found))
    for e in found:
        check_entry(fn, e, suf.lstrip(".") or "en")

mp = os.path.join(ROOT, "scripts", "moods", "moods.json")
raw = open(mp, encoding="utf-8").read()
check("moods.json", "a izņemtā rindkopa nav", not GONE.search(raw), "")
found = entries(json.loads(raw), [])
check("moods.json", "citāts atrasts vienreiz", len(found) == 1, len(found))
for e in found:
    check_entry("moods.json", e)

sp = os.path.join(ROOT, "qa", "snapshots", "main_quotes.json")
raw = open(sp, encoding="utf-8").read()
check("main_quotes.json", "a izņemtā rindkopa nav", not GONE.search(raw), "")
for ctx, qs in json.loads(raw).items():
    for q in qs:
        if any(s in q for s in SECOND_ENS):
            check("main_quotes.json", f"b {ctx}: kopsavilkums + otrā rindkopa", q.startswith(tuple(EN + "\n\n" + s for s in SECOND_ENS)), q[:60])
sys.exit(0 if all(res) else 1)
