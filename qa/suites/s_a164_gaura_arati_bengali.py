"""A164 (Satkirti 18.12.2026 msg 9139, burtiski): «А-164, ну, дак- дакхина пишут, дакшина не не поют, нитай чанд, нитай чанда. Нитай чанд корена. Ну, коро- короче, как бенгальцы поют, потом разберёмся. Давай, как бенгальцы.»
«Шри Гаура-арати» (song-gaura-arati): IAST (sanskrit + wbw) — как поют бенгальцы (Gaudīya Maṭha «Arcana-paddhati» p.85): 14 слов
  gorācānder, ārotiko, taṭa-bane, jaga-mano lobhā, dakhiṇe, nitāicānd, gorācānd, korena, sañjaya-mukunda-bāsu-ghoṣ-ādi (дефис, bāsu, ghoṣ), badana, bana-mālā, kore.
Проверка: все 11 книг (ru, ru-iast, en, lv, de, fr, es, it, uk, hu, pt, lt); в ru.json — кириллическое зеркало.
usage: python s_a164_gaura_arati_bengali.py
"""
import glob
import json
import os
import re
import sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def find(n, i):
    if isinstance(n, dict):
        if n.get("id") == i:
            return n
        for v in n.values():
            r = find(v, i)
            if r:
                return r
    elif isinstance(n, list):
        for v in n:
            r = find(v, i)
            if r:
                return r


LAT_NEW = ["jaya jaya gorācānder ārotiko śobhā", "jāhnavī-taṭa-bane jaga-mano lobhā", "dakhiṇe nitāicānd, bāme", "bosiyāche gorācānd ratna",
           "ārati korena brahmā-ādi", "sañjaya-mukunda-bāsu-ghoṣ-ādi gāya", "vadana".replace("v", "b") + " ujjvala", "gala-deśe bana-mālā kore jhalamala"]
LAT_OLD = [r"gorācāṅd", r"āratiko", r"taṭa-vane", r"jaga-mana-lobhā", r"dakṣiṇe", r"nitāicāṅd", r"\bkarena\b", r"vāsu-ghoṣ", r"\bvadana ujjvala", r"vana-mālā kare"]
LAT_WBW_NEW = ["gorācānder —", "bane —", "mano —", "dakhiṇe", "nitāicānd", "gorācānd —", "korena", "bāsu-ghoṣ —", "badana", "bana-mālā", "kore"]
CYR_NEW = ["гора̄ча̄ндер", "а̄ротико", "тат̣а-бане", "джага-мано лобха̄", "дакхин̣е", "нита̄ича̄нд", "гора̄ча̄нд ратна", "а̄рати корена", "мукунда-ба̄су-гхош̣-а̄ди", "бадана уджджвала", "бана-ма̄ла̄ коре"]
CYR_OLD = ["гора̄ча̄н̇д", "а̄ратико", "тат̣а-ване", "джага-мана-лобха̄", "дакш̣ин̣е", "нита̄ича̄н̇д", "карена", "ва̄су-гхош̣а", "вадана уджджвала", "вана-ма̄ла̄ каре"]

for f in sorted(glob.glob(os.path.join(DATA, "book*.json"))):
    fn = os.path.basename(f)
    b = json.load(open(f, encoding="utf-8"))
    node = find(b, "song-gaura-arati")
    vs = [x for x in node["content"] if x.get("type") == "verse"]
    sk = "\n".join(x["sanskrit"] for x in vs)
    wbw = "\n".join(x.get("wbw", "") for x in vs)
    allt = sk + "\n" + wbw
    check(fn, "7 verses", len(vs) == 7, len(vs))
    if fn == "book.ru.json":
        miss = [w for w in CYR_NEW if w not in allt]
        old = [w for w in CYR_OLD if w in allt]
    else:
        miss = [w for w in LAT_NEW if w not in sk] + ([w for w in LAT_WBW_NEW if w not in wbw] if fn in ("book.ru-iast.json", "book.json") else [])
        old = [w for w in LAT_OLD if re.search(w, allt)]
    check(fn, "bengāļu rakstība visās 14 vietās", not miss, miss)
    check(fn, "vecās (sanskritizētās) formas nav", not old, old)

print(f"s_a164: {sum(res)}/{len(res)} passed", flush=True)
sys.exit(0 if all(res) else 1)
