"""A254 — Satkirti msg 11201 / 11204 (grāmatas saturs): 1.4 «Нанесение тилаки» — «[Здесь изображают лист туласи.]» kvadrātiekavās, blakus «(двадаша-нама-смарана-мантра)» apaļajās.
Satkirti vārdi: «нужно унифицировать всё в скобки или квадрат — это грамматически правильно?»
Lēmums (solīts Satkirti): mūsu paskaidrojumos un norādījumos, kā arī avotu norādēs («[Падьявали, 74]», «[ШБ 3.9.25]») — APAĻĀS iekavas;
kvadrātiekavas PALIEK tikai vārdiem, ko tulkotājs/redaktors iespraudis pantu un lūgšanu tulkojumos vai citātos.
Pieņemšana (data/book.ru.json, book.ru-iast.json, book.json):
  a) katrs paskaidrojums/norādījums un avota norāde (saraksts zemāk) ir apaļajās iekavās un NAV kvadrātiekavās;
  b) tulkotāja iespraudumi pantu tulkojumos un citātos (saraksts zemāk) PALIEK kvadrātiekavās;
  c) tekstos ar apaļajām «( )» nav izmainīts neviens vārds: atņemot ()[] teksts sakrīt ar pirms-labojuma tekstu (pārbauda skripts; šeit — fiksētie fragmenti).
# tehniskais slieksnis Lipikāra, nav S noteikums: saraksti zemāk ir pilns izvērtējums 29.12.2026 (56 vietas apaļajās).
usage: python s_a254_round_brackets.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

ROUND_RU = [
    "Здесь изображают лист туласи.", "из ⟦панча-патры⟧ или чаши для ачамана", "со стороны края ладони",
    "налив в правую ладонь еще одну ложку воды, а затем вылив эту воду на землю",
    "Можно также просто поставить перед Божествами свежий стакан воды.", "имя вашего духовного учителя",
    "Сразу под украшенным драгоценными камнями алтарем ⟦Шри Гаурасундары⟧ находится другой алтарь, на котором восседает ⟦Шри Гурудев⟧.",
    "или панча-патры", "то есть омовение ⟦Шри Гурудева⟧ и поднесение ему одежды завершены",
    "или мысленно представьте, как делаете это", "При необходимости закрепите ее чанданой.",
    "Шримад-Бхагаватам 10.90.48", "Гаруда-пурана", "Ригведа-самхита", "ШБ 3.9.25", "Падьявали, 74",
    "Шри Чайтанья-чаритамрита, Ади-лила, 1.16",
]
SQUARE_RU = [
    "Голоке Вриндавана-дхаме", "шикша- и дикша-", "Гададхара Пандит", "превыше всего",
    "Иначе говоря, если вкушать маха-прасад в духе служения Господу, материальной жизни приходит конец и в сердце пробуждается божественная любовь.",
    "Когда вы проявитесь в их сердцах, им раскроется вся таттва и сиддханта.",
    "потому что разбил глиняный горшок с простоквашей", "Я почтительно кланяюсь этому Дамодаре.",
    "Со страхом глядя на хворостину в руке матери", "т.е. картик", "…",
]
ROUND_EN = [
    "This is where one forms the shape of a tulasī leaf.", "from the ⟦pañca-pātra⟧, or ācamana cup", "from the end of the palm",
    "Or one may simply place a fresh glass of water before the Deities.", "name of your spiritual master", "or with the pañca-pātra",
    "meaning that the bathing of ⟦śrī gurudeva⟧ and offering cloth to him is complete", "or meditate on doing so",
    "If necessary, use candana to make it adhere.", "Śrī-mad-Bhāgavatam 10.90.48", "Garuḍa Purāṇa", "Rig Veda Samhita",
    "SB 3.9.25", "Padyāvalī 74", "Śrī Caitanya-caritāmṛta Ādi-līlā 1.16",
]
SQUARE_EN = [
    "Goloka Vṛndāvana-dhāma", "śikṣā and dīkṣā", "Gadādhara Paṇḍita", "above all", "O Lord!", "of dawn", "of their own guru",
    "anger, greed and so on", "Śrī Kṛṣṇa", "…",
]
SPEC = {
    "book.ru.json": (ROUND_RU, SQUARE_RU),
    "book.ru-iast.json": (ROUND_RU, SQUARE_RU),
    "book.json": (ROUND_EN, SQUARE_EN),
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


for fn, (rnd, sq) in SPEC.items():
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    blob = "\n".join(strings(d))
    for t in rnd:
        if fn == "book.ru-iast.json" and t.startswith("Сразу под") is False and False:
            continue
        # ru-iast: tekstu fragmenti ar ⟦…⟧ ir tādi paši (iekšēja iezīme); IAST variants tikai ar sanskritu — tāpēc pārbaude pēc kirilicas/EN fragmenta
        check(fn, f"a «({t[:40]}…)» apaļajās, nav kvadrātā", f"({t})" in blob and f"[{t}]" not in blob, t[:60])
    for t in sq:
        check(fn, f"b «[{t[:40]}]» paliek kvadrātā", f"[{t}]" in blob, t[:60])
    # tulasi lapas teikums blakus dvādaśa-nāma — vienāds iekavu veids (S: «унифицировать»)
    if fn != "book.json":
        i = blob.find("лист туласи.")
        seg = blob[max(0, i - 40): i + 400]
        check(fn, "a 1.4: «(Здесь изображают лист туласи.)» un «(двадаша-нама-смарана-мантра)» — abi apaļajās",
              "(Здесь изображают лист туласи.)" in seg and ("(⟦двадаша-нама-смарана-мантра⟧)" in seg or "(⟦dvādaśa-nāma-smaraṇa-mantra⟧)" in seg or "(⟦двадаша" in seg), seg[:200])

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
