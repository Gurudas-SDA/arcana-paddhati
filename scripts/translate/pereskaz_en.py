"""A306 + A307 (Satkirti msg 12544/12568/12574): English version of the retelling «Настроение Гурудева» (data/pereskaz.ru.json) -> data/pereskaz.en.json.

Model: AnyModel `cx/gpt-6.1-sol` (Gurudas 03.10.2026; alternative `cx/gpt-6-sol`) - nothing else; if it does not answer the script stops and says so.
The model gets the Russian retelling (the source, verbatim) AND Gurudev's English quotes of the same chapter (data/book.json), so the terms,
IAST spelling and the way Gurudev puts it agree with his own words, and a sample of the chapter's English text for the book's style.
Nothing is added to the retelling. Key: ~/.config/anymodel.ini [anymodel] (never printed).

    python scripts/translate/pereskaz_en.py [--model cx/gpt-6.1-sol] [--sections offering-bhoga maha-abhiseka]
"""
import argparse
import configparser
import json
import os
import re
import sys
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
URL = "https://anymodel.org/v1/chat/completions"
KEY_FILE = "/home/satkirti/.config/anymodel.ini"
ALLOWED = ("cx/gpt-6.1-sol", "cx/gpt-6-sol")


def key():
    c = configparser.ConfigParser()
    c.read(KEY_FILE, encoding="utf-8")
    return c["anymodel"]["api_key"].strip()


def chapter_text(sec, limit=3500):
    """Sample of the chapter's own English text (text / instruction blocks of the subsections) for the book's style."""
    out = []
    for sub in sec.get("subsections", []):
        for b in sub.get("content", []):
            if b.get("type") in ("text", "instruction") and b.get("content"):
                out.append(b["content"])
    return "\n".join(out)[:limit]


def prompt(sid, ru_paras, quotes, sample):
    q = "\n\n".join(f"[Quote {i + 1}]\n{x}" for i, x in enumerate(quotes))
    ru = json.dumps(ru_paras, ensure_ascii=False, indent=1)
    return f"""You translate, from Russian into English, the short literary retelling «Gurudev's mood» that opens a chapter of "Arcana Paddhati — The Process of Deity Worship" (Chaitanya Academy). It retells, in the third person, what Gurudev (Śrī Prem Prayojan Prabhu) says in the quotes below.

TASK: translate the Russian paragraphs into natural, plain, devotional English, in the style of the book (see the sample of the book's English text). Keep every paragraph, in the same order, with the same meaning - nothing added, nothing left out, no commentary.
TERMS: where Gurudev's English quotes below use a word or name (bhoga, pūjārī, Gurudeva, Mahāprabhu, Gaurāṅga, Rādhā-Kṛṣṇa, kuñja, sakhī, mañjarī, manasī-sevā, abhiṣeka, pañcāmṛta, lālanecchā, Janmāṣṭamī ...), use exactly his spelling (IAST with diacritics for Sanskrit; names as he writes them). Sanskrit terms spelled in Cyrillic in the Russian text must come out in IAST. Do not put Gurudev's sentences in quotation marks; this is a retelling.
OUTPUT: ONLY a JSON object {{"paragraphs": ["...", ...]}} with exactly {len(ru_paras)} strings.

CHAPTER: {sid}

RUSSIAN RETELLING:
{ru}

GURUDEV'S ENGLISH QUOTES OF THIS CHAPTER (terminology and spelling source):
{q}

SAMPLE OF THE BOOK'S ENGLISH TEXT OF THIS CHAPTER (style):
{sample}
"""


def ask(model, text):
    body = {"model": model, "messages": [{"role": "user", "content": text}], "max_tokens": 8000, "temperature": 0.2,
            "response_format": {"type": "json_object"}}
    k = key()
    for attempt in range(3):
        try:
            r = requests.post(URL, headers={"Authorization": "Bearer " + k}, json=body, timeout=600)
            if r.status_code == 400 and "response_format" in r.text:
                body.pop("response_format", None)
                continue
            if r.status_code != 200:
                raise RuntimeError("HTTP %s: %s" % (r.status_code, r.text[:200].replace(k, "***")))
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:  # noqa: BLE001
            print("call error (%d): %s" % (attempt + 1, str(e).replace(k, "***")[:250]), flush=True)
            time.sleep(10 * (attempt + 1))
    sys.exit("AnyModel %s did not answer (3 attempts) - stopped, no other model is used" % model)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=ALLOWED[0], choices=ALLOWED)
    ap.add_argument("--sections", nargs="*", default=["offering-bhoga", "maha-abhiseka"])
    a = ap.parse_args()
    ru = json.load(open(os.path.join(REPO, "data", "pereskaz.ru.json"), encoding="utf-8"))["sections"]
    en = json.load(open(os.path.join(REPO, "data", "book.json"), encoding="utf-8"))
    out_path = os.path.join(REPO, "data", "pereskaz.en.json")
    res = json.load(open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {"lang": "en", "note": "", "sections": {}}
    for sid in a.sections:
        sec = next(s for s in en["sections"] if s["id"] == sid)
        first = sec["content"][0]
        quotes = [first["quote"]] + [m["quote"] for m in first.get("more", [])]
        paras = ru[sid]["paragraphs"]
        txt = ask(a.model, prompt(sid, paras, quotes, chapter_text(sec)))
        d = json.loads(re.sub(r"^```(?:json)?|```$", "", txt.strip()))
        got = d["paragraphs"]
        assert len(got) == len(paras) and all(isinstance(x, str) and x.strip() for x in got), "paragraph count/shape mismatch"
        res["sections"][sid] = {"label": "Gurudev's mood", "paragraphs": [x.strip() for x in got], "model": a.model}
        print("%s: %d paragraphs by %s" % (sid, len(got), a.model), flush=True)
    res["lang"] = "en"
    res["note"] = ("A306 + A307: English retelling «Gurudev's mood» of the chapter-start window in the APP (lib/content.ts retellFor). "
                   "Translated from data/pereskaz.ru.json by scripts/translate/pereskaz_en.py (AnyModel, model per section in `model`). Print does not read it.")
    json.dump(res, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(out_path, "a", encoding="utf-8").write("\n")


if __name__ == "__main__":
    main()
