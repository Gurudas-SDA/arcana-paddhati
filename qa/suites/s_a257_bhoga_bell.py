"""A257 — Satkirti msg 11251–11271 (29.12.2026), burtiski, 7. nodaļa «Предложение бхоги» (offering-bhoga):
11251: «Просто "на асане (коврике)". "Предназначенном для служения" не пишем.»
11253: «Налейте из панчапатры немного воды в правую ладонь и, держа её на уровне сердца, произнесите мантру очищения»
11254: «звоня в колокольчик, закройте занавес алтаря»
11263: «звоня в колокольчик, очистите цветы, произнося мантру. Всё.»
11266/11267: 7.4 «Все действия совершаются, звоня в колокольчик. Цветы, воду…» — убрать; «глава 7 «Предложение бхоги», где последнее предложение про асану (коврик), — потом отдельно:
  «Все действия поклонения совершаются, звоня в колокольчик». Это будет общее правило для этой главы.» (L: «совершайте» — грамматика)
11269: 7.5 «Если обстоятельства не позволяют окроплять…» — убрать полностью; «Окропляя, очень тихо произнесите»; «или совершая круговые движения» — убрать.
11270: 7.8 «Звоня в колокольчик, откройте занавес и совершите арати».
11271: 7.9 «поменять местами панча-патру и висарджана-патру; «Их три» (без «смотрите ниже»)».
Pieņemšana: visas 9 izmaiņas ru, ru-iast un en (en — tās pašas izmaiņas angliski).
# tehniskais slieksnis Lipikāra, nav S noteikums: bloki meklēti pēc teksta sākuma/apakšnodaļas id.
usage: python s_a257_bhoga_bell.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


RU = dict(
    r1="Все действия, связанные с поклонением, включая ачаман, чтение гаятри и непосредственно служение на алтаре, следует совершать на ⟦асане⟧ (коврике).",
    r2="Все действия поклонения следует совершать, звоня в колокольчик.",
    r3="Налейте из ⟦панча-патры⟧ немного воды в правую ладонь и, держа её на уровне сердца, прочитайте ⟦мантру⟧ очищения:",
    r4="Звоня в колокольчик, закройте занавес алтаря.",
    r5="Звоня в колокольчик, очистите цветы, произнося ⟦мантру⟧:",
    r7_end=" Окропляя, очень тихо произнесите:",
    r8="Звоня в колокольчик, откройте занавес и совершите арати.",
    r9_has="Таких сосудов три.",
    r9_hasnot="смотрите ниже",
    r9_order=["Ачаман", "Висарджана-патра", "Панча-патра", "Первая панча-патра", "Вторая панча-патра", "Третья панча-патра"],
    old_r3="Затем возьмите", old_r6="Цветы, воду и другие предметы можно предлагать", old_r7="круговые движения", old_r1="предназначенном для служения",
)
EN = dict(
    r1="Sanskrit",  # nenotiek tiešā salīdzinājumā — skat. zemāk
    r2="Perform all acts of worship while ringing the bell.",
    r3="Pour a little water from the ⟦pañca-pātra⟧ into your right palm and, holding it at heart level, recite the ⟦mantra⟧ of purification:",
    r4="While ringing the bell, close the altar curtain.",
    r5="While ringing the bell, purify the flowers by reciting the ⟦mantra⟧:",
    r7_end=" While sprinkling, very softly chant:",
    r8="While ringing the bell, open the curtain and perform ārati.",
    r9_has="There are three.",
    r9_hasnot="see below",
    r9_order=["Ācamana", "Visarjanīya-pātra", "Pañca-pātra", "The first pañca-pātra", "The second pañca-pātra", "The third pañca-pātra"],
    old_r3="Then take a little water", old_r6="Flowers, water and other articles may be offered", old_r7="circular motions", old_r1="a mat intended for service",
)


def find(o, sid):
    if isinstance(o, dict):
        if o.get("id") == sid and "content" in o:
            return o
        for v in o.values():
            r = find(v, sid)
            if r:
                return r
    elif isinstance(o, list):
        for v in o:
            r = find(v, sid)
            if r:
                return r
    return None


def texts(sec):
    return [b.get("content", "") for b in sec["content"] if isinstance(b.get("content"), str)]


for fn, T, lang in (("book.ru.json", RU, "ru"), ("book.ru-iast.json", RU, "ru-iast"), ("book.json", EN, "en")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    ch = find(d, "offering-bhoga")
    sub = {s["id"]: s for s in ch["subsections"]}
    c = ch["content"]
    t0 = [b for b in c if b.get("type") == "text"]
    # 1-2: A304 (S msg 12455/12469) — asana / zvaniņa noteikumi pārcelti no ievada uz 7.9 «Пояснения» beigām (jaunie teksti — s_a304)
    ex9 = sub["explanations"]["content"][-1]["content"].split("\n")
    if lang == "en":
        ok1 = any(t.endswith("are performed on an ⟦āsana⟧ (mat).") for t in ex9)
    else:
        ok1 = any(t.endswith("совершают на ⟦асане⟧ (коврике).") for t in ex9)
    check(fn, "1 asana (коврике) / (mat) — 7.9, bez «предназначенном для служения»", ok1 and not any(T["old_r1"] in t for t in texts(ch) + ex9), ex9[-2:])
    ok2 = ex9[-1] == ("Все действия поклонения совершают, звоня в колокольчик." if lang != "en" else "All acts of worship are performed while ringing the bell.") and not any("звоня в колокольчик" in t and t.startswith("Все действия") for t in texts(ch))
    check(fn, "2 zvaniņa noteikums — 7.9 pēdējā rinda, ievadā tā nav", ok2, ex9[-2:])
    # 3-4
    pre = [b["content"] for b in sub["preparation"]["content"] if isinstance(b.get("content"), str)]
    check(fn, "3 7.1 ūdens no pañca-pātra labajā delnā", T["r3"] in pre and not any(T["old_r3"] in t for t in pre), pre[:6])
    check(fn, "4 7.1 «звоня в колокольчик, закройте занавес»", T["r4"] in pre, pre)
    # 5
    fl = [b["content"] for b in sub["flowers-purification"]["content"] if isinstance(b.get("content"), str)]
    check(fn, "5 7.3 «звоня в колокольчик, очистите цветы…»", T["r5"] in fl, fl)
    # 6
    gc = [b["content"] for b in sub["guru-ceremony"]["content"] if isinstance(b.get("content"), str)]
    check(fn, "6 7.4 bez «Все действия … колокольчик» un bez «Цветы, воду…»", not any(("колокольчик" in t and t.startswith("Все действия")) or t.startswith("Perform all actions") or T["old_r6"] in t for t in gc), gc[:3])
    # 7
    bp = [b["content"] for b in sub["bhoga-procedure"]["content"] if isinstance(b.get("content"), str)]
    # A258 (S msg 11276, 11281, 29.12.2026): 7.5 bloks pārrakstīts pilnībā (vītne, śaṅkha/karotīte) — pilno tekstu pārbauda s_a258; šeit tikai A257 daļa
    s7 = [t for t in bp if "недостатки, допущенные при приготовлении" in t or "faults made during preparation" in t]
    check(fn, "7 7.5 «Окропляя, очень тихо произнесите:» bez apļveida kustībām", len(s7) == 1 and s7[0].endswith(T["r7_end"]) and T["old_r7"] not in s7[0], s7)
    # 8
    cd = [b["content"] for b in sub["concluding-duties"]["content"] if isinstance(b.get("content"), str)]
    check(fn, "8 7.8 «Звоня в колокольчик, откройте занавес…»", T["r8"] in cd, cd)
    # 9
    ex = sub["explanations"]["content"][0]["content"]
    lines = ex.split("\n")
    heads = [l.split("⟧")[0].lstrip("⟦") for l in lines]
    pos = [heads.index(h) if h in heads else -1 for h in T["r9_order"]]
    check(fn, "9 7.9 secība ačamana, visarjana, pañca-pātra, 1., 2., 3.", all(p >= 0 for p in pos) and pos == sorted(pos), heads)
    check(fn, "9 7.9 «Их три.» bez «смотрите ниже»", T["r9_has"] in ex and T["r9_hasnot"] not in ex, ex[:600])
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
