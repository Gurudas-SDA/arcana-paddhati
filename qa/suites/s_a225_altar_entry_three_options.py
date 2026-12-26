"""A225 — Satkirti msg 10257, 10275 (26.12.2026, balss), burtiski:
«То есть везде, где мы должны войти в алтарь, эти три опции должны использоваться» ·
«У нас есть три опции… не зависит от того, какой арати или пуджу мы совершаем. Перед тем, как зайти в комнату Божеств,
у нас есть три опции: или постучать, или позвонить, или хлопнуть в ладоши.»
Secība — msg 10281 (26.12): «Первое, что нужно сделать: постучите, или хлопните в ладоши, или позвоните в колокольчик. Мы так сделаем, такой порядок везде.»
Iemesls: pagaidu altārī nav pie kā klauvēt un zvaniņa nav blakus.
Pārbaude data/book.json (EN), book.ru.json, book.ru-iast.json — katrā vietā, kur pūdžārī IEIET Dievību istabā/altārī,
teikumā ir visas trīs izvēles (zvaniņš / klauvēt / sasist plaukstas):
  1 daily-deity-schedule/waking-the-lord (ieejas teikums, kas sākas «Затем»/«Then»; pirmais zvans ārpusē paliek)
  2 daily-deity-schedule/raja-bhoga-offering («12:25»)
  3 offering-bhoga/after-lords-meal (pirmais bloks; A95, S msg 10431: pēc 28. versijas tas ir 26. solis «Очистите руки водой из панча-патры для ачамана. Постучите, или хлопните…»)
  4 worship-sixteen-articles/asana-sthapana (pirmais bloks)
  5 main-worship-sixteen-items/main-worship-preliminary (bloks «В алтарной …» — ieeja altārī)
Nemainīgs: sadhararana-acamana (vispārīgais ačamana noteikums), «Перед входом в алтарную совершите ачаман»,
Gurudeva daršana teksts (mood) — saturs bez izmaiņām.
usage: python s_a225_altar_entry_three_options.py [data mape]
"""
import json
import os
import re
import sys

DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
RU3 = [re.compile(p, re.I) for p in (r"колокольчик", r"постуч|стуч", r"хлопн\w+ в ладоши|хлопа\w+ в ладоши")]
EN3 = [re.compile(p, re.I) for p in (r"ring(?:s)? the bell", r"knock", r"clap your hands|claps? (?:his|her|their) hands")]
SPOTS = [
    ("daily-deity-schedule", "waking-the-lord", lambda t: t.startswith(("Затем", "Then")) and re.search(r"войдите в комнату Божеств|enter the Deity room", t), "1 waking"),
    ("daily-deity-schedule", "raja-bhoga-offering", lambda t: t.startswith("12:25"), "2 raja-bhoga 12:25"),
    # A95, S msg 10431: pirmais after-lords-meal bloks bija «Спустя»/«After some time», tagad 26. solis
    ("offering-bhoga", "after-lords-meal", lambda t: t.replace("⟦", "").replace("⟧", "").startswith(("Очистите руки водой из панча-патры для ачамана", "Purify your hands for ācamana")), "3 after meal"),
    ("worship-sixteen-articles", "asana-sthapana", lambda t: re.match(r"(Войдите|Enter|Постучите|Knock)", t), "4 16-articles"),
    ("main-worship-sixteen-items", "main-worship-preliminary", lambda t: re.search(r"В алтарной|алтарную|In the Deity room|enter the Deity", t) and not t.startswith(("Перед входом", "Outside")), "5 main worship"),
]
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


for fn in ("book.json", "book.ru.json", "book.ru-iast.json"):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    pats = EN3 if fn == "book.json" else RU3
    subs = {(s["id"], u["id"]): [str(b.get("content") or "") for b in u["content"]] for s in d["sections"] for u in s.get("subsections") or []}
    for sid, uid, sel, label in SPOTS:
        c = [t for t in subs[(sid, uid)] if sel(t)]
        check(fn, f"{label}: ieejas teikums atrasts", len(c) == 1, (len(c), c))
        if len(c) == 1:
            miss = [p.pattern for p in pats if not p.search(c[0])]
            check(fn, f"{label}: trīs izvēles (zvaniņš/klauvēt/plaukstas)", not miss, (miss, c[0][:120]))
            pos = [m.start() if m else -1 for m in (pats[i].search(c[0]) for i in (1, 2, 0))]
            check(fn, f"{label}: secība klauvēt → plaukstas → zvaniņš (msg 10281)", -1 not in pos and pos == sorted(pos), (pos, c[0][:120]))
    # nemainīgie
    ac = subs[("daily-duties-brahma-muhurta", "sadhararana-acamana")]
    check(fn, "ačamana vispārīgais noteikums nemainīts", any(t.startswith(("Перед тем как войти в комнату Божеств", "Always perform ācamana before entering the Deity room")) for t in ac), ac[-1][:80] if ac else "")
    mp = subs[("main-worship-sixteen-items", "main-worship-preliminary")]
    check(fn, "«Перед входом в алтарную совершите ачаман» nemainīts", mp[0].startswith(("Перед входом в алтарную совершите ачаман", "Outside the Deity room, perform")), mp[0][:80])
print(f"A225: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
