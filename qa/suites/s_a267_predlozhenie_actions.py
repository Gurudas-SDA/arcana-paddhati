"""A267 — Satkirti msg 11475 (29.12.2026), atbilde uz jautājumu par 5.17 nosaukumu «Предложение махапрасада»: «Да, везде пишем „предложение“». Turpina viņa lēmumu msg 10859
(«подношение бхоги» → «предложение бхоги»).
Noteikums: «подношение» kā DARBĪBA → «предложение» (pareizā locījumā, saskaņojot blakus vārdus); «подношение» kā PRIEKŠMETS (uz šķīvja), vēstules-подношения, panta tulkojums,
аргхья kā priekšmets un svāhā «возглас подношения» PALIEK. Tikai RU: data/book.ru.json, data/book.ru-iast.json, scripts/moods/moods.json (citātu tulkojumi) un ģeneratoru avoti
(scripts/chapters/ch99_conclusion/chapter_ru.md). EN nemainās; apakšnodaļu id nemainās.
Pieņemšana: 27 vietas pēc saraksta (NEW) ir pārrakstītas, vecās formas (OLD) nav; visas palikušās «подношени*» vietas atbilst atļautajam sarakstam (ALLOWED = priekšmets u.c.).
# tehniskais slieksnis Lipikāra, nav S noteikums: ALLOWED saraksts = Satkirti noteikuma «darbība → предложение, priekšmets paliek» pielietojums (Lipikāras klasifikācija pa vietām).
usage: python s_a267_predlozhenie_actions.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

# (vecais, jaunais) — S 11475 + lēmums 10859; skaitļi — vietu numuri koordinatora sarakstā
PAIRS = [
    ("предназначенные для подношения Господу", "предназначенные для предложения Господу"),                       # 2
    ("сопровождают подношение веточки", "сопровождают предложение веточки"),                                     # 6
    ("Подношение завтрака", "Предложение завтрака"),                                                             # 8, 10
    ("Сделайте подношение (см. порядок предложения)", "Предложите ⟦бхогу⟧ (см. порядок предложения)"),         # 14
    ("Сандхья-арати и подношение", "Сандхья-арати и предложение бхоги"),                                         # 15
    ("Ратри-калина-арати и подношение", "Ратри-калина-арати и предложение бхоги"),                               # 18
    ("прочее для подношения.", "прочее для предложения."),                                                       # 17
    ("подготовьтесь к подношению.", "подготовьтесь к предложению."),                                             # 20
    ("В подношение необходимо вкладывать сердце. Поэтому подношение имеет", "В предложение необходимо вкладывать сердце. Поэтому предложение имеет"),  # 23, 24
    ("можно заменить медитацией и подношением воды", "можно заменить медитацией и предложением воды"),          # 26
    ("можно заменить мысленным подношением и предложением воды", "можно заменить медитацией и предложением воды"),  # 86
    ("Подношение маха-прасада", "Предложение маха-прасада"),                                                       # 53
    ("Одного подношения груды цветов", "Одного предложения груды цветов"),                                       # 55
    ("значение подношения пушпанджали", "значение предложения пушпанджали"),                                     # 56
    ("отдельное подношение Гауранге и отдельное подношение Радха-Кришне", "отдельное предложение Гауранге и отдельное предложение Радха-Кришне"),  # 58, 59
    ("не совершаем отдельного подношения", "не совершаем отдельного предложения"),                               # 60
    ("во время подношения вы должны", "во время предложения вы должны"),                                         # 61
    ("правильного подношения маха-прасада", "правильного предложения маха-прасада"),                               # 62
    ("время подношения совпало", "время предложения совпало"),                                                   # 72
    ("таким образом подношение ⟦маха-прасада⟧", "таким образом предложение ⟦маха-прасада⟧"),                       # 77
    ("это подношение огня", "это предложение огня"),                                                             # 82
    ("сами предметы подношения не имеют", "сами предлагаемые предметы не имеют"),                                # 83
    ("tāmbūla-arpaṇa — подношением тамбулы", "tāmbūla-arpaṇa — предложением тамбулы"),                          # 96
    ("payaḥ-dāna — подношением воды", "payaḥ-dāna — предложением воды"),                                        # 97
]
OLD_ONLY = [o for o, n in PAIRS if o not in ("Подношение маха-прасада",) or True]
# palikušās «подношени*» vietas — priekšmets / vēstules / panta tulkojums / аргхья / svāhā «возглас подношения» (koordinatora saraksts: NEMAINĪT)
ALLOWED = ["возглас подношения", "почтительное подношение", "символическое подношение", "аргхья, подношение", "найведья, подношение", "приму его подношение",
           "для подношений", "внесите подношение", "с подношением", "никакого подношения", "остатки подношения", "остатков подношения", "окропляет подношение", "окропите подношение",  # A328: paraksts zem zīmējuma 7.5 (S msg 13022 «окропляем подношение водичкой из раковины» — подношение = priekšmets, kā «окропляет подношение»)
           "над подношением", "любое другое подношение", "подношения и поклонение", "и подношения своих", "и подношения учеников", "письма-подношения",
           "читают свои подношения", "их подношениями", "самое полное подношение дня",
           "перед подношением Радха-Кришне", "воплощение подношений"]   # A264: panta tulkojums (Пуруша-сукта 8, «Арчана-дипика» burtiski) — nemainīt;   # tikai moods.json (citāts, kas grāmatā nav); nav koordinatora sarakstā → NEmainīts, S jāziņo


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


def strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)
    elif isinstance(o, str):
        yield o


def check_text(where, texts):
    blob = "\n".join(texts)
    for old, new in PAIRS:
        if where == "book.ru.json" and "arpaṇa" in old or where == "book.ru.json" and "dāna" in old:
            # book.ru.json: wbw ar kirilicas transliterāciju («арпан̣а — подношением тамбулы»), bez latīņu — salīdzina tikai «— подношением …»
            old, new = old.split(" — ")[1], new.split(" — ")[1]
        check(where, f"nav vecā «{old[:60]}»", old not in blob, blob[blob.find(old) - 40:blob.find(old) + 80] if old in blob else "")
        check(where, f"ir jaunais «{new[:60]}»", new in blob, "")
    bad = []
    for t in texts:
        for m in re.finditer(r"подношени\w*", t, re.I):
            w = t[max(0, m.start() - 30):m.end() + 25]
            if not any(a in w for a in ALLOWED):
                bad.append(w.replace("\n", " "))
    check(where, "palikušās «подношени*» vietas = tikai atļautais saraksts (priekšmets u.c.)", not bad, bad[:3])


for fn in ("book.ru.json", "book.ru-iast.json"):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    check_text(fn, list(strings(d["sections"])))
    ids = {n["id"] for s in d["sections"] for n in [s] + (s.get("subsections") or [])}
    check(fn, "apakšnodaļu id nemainīti (offering-maha-prasada, bhoga-procedure)", {"offering-maha-prasada", "bhoga-procedure"} <= ids, "")

en = json.load(open(os.path.join(DATA, "book.json"), encoding="utf-8"))
enb = "\n".join(strings(en["sections"]))
check("book.json", "EN nemainās (nav «Preparation of offering» u.c. izmaiņu: «meditation and the offering of water» paliek)", "meditation and the offering of water" in enb, "")

mj = json.load(open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8"))
tr = []
for e in mj:
    for ent in [e] + (e.get("more") or []):
        t = ent.get("translations") or ent.get("translation") or {}
        tr += [t[k] for k in ("ru", "ru-iast") if k in t]
bad = [t[max(0, m.start() - 30):m.end() + 25] for t in tr for m in re.finditer(r"подношени\w*", t, re.I)
       if not any(a in t[max(0, m.start() - 30):m.end() + 25] for a in ALLOWED)]
check("moods.json", "Gurudeva citātu tulkojumos (ru, ru-iast) palikušās «подношени*» = tikai atļautais saraksts", not bad, bad[:3])
ml = "\n".join(tr)
for old, new in PAIRS[8:9] + PAIRS[14:18] + PAIRS[20:22]:
    check("moods.json", f"citātu tulkojumos nav «{old[:50]}», ir jaunais", old not in ml and new in ml, "")

ch = os.path.join(ROOT, "scripts", "chapters", "ch99_conclusion", "chapter_ru.md")
chs = open(ch, encoding="utf-8").read()
check("ch99 chapter_ru.md", "ģeneratora avots: tāmbūla-arpaṇa / payaḥ-dāna — «предложением»", "tāmbūla-arpaṇa — предложением тамбулы" in chs and "payaḥ-dāna — предложением воды" in chs, "")
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
# rakstība vienādota A294c: sagaidāmajās grāmatas vērtībās «маха-прасад» (ar defisi, pēc Vedabase RU / «Арчана-дипика» RU); S burtiskie citāti docstringā — oriģinālā rakstībā
