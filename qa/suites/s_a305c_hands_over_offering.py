"""A305c — Satkirti msg 12499 + 12503 (31.12.2026; scripts/state/tr-12499.txt, tr-12503.txt): Rasamritas zīmējums «Пуджари держит правую руку над подношением» —
«…и вот этот рисунок, он отражает это действие: держите правую руку над подношением. Вот надо как-то туда всунуть, как ты делал красиво, ты рисунки вставлял… пришли мне ПДФ»;
«Хорошо. Только там не пиши: «Правая рука подношения сверху левой». Ты просто напиши, что читаем Гопала-мантру восемь раз. Или произносим Гопала-мантру восемь раз.»
7. nodaļa, 7.5 «bhoga-procedure»: TŪLĪT aiz instrukcijas «Держите правую руку над подношением, закрыв её сверху левой ладонью…» — `image-row` ar VIENU attēlu
`bhoga/gesture-7-hands-over-bhoga.jpg` (1448×1086; masters + public + webp), paraksts RU «повторите ⟦гопала-мантру⟧ восемь раз» / EN «chant the ⟦gopāla-mantra⟧ eight times»;
alt RU «Пуджари держит руки над подношением» / EN «The pūjārī holds his hands over the offering». Pašas instrukcijas teksts nemainīts (soļu skaits 42 — s_a95).
Izskats: drukā ~78 mm plats centrā, instrukcija un attēls nešķiras pa lapām; lietotnē viens attēls ne platāks par ~22 rem.
usage: python s_a305c_hands_over_offering.py [data mape]
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data")
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


SRC = "bhoga/gesture-7-hands-over-bhoga-v2.jpg"   # A328 (S msg 13022): pabeigtais zīmējums, jauns nosaukums (kešs)
W = {
    "book.ru-iast.json": ("Держите правую руку над подношением", "повторите ⟦гопала-мантру⟧ восемь раз", "Пуджари держит руки над подношением"),
    "book.ru.json": ("Держите правую руку над подношением", "повторите ⟦гопала-мантру⟧ восемь раз", "Пуджари держит руки над подношением"),
    "book.json": ("Hold your right hand over the offering", "chant the ⟦gopāla-mantra⟧ eight times", "The pūjārī holds his hands over the offering"),
}
for fn, (pre, cap, alt) in W.items():
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    sec = [s for s in d["sections"] if s["id"] == "offering-bhoga"][0]
    c = [u for u in sec["subsections"] if u["id"] == "bhoga-procedure"][0]["content"]
    i = next((k for k, b in enumerate(c) if b["type"] == "instruction" and b["content"].startswith(pre)), -1)
    nxt = c[i + 1] if 0 <= i < len(c) - 1 else {}
    ims = nxt.get("images", []) if nxt.get("type") == "image-row" else []
    check(fn, "1 tūlīt aiz instrukcijas «" + pre + "…» — image-row ar vienu attēlu", len(ims) == 1 and ims[0]["src"] == SRC, nxt)
    im = ims[0] if ims else {}
    check(fn, "2 paraksts burtiski (S msg 12503)", im.get("caption") == cap, im.get("caption"))
    check(fn, "3 alt burtiski", im.get("alt") == alt, im.get("alt"))
    check(fn, "4 width/height 1448×1086", (im.get("width"), im.get("height")) == (1448, 1086), (im.get("width"), im.get("height")))
    check(fn, "5 instrukcija nemainīta («…закрыв её сверху левой ладонью» / «covering it from above with your left palm»)", ("сверху левой ладонью" in c[i]["content"]) or ("above with your left palm" in c[i]["content"]), c[i]["content"][:120])
    check(fn, "6 paraksts bez «Правая рука подношения сверху левой» (S msg 12503)", "сверху левой" not in cap and "Правая рука подношения" not in cap, cap)
for rel in ("masters/media/" + SRC, "public/media/" + SRC):
    check("faili", "7 " + rel + " eksistē", os.path.isfile(os.path.join(ROOT, rel)), rel)
wm = json.load(open(os.path.join(ROOT, "lib", "webp-images.json"), encoding="utf-8"))
wp = wm.get(SRC)
check("webp", "8 lib/webp-images.json: attēlam ir webp, fails eksistē", bool(wp) and os.path.isfile(os.path.join(ROOT, "public", "media", wp or "x")), wp)
bf = open(os.path.join(ROOT, "scripts", "formats", "build_formats.py"), encoding="utf-8").read()
check("build_formats.py", "9 druka/EPUB: viens attēls ~78 mm centrā; instrukcija un attēls nešķiras", ".imr.n1 .imr-i { width: 78mm; }" in bf and ".instr:has(+ .imr) { break-after: avoid; page-break-after: avoid; }" in bf, "")
check("build_formats.py", "9b druka: instrukcija pirms attēla netiek pārrauta starp lapām", ".instr:has(+ .imr) { break-inside: avoid; page-break-inside: avoid; }" in bf, "")
css = open(os.path.join(ROOT, "app", "globals.css"), encoding="utf-8").read()
tsx = open(os.path.join(ROOT, "components", "SectionContent.tsx"), encoding="utf-8").read()
check("lietotne", "10 viens attēls: klase image-row-1 un max-width 22rem", "image-row-1" in tsx and re.search(r"\.image-row\.image-row-1\s*\{[^}]*max-width:\s*22rem", css) is not None, "")
print(f"{sum(res)}/{len(res)} passed")
sys.exit(0 if res and all(res) else 1)
