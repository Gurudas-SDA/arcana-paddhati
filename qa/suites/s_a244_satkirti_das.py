#!/usr/bin/env python3
"""A244 Satkirti msg 10941 (28.12.2026), burtiski: «Везде исправь на Саткирти дас. Везде не пиши Саткирти прабху. Это просто
вайшнавский этикет… Везде в книге, если такое где-то есть упоминание моего имени, — Саткирти дас».

a) nevienā lasītājam redzamā tekstā (data/book*.json visās valodās, public/ bez CA transkriptiem, lib/, components/, app/,
   scripts/formats) un ģeneratoru avotos (scripts/moods/moods.json, qa/suites/s_a212_orig.json) vārds Satkirti nav kopā ar
   prabhu/прабху/прабгу (jebkurš locījums, abos secībā);
b) avotu rindās «note» (ieraksta autors) ir «das» forma pie katras valodas."""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
NAME = r"(?:sat-?k[iīí]+rt[a-zāīū]*|саткирт[а-я]*|саткірт[а-яіїє]*)"
PR = r"(?:prabh?u[a-z]*|прабх?у[а-я]*|прабг[а-я]*|прабу[а-я]*)"
SEP = r"[\s,.;:«»\"'’()\-]{0,6}"
RX = re.compile(r"(?i)" + NAME + SEP + PR + r"\b|\b" + PR + SEP + NAME)
SKIP = {".git", "node_modules", "out", ".next", "__pycache__", "transcripts", "evidence"}
SCAN = ["data", "public", "lib", "components", "app", "scripts/formats", "scripts/moods/moods.json", "qa/suites/s_a212_orig.json"]
DAS = {"ru": "Саткирти даса", "ru-iast": "Саткирти даса", "uk": "Саткірті даса", "lv": "Satkīrti dāsa"}
results = []


def check(name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {'' if ok else info}")


def files():
    for rel in SCAN:
        p = REPO / rel
        if p.is_file():
            yield p
            continue
        for q in sorted(p.rglob("*")):
            if q.is_file() and not (set(q.relative_to(REPO).parts) & SKIP) and q.suffix in (".json", ".ts", ".tsx", ".py", ".css", ".html", ".md", ".js"):
                yield q


bad = []
for f in files():
    try:
        t = f.read_text(encoding="utf-8")
    except Exception:
        continue
    for m in RX.finditer(t):
        if re.search(r"(?i)prabhupad|прабхупад", m.group(0)):
            continue
        bad.append((str(f.relative_to(REPO)), m.group(0)))
check(f"a nevienā lasītājam redzamā vietā «Satkirti prabhu» ({len(bad)} trāpījumi)", not bad, sorted(set(bad))[:6])

for f in sorted((REPO / "data").glob("book*.json")):
    lang = "en" if f.name == "book.json" else f.name[5:-5]
    notes = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "note" and isinstance(v, str) and re.search("(?i)" + NAME, v):
                    notes.append(v)
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(json.loads(f.read_text(encoding="utf-8")))
    want = re.compile("(?i)" + NAME + r"\s+(?:dāsa|даса)\b")
    nok = sum(1 for n in notes if want.search(n))
    check(f"b {lang}: avotu piezīmes ar Satkirti ir «das» formā ({nok}/{len(notes)})", notes and nok == len(notes), notes[:1])
print(f"{sum(results)}/{len(results)} PASS")
sys.exit(0 if all(results) else 1)
