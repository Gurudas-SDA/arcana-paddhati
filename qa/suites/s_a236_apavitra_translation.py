"""A236 — Satkirti msg 10866 (28.12.2026), burtiski: «у тебя только пословный, а нету перевода. Почему?»
Pants «oṁ apavitraḥ pavitro vā sarvāvasthāṁ gato 'pi vā…» apakšnodaļā preparation (nodaļa offering-bhoga) bija tikai ar wbw, bez `translation`.
Pieņemšana (aktīvās valodas en, ru, ru-iast; citās valodās šī panta bhogas nodaļā nav — netiek mainītas):
  a) VISĀS vietās, kur grāmatā ir šis pants (taking-bath, tulasi-leaves-flowers, preparation) ir netukšs `translation`;
  b) preparation tulkojums = burtiski tas pats, kas tulasi-leaves-flowers (ru: ru-iast Tulasi teksts — ru grāmatā šī panta Tulasi nodaļā nav);
  c) lauku secība kā Tulasi nodaļā: type, sanskrit, wbw, translation (A250: izkārtojuma karogs «side» netiek skaitīts — S msg 10995).
usage: python s_a236_apavitra_translation.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []
KEYS = ("apavitraḥ pavitro", "апавитрах̣ павитро")


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def verses(n, path, out):
    if isinstance(n, dict):
        if n.get("type") == "verse" and any(k in str(n.get("sanskrit", "")) for k in KEYS):
            out.append((path[-1] if path else "", n))
        for v in n.values():
            verses(v, path + [n["id"]] if isinstance(n.get("id"), str) else path, out)
    elif isinstance(n, list):
        for v in n:
            verses(v, path, out)
    return out


for fn in ("book.json", "book.ru.json", "book.ru-iast.json"):
    b = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    vs = verses(b, [], [])
    ids = [i for i, _ in vs]
    check(fn, "a pants ir nodaļā preparation", "preparation" in ids, ids)
    for i, v in vs:
        check(fn, f"a [{i}] translation neTukšs", isinstance(v.get("translation"), str) and len(v["translation"]) > 40, list(v.keys()))
    if fn != "book.ru.json":
        d = dict(vs)
        check(fn, "b preparation = tulasi-leaves-flowers burtiski", d["preparation"].get("translation") == d["tulasi-leaves-flowers"].get("translation"))
        check(fn, "c lauku secība type, sanskrit, wbw, translation", [k for k in d["preparation"].keys() if k != "side"] == ["type", "sanskrit", "wbw", "translation"], list(d["preparation"].keys()))
    else:
        ru_i = json.load(open(os.path.join(DATA, "book.ru-iast.json"), encoding="utf-8"))
        t = dict(verses(ru_i, [], []))["tulasi-leaves-flowers"]["translation"]
        check(fn, "b preparation = ru-iast Tulasi teksts burtiski", dict(vs)["preparation"].get("translation") == t)
        check(fn, "c lauku secība type, sanskrit, wbw, translation", [k for k in dict(vs)["preparation"].keys() if k != "side"] == ["type", "sanskrit", "wbw", "translation"])

# A236 papildinājums (S msg 10869): mantra «oṁ puṣpe puṣpe mahā-puṣpe…» nodaļā offering-bhoga / flowers-purification — translation burtiski no main-worship-preliminary
PK = ("oṁ puṣpe puṣpe mahā-puṣpe", "ом̇ пуш̣пе пуш̣пе маха̄-пуш̣пе")
for fn in ("book.json", "book.ru.json", "book.ru-iast.json"):
    b = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    d = {}

    def walk(n, path):
        if isinstance(n, dict):
            if n.get("type") == "verse" and any(str(n.get("sanskrit", "")).startswith(k) for k in PK):
                d[path[-1]] = n
            for v in n.values():
                walk(v, path + [n["id"]] if isinstance(n.get("id"), str) else path)
        elif isinstance(n, list):
            for v in n:
                walk(v, path)
    walk(b, [])
    f, m = d.get("flowers-purification"), d.get("main-worship-preliminary")
    check(fn, "puṣpe: flowers-purification un main-worship-preliminary atrasti", bool(f) and bool(m))
    if f and m:
        check(fn, "puṣpe: flowers-purification translation = main-worship-preliminary burtiski", bool(f.get("translation")) and f.get("translation") == m.get("translation"), f.get("translation"))
        check(fn, "puṣpe: lauku secība type, sanskrit, wbw, translation", [k for k in f.keys() if k != "side"] == ["type", "sanskrit", "wbw", "translation"], list(f.keys()))
    if fn == "book.ru-iast.json" or fn == "book.ru.json":
        check(fn, "puṣpe: «О цветы, о великие и благоприятные цветы, появившиеся из бутона лианы, очиститесь.»", bool(f) and f.get("translation") == "О цветы, о великие и благоприятные цветы, появившиеся из бутона лианы, очиститесь.", f and f.get("translation"))

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
