"""A231 — Satkirti msg 10645, 10646 (27.12.2026), burtiski:
«когда сказано „всем“, конечно, просится „вы“… Не „в Врадже“, а „во Врадже“ пишется»
Pieņemšana (RU un ru-iast; EN/citas valodas netiek mainītas):
  a) «Эпиграф» (upadesha-sara), CA 137: «пребывайте во Врадже… если вы не можете… вы всегда должны думать, что находитесь там… служите…
     когда вы начнёте… вы сможете следовать им»; vecā «ты»-forma nav;
  b) «Главное поклонение с шестнадцатью упачарами» (main-worship-sixteen-items), CA 4139: «если подносите благовония», «Если подносите дипу…
     а если подносите опахало», «Теперь вы должны думать так, теперь вы должны думать так», «всё, что вы видите… вашему благочестию»;
  c) «Заключение» (conclusion): «Теперь вы должны думать так…» и «всё, что вы видите… вашему благочестию»;
  d) «я подношу тебе, чтобы ты был счастлив» un «Ты — Бхагаван» (tajā pašā citātā) NEMAINĪTI;
  e) «в Враджа-мандале» / «в Врадж…» (с «в» + Врадж) visā RU grāmatā nav — «во Враджа-мандале»;
  f) avots scripts/moods/moods.json arī labots (nākamā būve vecos tekstus neatgriež).
usage: python s_a231_ty_vy.py            (DATA_DIR env = cita data mape, sarkanajam skrējienam uz origin/main datiem)
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else info}".rstrip(), flush=True)


def dump(book, sid):
    s = next(x for x in book["sections"] if x["id"] == sid)
    return json.dumps(s, ensure_ascii=False)


NEW = {
    "upadesha-sara": [
        "пребывайте во Врадже. Если вы не можете физически жить во Врадже",
        "хотя бы в сердце вы всегда должны думать, что находитесь там. И служите Радхе и Кришне",
        "Когда вы начнёте осознавать присутствие спутников, вы сможете следовать им.",
    ],
    "main-worship-sixteen-items": [
        "если подносите благовония",
        "Если подносите дипу",
        "а если подносите опахало",
        "Теперь вы должны думать так, теперь вы должны думать так",
        "всё, что вы видите, — успех и счастье — приходит благодаря вашему благочестию",
        "я подношу тебе, чтобы ты был счастлив",
        "Ты — Бхагаван",
    ],
    "conclusion": [
        "Теперь вы должны думать так, теперь вы должны думать так",
        "всё, что вы видите, — успех и счастье — приходит благодаря вашему благочестию",
    ],
}
OLD = [
    "пребывай в Врадже", "если ты не можешь физически", "ты всегда должен думать, что находишься там", "И служи Радхе и Кришне",
    "Когда ты начнёшь осознавать", "ты сможешь следовать им", "если подносишь", "Если подносишь", "Теперь ты должен думать так",
    "всё, что ты видишь", "твоему благочестию",
]

for fn in ("book.ru.json", "book.ru-iast.json"):
    b = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
    for sid, texts in NEW.items():
        d = dump(b, sid)
        for t in texts:
            check(fn, f"[{sid}] есть «{t[:50]}»", t in d)
        if sid != "main-worship-sixteen-items" or True:
            for o in OLD:
                if sid == "upadesha-sara" and o in ("если подносишь", "Если подносишь", "Теперь ты должен думать так", "всё, что ты видишь", "твоему благочестию"):
                    continue
                if sid == "conclusion" and o not in ("Теперь ты должен думать так", "всё, что ты видишь", "твоему благочестию"):
                    continue
                check(fn, f"[{sid}] нет старого «{o}»", o not in d)
    allt = json.dumps(b, ensure_ascii=False)
    bad = [m.group(0) for m in re.finditer(r"(?<![а-яА-ЯёЁ])[вВ] Врадж\w*", allt)]
    check(fn, "e нет «в Врадж…» (должно «во Врадж…»)", not bad, bad[:5])
    check(fn, "e есть «оставайтесь во Враджа-мандале» и «секунды во Враджа-мандале»",
          "оставайтесь во Враджа-мандале" in allt and "секунды во Враджа-мандале" in allt)

moods = open(os.path.join(ROOT, "scripts", "moods", "moods.json"), encoding="utf-8").read()
bad = [o for o in ("пребывай в Врадже", "если подносишь", "Если подносишь", "Теперь ты должен думать так", "всё, что ты видишь", "в Враджа-мандале")
       if o in moods]
check("moods.json", "f avots без старых «ты»/«в Врадж» форм", not bad, bad)
ch = open(os.path.join(ROOT, "scripts", "chapters", "ch99_conclusion", "chapter_ru.md"), encoding="utf-8").read()
check("ch99_conclusion/chapter_ru.md", "f avots «вы»", "Теперь вы должны думать так" in ch and "Теперь ты должен думать так" not in ch
      and "всё, что вы видите" in ch and "всё, что ты видишь" not in ch)

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
