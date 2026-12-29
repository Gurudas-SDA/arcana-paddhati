"""A258 — Satkirti msg 11276 (balss, 29.12.2026), burtiski: «Там, где мы предлагаем бхогу: „Окропите подношение несколькими каплями воды из маленькой раковины…“
Но это делается через брахманский шнур: шнур наматывается на большой палец, и берётся эта раковина. … можно окропить маленькой раковиной, а можно зачерпнуть ложечкой воду из панча-патры
и вместо шанкхи использовать эту ложечку. … Брахманы-мужчины наматывают шнур на большой палец, берут шанкху или ложечку и таким образом окропляют.»
msg 11281: «Четвёртое, „Моё предложение“, подходит, пиши. Как ты правильно написал: „мужчины, у которых есть брахманский шнур“. … никто не знает, что со шнуром нужно это делать. Это тонкий момент.
Гурудев сам лично это делает, и поэтому мы повторяем.»
Pieņemšana: 7.5 «Предложение бхоги Божествам» (bhoga-procedure) — vienā blokā: vīrieši ar brāhmaṇa vītni to uztin labās rokas īkšķim; maza čaula (śaṅkha) ar ūdeni vai karotīte no pañca-pātra; dažas lāses;
«Окропляя, очень тихо произнесите:» (ru, ru-iast; en — tas pats angliski).
# tehniskais slieksnis Lipikāra, nav S noteikums: bloks atrasts pēc teksta «устраняют недостатки» / «remove any flaws».
usage: python s_a258_sprinkle_thread.py   (DATA_DIR env = cita data mape)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []

RU = ("Мужчины, у которых есть брахманский шнур, наматывают его на большой палец правой руки. Возьмите маленькую раковину (⟦шанкху⟧) с водой "
      "или зачерпните ложечкой воду из ⟦панча-патры⟧ и окропите подношение несколькими каплями: они устраняют недостатки, допущенные при приготовлении. "
      "Окропляя, очень тихо произнесите:")
EN = ("Men who wear a brāhmaṇa thread wrap it around the thumb of the right hand. Take a small conch (⟦śaṅkha⟧) with water, or scoop water from the ⟦pañca-pātra⟧ "
      "with a small spoon, and sprinkle the offering with a few drops: they remove any flaws that arose during preparation. While sprinkling, very softly chant:")


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:300]}".rstrip(), flush=True)


for fn, want in (("book.ru.json", RU), ("book.ru-iast.json", RU), ("book.json", EN)):
    d = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    ch = [s for s in d["sections"] if s["id"] == "offering-bhoga"][0]
    sub = [s for s in ch["subsections"] if s["id"] == "bhoga-procedure"][0]
    bl = [b["content"] for b in sub["content"] if isinstance(b.get("content"), str) and ("устраняют недостатки" in b["content"] or "remove any flaws" in b["content"])]
    check(fn, "7.5 apslacināšanas bloks ir viens", len(bl) == 1, bl)
    check(fn, "7.5 apslacināšanas bloks = S/Lipikāras galīgais teksts (vītne, śaṅkha/karotīte, lāses)", bl == [want], bl)
    check(fn, "7.5 nav vecā «или из панча-патры» / «or from the pañca-pātra»", not any(("или из ⟦панча-патры⟧" in t or "or from the ⟦pañca-pātra⟧" in t) for t in bl), bl)
print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
