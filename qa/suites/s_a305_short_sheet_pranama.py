"""A305 — Satkirti msg 12476 (31.12.2026; scripts/state/tr-12476.txt): «Да, вот это короткие вещи: подготовка, после манаса-сева ещё то есть действие пранам, поклон пранам, этот пранам.»
7.11 «Памятка пуджари — короткая» (pujari-sheet-short), bloks «Подготовка»: pēc mānasa-snāna pievienots praṇāma:
«⟦ācamana⟧ · ⟦mānasa-snāna⟧ · ⟦praṇāma⟧ · закрыть занавес · ⟦puṣpa-śuddhi-mantra⟧» (ru — kirilicā «пранама», kā «ачамана»); 7.10 — atsevišķa darbība «Совершить поклон» (A305b, S msg 12481).
usage: python s_a305_short_sheet_pranama.py [data mape]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "data")
res = []


def check(where, name, ok, info=""):
    res.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


WANT = {
    "book.ru-iast.json": "⟦ācamana⟧ · ⟦mānasa-snāna⟧ · ⟦praṇāma⟧ · закрыть занавес · ⟦puṣpa-śuddhi-mantra⟧",
    "book.ru.json": "⟦ачамана⟧ · ⟦манаса-снана⟧ · ⟦пранама⟧ · закрыть занавес · ⟦пушпа-шуддхи-мантра⟧",
    "book.json": "⟦ācamana⟧ · ⟦mānasa-snāna⟧ · ⟦praṇāma⟧ · close the curtain · ⟦puṣpa-śuddhi-mantra⟧",
}
for fn, want in WANT.items():
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    sec = [s for s in d["sections"] if s["id"] == "offering-bhoga"][0]
    subs = {u["id"]: u for u in sec["subsections"]}
    short = [b for b in subs["pujari-sheet-short"]["content"] if b.get("type") == "checklist"][0]
    check(fn, "1 7.11 «Подготовка»: praṇāma aiz mānasa-snāna (S msg 12476)", short["content"] == want, short["content"])
    full = json.dumps(subs["pujari-sheet"], ensure_ascii=False)
    check(fn, "2 pilnajā kartītē 7.10 nav «⟦praṇāma⟧» īsās kartītes formā (A305b — atsevišķa darbība, skat. 3)", "mānasa-snāna⟧ · ⟦praṇāma" not in full and "манаса-снана⟧ · ⟦пранама" not in full, "")
    # A305b — S msg 12481 («Давай с длинной, полной, там тоже нужно дописать пранам»): 7.10 «Подготовка» — starp mantru (śrī viṣṇu ×3) un «Закрыть занавес» atsevišķa darbība «Совершить поклон»; «(вне алтаря)» — A321, S msg 12860
    pre = [b for b in subs["pujari-sheet"]["content"] if b.get("type") == "checklist"][0]["content"]
    act, nxt = ("Offer obeisances (outside the altar)", "Close the curtain") if fn == "book.json" else ("Совершить поклон (вне алтаря)", "Закрыть занавес")
    check(fn, "3 7.10 «Подготовка»: «" + act + "» pēc mantras, pirms «" + nxt + "» (atstarpe kā citām darbībām)", ("⟧\n\n" + act + "\n\n" + nxt + "\n\n⟦") in pre and pre.count(act) == 1, pre)
print(f"{sum(res)}/{len(res)} passed")
sys.exit(0 if res and all(res) else 1)
