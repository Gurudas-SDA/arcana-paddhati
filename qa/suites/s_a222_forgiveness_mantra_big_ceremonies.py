"""A222 — Satkirti msg 10179 (26.12.2026, balss), burtiski: «…апарадха-кшамапана-мантру включи всё-таки после маха-абхишеки и сапта-панчака».
Agrāk (S 9851, A207): ikdienā mantru lasa tikai vienreiz, vakarā, kad Dievības noliktas atpūsties; tas paliek spēkā.
Pārbaude data/book.json, book.ru.json, book.ru-iast.json:
  a) abhiseka-bathing: mantra nosaukta tieši vienreiz, pēc Dievību pavadīšanas uz pūdžari istabu;
  b) vyasa-puja-order: mantra vienreiz, tieši pēc Пушпанджали un tieši pirms «Арати, бхога…» (vieta — Lipikāras izvēle, S paziņota msg 10181);
  c) offering-maha-prasada un 16-pranama: mantras nav (ikdienas pūdža, A207).
usage: python s_a222_forgiveness_mantra_big_ceremonies.py [data mape]
"""
import json
import os
import re
import sys

DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
MANTRA = re.compile(r"⟦(?:aparādha-kṣamāpana-mantra|апарадха-кшамапана-мантру)⟧")
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


for fn, room, push, arati in (("book.json", "pujari room", "Puṣpāñjali.", "Ārati, bhoga"),
                              ("book.ru.json", "в комнату пуджари", "Пушпанджали.", "Арати, бхога"),
                              ("book.ru-iast.json", "в комнату пуджари", "Пушпанджали.", "Арати, бхога")):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    subs = {u["id"]: [str(b.get("content") or "") for b in u["content"]] for s in d["sections"] for u in s.get("subsections") or []}
    a = subs["abhiseka-bathing"]
    i = [k for k, t in enumerate(a) if MANTRA.search(t)]
    check(fn, "a Маха-абхишека: mantra vienreiz, pēc pavadīšanas uz pūdžari istabu", len(i) == 1 and room in a[i[0] - 1].lower(), (i, a[i[0] - 1] if i else ""))
    v = subs["vyasa-puja-order"]
    j = [k for k, t in enumerate(v) if MANTRA.search(t)]
    check(fn, "b Сапта-панчакам: mantra vienreiz, starp Пушпанджали un Арати", len(j) == 1 and v[j[0] - 1].startswith(push) and v[j[0] + 1].startswith(arati), j)
    for sid in ("offering-maha-prasada", "16-pranama"):
        check(fn, f"c {sid}: mantras nav", not any(MANTRA.search(t) for t in subs[sid]), "")
print(f"A222: {sum(res)}/{len(res)} PASS", flush=True)
sys.exit(0 if all(res) else 1)
