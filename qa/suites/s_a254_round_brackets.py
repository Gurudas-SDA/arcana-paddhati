"""A254 — Satkirti msg 11201 / 11204 / 11206 (grāmatas saturs): 1.4 «Нанесение тилаки» — «[Здесь изображают лист туласи.]» kvadrātiekavās, blakus «(двадаша-нама-смарана-мантра)» apaļajās.
Satkirti vārdi: «нужно унифицировать всё в скобки или квадрат — это грамматически правильно?»; msg 11206: «их не надо… просто убрать надо».
Lēmums: avotu norādes («[Падьявали, 74]», «[ШБ 3.9.25]») un vietturis «имя вашего духовного учителя» — APAĻĀS iekavas;
norādījumos vārdi iekavās ir teikuma turpinājums — iekavas NOŅEMTAS (ne kvadrātiekavas, ne apaļās), vajadzīgie komati;
kvadrātiekavas PALIEK tikai tulkotāja/redaktora iespraudumiem pantu un lūgšanu tulkojumos un citātos.
Pieņemšana (data/book.ru.json, book.ru-iast.json, book.json):
  a) avotu norādes un vietturis — apaļajās, nav kvadrātā;
  b) norādījumu teikumi — galīgajā tekstā burtiski bez iekavām (saraksts zemāk), vecā forma ar [] vai () nav;
  c) tulkotāja iespraudumi tulkojumos un citātos PALIEK kvadrātiekavās.
# tehniskais slieksnis Lipikāra, nav S noteikums: saraksti zemāk ir pilns izvērtējums 29.12.2026.
usage: python s_a254_round_brackets.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

ROUND_RU = ["Шримад-Бхагаватам 10.90.48", "Гаруда-пурана", "Ригведа-самхита", "ШБ 3.9.25", "Падьявали, 74",
            "Шри Чайтанья-чаритамрита, Ади-лила, 1.16", "имя вашего духовного учителя"]
PLAIN_RU = [  # (старое содержимое без скобок, итоговая фраза)
    "Здесь изображают лист туласи.",
    "Налейте ложку воды из ⟦панча-патры⟧ или чаши для ачамана в углубление",
    "Отпейте немного воды со стороны края ладони, а остаток вылейте на землю.",
    "Очистите правую руку, налив в правую ладонь еще одну ложку воды, а затем вылив эту воду на землю.",
    "Можно также просто поставить перед Божествами свежий стакан воды.",
    "Сразу под украшенным драгоценными камнями алтарем ⟦Шри Гаурасундары⟧ находится другой алтарь, на котором восседает ⟦Шри Гурудев⟧.",
    "стебелька травы куша или панча-патры предложите",
    "Это называется ⟦прасадханой⟧, то есть омовение ⟦Шри Гурудева⟧ и поднесение ему одежды завершены.",
    "знак тилаки или мысленно представьте, как делаете это.",
    "При необходимости закрепите ее чанданой.",
]
SQUARE_RU = [
    "Голоке Вриндавана-дхаме", "шикша- и дикша-", "Гададхара Пандит", "превыше всего",
    "Иначе говоря, если вкушать маха-прасад в духе служения Господу, материальной жизни приходит конец и в сердце пробуждается божественная любовь.",
    "Когда вы проявитесь в их сердцах, им раскроется вся таттва и сиддханта.",
    "потому что разбил глиняный горшок с простоквашей", "Я почтительно кланяюсь этому Дамодаре.",
    "Со страхом глядя на хворостину в руке матери", "т.е. картик", "…",
]
ROUND_EN = ["Śrī-mad-Bhāgavatam 10.90.48", "Garuḍa Purāṇa", "Rig Veda Samhita", "SB 3.9.25", "Padyāvalī 74",
            "Śrī Caitanya-caritāmṛta Ādi-līlā 1.16", "name of your spiritual master"]
PLAIN_EN = [
    "This is where one forms the shape of a tulasī leaf.",
    "Drop a spoonful of water from the ⟦pañca-pātra⟧, or ācamana cup into the centre",
    "Sip a little of the water from the end of the palm and",
    "Purify the right hand, by dropping a new spoonful of water in the palm of the right hand and then throwing that water to the ground.",
    "Or one may simply place a fresh glass of water before the Deities.",
    "Just below the jewelled altar of ⟦Śrī Gaurasundara⟧, there is another altar, upon which ⟦śrī gurudeva⟧ is sitting.",
    "blade of kuśa grass or with the pañca-pātra at his lotus feet",
    "This is called ⟦prasādhana⟧, meaning that the bathing of ⟦śrī gurudeva⟧ and offering cloth to him is complete.",
    "Draw the tilaka mark on śrī gurudeva or meditate on doing so.",
    "If necessary, use candana to make it adhere.",
]
SQUARE_EN = [
    "Goloka Vṛndāvana-dhāma", "śikṣā and dīkṣā", "Gadādhara Paṇḍita", "above all", "O Lord!", "of dawn", "of their own guru",
    "anger, greed and so on", "Śrī Kṛṣṇa", "…",
]
SPEC = {
    "book.ru.json": (ROUND_RU, PLAIN_RU, SQUARE_RU),
    "book.ru-iast.json": (ROUND_RU, PLAIN_RU, SQUARE_RU),
    "book.json": (ROUND_EN, PLAIN_EN, SQUARE_EN),
}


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


for fn, (rnd, plain, sq) in SPEC.items():
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    blob = "\n".join(strings(d))
    for t in rnd:
        check(fn, f"a «({t[:40]})» apaļajās, nav kvadrātā", f"({t})" in blob and f"[{t}]" not in blob, t[:60])
    for t in plain:
        # bez iekavām: frāze ir tekstā burtiski un neviena puse nav ietverta ( ) vai [ ]
        ok = t in blob and f"({t}" not in blob and f"[{t}" not in blob and f"{t})" not in blob and f"{t}]" not in blob
        check(fn, f"b bez iekavām: «{t[:50]}…»", ok, t[:80])
    for t in sq:
        check(fn, f"c «[{t[:40]}]» paliek kvadrātā", f"[{t}]" in blob, t[:60])

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
