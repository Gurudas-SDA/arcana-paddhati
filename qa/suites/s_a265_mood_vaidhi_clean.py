"""A265 (KSV) — Satkirti msg 11467 (balss, 29.12.2026), burtiski:
«Контроль случайного выбора. Пятый раздел, „Настроение Гурудева“ в начале, цитата первая. Всё убирай, оставь только: „Поэтому все такие выражения,
как упачара и пуджа, указывают на вайдхи-бхакти. В рагануга-бхакти нет пуджи. Если кто-либо служит Божеству в рагануга-бхакти, это называется не пуджей, а севой.
Это нечто иное“. Зачем ты оставил „Вайдхи-бхакти.“? Когда редактировал, надо было это убрать, оно лишнее. А стих „нанопачара-крита…“, Рамананда Рай — всё это убирай, не нужно там».
Pieņemšana: sadaļā «arcana-procedure» («Порядок арчаны») pirmajā «mood» blokā (CA 1940, 00:59:15) — (1) nav lauka «verse» (CC Madhya 8.69, «nānopacāra-kṛta…», Rāmānanda Rāya);
(2) «quote» bez otrā teikuma «Vaidhi-bhakti.»; (3) «translation» bez «Вайдхи-бхакти.»; pārējais teksts burtiski nemainīts; otrais citāts (more, CA 7972) un avoti paliek.
Faili: data/book.json, data/book.ru.json, data/book.ru-iast.json un scripts/moods/moods.json (ģenerators).
# tehniskais slieksnis Lipikāra, nav S noteikums: nav — visas pārbaudes ir S vārdi.
usage: python s_a265_mood_vaidhi_clean.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

EN = ("So, all these phrases like upacāra and pūjā indicate vaidhi-bhakti. There's no pūjā in rāgānuga-bhakti. "
      "If someone serves the Deity in rāgānuga-bhakti, it's not called pūjā; it's called sevā. It's different.")
RU = ("Поэтому все такие выражения, как упачара и пуджа, указывают на вайдхи-бхакти. В рагануга-бхакти нет пуджи. "
      "Если кто-либо служит Божеству в рагануга-бхакти, это называется не пуджей, а севой. Это нечто иное.")


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def nodes(b):
    for s in b["sections"]:
        yield s
        for u in s.get("subsections") or []:
            yield u


def check_block(where, m, lang):
    check(where, "quote = S galīgais teksts (bez «Vaidhi-bhakti.»)", m["quote"] == EN, m["quote"])
    check(where, "quote nesatur atkārtoto «Vaidhi-bhakti.»", "Vaidhi-bhakti." not in m["quote"], m["quote"])
    if lang is not None:
        check(where, "translation = S galīgais teksts (bez «Вайдхи-бхакти.»)", m["translation"] == RU, m["translation"])
        check(where, "translation nesatur «Вайдхи-бхакти.»", "Вайдхи-бхакти." not in m["translation"], m["translation"])
    check(where, "nav lauka verse (CC Madhya 8.69, Rāmānanda Rāya)", "verse" not in m, m.get("verse"))
    s = json.dumps(m, ensure_ascii=False)
    check(where, "nav «nānopacāra» / «Madhya-līlā 8.69» / «Рамананда Рай продолжал»", not any(x in s for x in ("nānopacāra", "8.69", "Рамананда Рай продолжал", "Rāmānanda Rāya continued")), "")
    check(where, "avots CA 1940 00:59:15 paliek", str(m["source"]["nr"]) == "1940" and m["source"]["timecode"] == "00:59:15", m["source"])
    more = m.get("more") or []
    check(where, "otrais citāts (more, CA 7972) paliek", len(more) >= 1 and str(more[0]["source"]["nr"]) == "7972" and more[0]["quote"].startswith("Actually, when a pūjārī"), [x["source"]["nr"] for x in more])


for fn, lang in (("book.json", None), ("book.ru.json", "ru"), ("book.ru-iast.json", "ru-iast")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    n = [x for x in nodes(d) if x["id"] == "arcana-procedure"][0]
    moods = [b for b in n["content"] if b.get("type") == "mood"]
    check(fn, "arcana-procedure: viens pirmais mood bloks", len(moods) == 1 and n["content"][0] is moods[0], len(moods))
    check_block(fn, moods[0], lang)

mj = json.load(open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8"))
e = [x for x in mj if x["target"] == "arcana-procedure"]
check("moods.json", "viens ieraksts arcana-procedure", len(e) == 1, len(e))
e = e[0]
check("moods.json", "quote = S galīgais teksts", e["quote"] == EN, e["quote"])
check("moods.json", "translations ru un ru-iast = S galīgais teksts", e["translations"]["ru"] == RU and e["translations"]["ru-iast"] == RU, "")
check("moods.json", "nevienā valodā nav atkārtotā atsevišķā teikuma «Vaidhi-bhakti.» (tulkojumi atbilst EN quote)",
      not any(x in t for t in e["translations"].values() for x in ("Vaidhi-bhakti. ", "Вайдхи-бхакти. ", "Вайдгі-бгакті. ")), "")
check("moods.json", "nav lauka verse (pārbūve neatgriež veco)", "verse" not in e, "")
check("moods.json", "more[0] = CA 7972", str(e["more"][0]["source"]["nr"]) == "7972", "")
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
