"""A204 — Satkirti msg 9801, 9805 (25.12.2026); «Стандарты» noteikums 24а burtiski:
«24а. Цитаты в «Настроении Гурудева» идут от простых к возвышенным: сначала те, что настраивают читателя на настроение Гурудева, последней — самая возвышенная, если такая есть. Возвышенную цитату (например, молитву Уддхавы гопи) никогда не ставим первой. Так — во всех разделах «Настроение Гурудева». (25.12.2026, Саткирти msg 9801/9805)»
Pārbaude: katram «Настроение Гурудева» blokam (type=mood: galvenais + more[]) visās grāmatas valodās citātu secība = plāns (new_order),
un citātu multikopa (katra ieraksta SHA1: quote, translation, source, verse… visi lauki) pirms = pēc.
Fixture s_a204_citation_order.json: SHA1 ierakstiem VECAJĀ secībā (pirms A204) + new_order no plāna `Отчёты/_исходники/2026.12.25_А204 Порядок цитат — план.json`.
Tehniski: plāns izlemts S 9801/9805 uzdevumam; bloks prayers-forgiveness plānā nav un netiek pārbaudīts.
usage: python s_a204_citation_order.py
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
fx = json.load(open(os.path.join(HERE, "s_a204_citation_order.json"), encoding="utf-8"))
res = []

# A95, S msg 10431 (26.12.2026): nodaļa «Порядок предложения бхоги» pārbūvēta (en, ru, ru-iast) — «Настроение Гурудева» bloki pārvietoti uz
# jaunajām apakšnodaļām (citāti nemainīti; pārējās valodās — vecā struktūra). Gaidāmie bloki šīm trim valodām:
#   guru-ceremony = vecā bhoga-procedure[0]; bhoga-procedure = vecā [1, 2, 3, 5]; maha-prasad-distribution = vecā bhoga-procedure[4] + vecā maha-prasad
#   (secība tāda, kā to dod 24а: no vienkāršiem uz cildenajiem — vecā maha-prasad secība pēc plāna [1, 0]).
A95_LANGS = ("en", "ru", "ru-iast")
# A322 (S msg 12872, 01.01.2027 «Цитата хорошая, ставь в 7.7»): maha-prasad-distribution en/ru/ru-iast — ceturtais citāts CA 452 (01:20:29) beigās
# (pēdējais = cildenākais, 24а); esošie trīs — tā pati secība. Hash = jaunā citāta ieraksta SHA1 (tas pats h()).
A322_NEW_QUOTE = {"en": "722a3e1a639d", "ru": "e40687a00a93", "ru-iast": "a94dd945169b"}
_bp = next(x for x in fx["blocks"] if x["target"] == "bhoga-procedure")
_mp = next(x for x in fx["blocks"] if x["target"] == "maha-prasad-distribution")
_a95 = []
for _l in A95_LANGS:
    _o, _m = _bp["old"][_l], _mp["old"][_l]
    _mp_new = [_m[i] for i in _mp["new_order"]]
    _a95 += [
        {"target": "guru-ceremony", "old": {_l: [_o[0]]}, "new_order": [0], "changed": False},
        {"target": "maha-prasad-distribution", "old": {_l: [_o[4]] + _mp_new + [A322_NEW_QUOTE[_l]]}, "new_order": [0, 1, 2, 3], "changed": False},
    ]
    del _bp["old"][_l], _mp["old"][_l]
fx["blocks"] += _a95
# A95q (S msg 10651, 27.12.2026): «7.5 „Подношение Божествам“, „Настроение Гурудева“, 4 цитаты: все убираем.» — en/ru/ru-iast bhoga-procedure bez mood bloka.


def check(where, name, ok, info=""):
    res.append(bool(ok))
    if not ok:
        print(f"  [FAIL] {where} {name} {info}".rstrip(), flush=True)


def h(e):
    return hashlib.sha1(json.dumps(e, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def nodes(b):
    for s in b["sections"]:
        yield s
        for u in s.get("subsections") or []:
            yield u


books = {}
for lang in fx["blocks"][0]["old"]:
    pass
n_changed = 0
for b in fx["blocks"]:
    for lang, old in b["old"].items():
        if lang not in books:
            books[lang] = {n["id"]: n for n in nodes(json.load(open(os.path.join(ROOT, "data", "book.json" if lang == "en" else f"book.{lang}.json"), encoding="utf-8")))}
        n = books[lang].get(b["target"])
        where = f"{lang}/{b['target']}"
        mm = [c for c in n["content"] if c.get("type") == "mood"] if n else []
        check(where, "viens mood bloks", len(mm) == 1, len(mm))
        if len(mm) != 1:
            continue
        m = mm[0]
        cur = [h({k: v for k, v in m.items() if k not in ("more", "type")})] + [h(e) for e in (m.get("more") or [])]
        check(where, "multikopa pirms = pēc", sorted(cur) == sorted(old), "citāti mainīti/pazuduši")
        # A268 (S msg 11485, 29.12.2026): maha-abhiseka en/ru/ru-iast — ceturtais citāts CA 10200 beigās (new_order_by_lang); pārējās valodās 3 citāti
        no = (b.get("new_order_by_lang") or {}).get(lang, b["new_order"])
        exp = [old[i] for i in no]
        check(where, "secība pēc plāna (24а: no vienkāršiem uz cildenajiem)", cur == exp, f"plāns {no}")
    n_changed += bool(b["changed"])
for _l in A95_LANGS:
    _n = {n["id"]: n for n in nodes(json.load(open(os.path.join(ROOT, "data", "book.json" if _l == "en" else f"book.{_l}.json"), encoding="utf-8")))}["bhoga-procedure"]
    check(f"{_l}/bhoga-procedure", "A95q: «Подношение Божествам» bez «Настроение Гурудева» (S 10651)", not [c for c in _n["content"] if c.get("type") == "mood"], "")
check("fixture", "26 bloki mainās", n_changed == 26, n_changed)
print(f"A204 secība: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
