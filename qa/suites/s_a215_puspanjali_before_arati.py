"""A215 — Satkirti msg 10005/10008 (25.12.2026), burtiski: «Окей, там нужно ещё написать, что предлагается с мантрой… эша пушпанджали плюс мула-мантра»;
msg 10011: «Там, если цветов нет, можно мысленно, а также через ачаман. Мы, в принципе, всё делаем через ачаман»; 10012: «Это как еще одна опция».
Pārbaude data/book.json (en), book.ru-iast.json, book.ru.json (daily-deity-schedule):
  a) morning-bhoga-arati, raja-bhoga-offering, sandhya-arati: tieši pirms instrukcijas «4:30 …» / «12:30 …» / «7:00 …» (arati) — instrukcija ar puṣpāñjali + eṣa puṣpāñjaliḥ + mūla-mantra
     (+ ūdens no pañca-pātra, meditējot uz ziediem, vai garīgi; bez «ложечку»/«ачаман»/ācamana), burtiski; nodaļā tieši 3 reizes;
  b) srngara-arati, ratri-kalina-arati, dhupa/afternoon — bez šīs rindas.
usage: python s_a215_puspanjali_before_arati.py
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.path.join(ROOT, "data")
RU_I = "Звоня в колокольчик, предложите ⟦пушпанджали⟧ (несколько лепестков цветов) лотосным стопам Гурудева, затем Гауранги и Шри Шри Радха-Кришны, каждый раз произнося eṣa puṣpāñjaliḥ и соответствующую ⟦мула-мантру⟧, и попросите Их принять арати. Если свежих цветов нет, предложите вместо них воду из ⟦панча-патры⟧, медитируя на цветы, или предложите пушпанджали мысленно."
TXT = {
    "book.json": "While ringing the bell, offer ⟦puṣpāñjali⟧ (a few flower petals) at the lotus feet of Gurudeva, then Gaurāṅga and Śrī Śrī Rādhā-Kṛṣṇa, each time reciting eṣa puṣpāñjaliḥ and the respective ⟦mūla-mantra⟧, and request Them to accept the ārati. If there are no fresh flowers, offer instead water from the ⟦pañca-pātra⟧, meditating on the flowers, or offer the puṣpāñjali mentally.",
    "book.ru-iast.json": RU_I,
    "book.ru.json": RU_I.replace("eṣa puṣpāñjaliḥ", "еш̣а пуш̣па̄н̃джалих̣"),
}
TARGET = {"morning-bhoga-arati": "4:30", "raja-bhoga-offering": "12:30", "sandhya-arati": "7:00"}
NONE = ["preparations", "srngara-arati", "breakfast-offering", "putting-deities-to-rest-noon", "afternoon-schedule", "ratri-kalina-arati", "putting-deities-to-rest-evening"]
KEYS = ("puṣpāñjali", "пушпанджали", "пуш̣па̄н̃джали")
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


for fn, txt in TXT.items():
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    sec = next(s for s in d["sections"] if s["id"] == "daily-deity-schedule")
    subs = {u["id"]: u for u in sec["subsections"]}
    total = 0
    for sid, tm in TARGET.items():
        c = subs[sid]["content"]
        idx = [i for i, x in enumerate(c) if x.get("type") == "instruction" and x["content"] == txt]
        total += len(idx)
        check(fn, f"{sid}: teksts burtiski, 1 reizi", len(idx) == 1, idx)
        if len(idx) == 1:
            nxt = c[idx[0] + 1]
            check(fn, f"{sid}: nākamais bloks = instruction «{tm}…»", nxt.get("type") == "instruction" and nxt["content"].startswith(tm + " "), nxt.get("content", "")[:40])
    check(fn, "teksts bez «ложечку»/«ачаман»/ācamana/spoonful", not any(w in txt for w in ("ложечк", "ачаман", "ācamana", "spoonful")), txt)
    allc = [x["content"] for u in sec["subsections"] for x in u["content"] if x.get("type") == "instruction" and x["content"] == txt]
    check(fn, "nodaļā tieši 3 reizes", len(allc) == 3 and total == 3, len(allc))
    for sid in NONE:
        c = subs[sid]["content"]
        bad = [x["content"][:40] for x in c if x.get("type") == "instruction" and ("eṣa puṣpāñjaliḥ" in x["content"] or "еш̣а пуш̣па̄н̃джалих̣" in x["content"] or x["content"] == txt)]
        check(fn, f"{sid}: bez šīs rindas", not bad, bad)
print(f"A215: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
