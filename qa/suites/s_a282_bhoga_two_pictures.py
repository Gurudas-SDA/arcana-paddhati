"""A282 — Satkirti msg 11734 (30.12.2026), burtiski: «И с теми исправлениями также внесите два рисунка вместо тех двух»
Nodaļa 7 «Предложение бхоги», 7.1 «Подготовка» (offering-bhoga / preparation): divi zīmējumi (image-row) aizstāti ar jaunajiem
(PNG 1086×1448, vertikāli): poza_1_plauksta_sirds_v3 → bhoga/gesture-5-water-palm-heart.jpg, poza_2_piles_uz_galvas_v2 → bhoga/gesture-6-drops-on-head.jpg.
Jauni faila nosaukumi (pārlūka/SW kešs nerāda veco). Paraksti (caption): 1. zīmējumam «ладони» → «ладонь» (S msg 12013, 31.12.2026: «Исправ»); alt atbilst attēlam; width/height = 1086×1448 (nesaspiests).
Pieņemšana: ru, ru-iast, en datos; masters + public jpg + webp (lib/webp-images.json); veco nosaukumu nav aktīvajās valodās, skriptos un failos.
# tehniskais slieksnis Lipikāra, nav S noteikums: bloki meklēti pēc apakšnodaļas id (preparation).
usage: python s_a282_bhoga_two_pictures.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


NEW = ["bhoga/gesture-5-water-palm-heart.jpg", "bhoga/gesture-6-drops-on-head.jpg"]
OLD = ["bhoga/gesture-5-water-palms.jpg", "bhoga/gesture-6-sprinkle-head.jpg"]
CASES = (
    ("book.ru.json", ["Ладонь с водой на уровне сердца", "Капли воды на голову"],
     ["⟦ом̇ апавитрах̣…⟧ — ладонь с водой на уровне сердца", "⟦ш́рӣ виш̣н̣у…⟧ — окропите голову"]),
    ("book.ru-iast.json", ["Ладонь с водой на уровне сердца", "Капли воды на голову"],
     ["⟦oṁ apavitraḥ…⟧ — ладонь с водой на уровне сердца", "⟦śrī viṣṇu…⟧ — окропите голову"]),
    ("book.json", ["Palm with water at heart level", "Drops of water on the head"],
     ["⟦oṁ apavitraḥ…⟧ — hold the palm with water at heart level", "⟦śrī viṣṇu…⟧ — sprinkle the head"]),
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


for fn, alts, caps in CASES:
    raw = open(os.path.join(DATA, fn), encoding="utf-8").read()
    d = json.loads(raw)
    ch = find(d, "offering-bhoga")
    prep = [s for s in ch["subsections"] if s["id"] == "preparation"][0]
    rows = [b for b in prep["content"] if b.get("type") == "image-row"]
    imgs = rows[0]["images"] if rows else []
    check(fn, "1 7.1: pirmā image-row = jaunie 2 faili (gesture-5-water-palm-heart, gesture-6-drops-on-head)", [i["src"] for i in imgs] == NEW, [i.get("src") for i in imgs])
    check(fn, "2 alt atbilst attēlam", [i.get("alt") for i in imgs] == alts, [i.get("alt") for i in imgs])
    check(fn, "3 paraksti (caption)", [i.get("caption") for i in imgs] == caps, [i.get("caption") for i in imgs])
    check(fn, "4 width/height 1086×1448 (proporcija nesaspiesta)", all(i.get("width") == 1086 and i.get("height") == 1448 for i in imgs), imgs)
    check(fn, "5 vecie nosaukumi datu failā nekur nav", not any(o in raw for o in OLD), [o for o in OLD if o in raw])

wm = json.load(open(os.path.join(ROOT, "lib", "webp-images.json"), encoding="utf-8"))
for n in NEW:
    p = os.path.join(ROOT, "public", "media", n)
    m = os.path.join(ROOT, "masters", "media", n)
    ok = os.path.exists(p) and Image.open(p).size == (1086, 1448)
    check(n, "6 public jpg 1086×1448", ok, p)
    check(n, "7 masters jpg", os.path.exists(m), m)
    w = wm.get(n)
    check(n, "8 webp kartē un fails eksistē", bool(w) and os.path.exists(os.path.join(ROOT, "public", "media", w)) and Image.open(os.path.join(ROOT, "public", "media", w)).size == (1086, 1448), w)
for o in OLD:
    base = o[:-4]
    left = [f for f in os.listdir(os.path.join(ROOT, "public", "media", "bhoga")) if f.startswith(os.path.basename(base))]
    left += [f for f in os.listdir(os.path.join(ROOT, "masters", "media", "bhoga")) if f.startswith(os.path.basename(base))]
    check(o, "9 vecie faili (jpg/webp, public + masters) izņemti, kartē un skriptā nav", not left and o not in wm and o not in open(os.path.join(ROOT, "scripts", "images_webp.py"), encoding="utf-8").read(), left)
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
