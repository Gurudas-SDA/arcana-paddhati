# -*- coding: utf-8 -*-
"""Install the "Mood — Gurudev" blocks into every data/book*.json.

scripts/moods/moods.json holds one entry per target (sub)section:
  {"target": "<section or subsection id>", "quote": "<EN, Gurudev's own words, verbatim>",
   "translations": {"ru": "...", "ru-iast": "...", "lv": "...", ...},
   "machine": ["lv", "de", ...], "source": {title, date, nr, timecode, transcript_url, audio_url, [note], [i18n]},
   "more": [{"candidate", "label", "quote", "translation": {lang: text}, "machine": [langs], "source"}, ...]}
`more` = the other candidate quotes for that block (the app shows them all after the chosen one in the overlay; best first; print/Kindle
show them only in the appendix, scripts/formats/build_formats.py).
A `more` entry may carry `verse: {sanskrit, ref: {lang: text}, translation: {lang: text}}` (A203, S 9792) — the prayer Gurudev
speaks about, shown under his words, set apart from them (written to the book as {sanskrit, translation, ref}).
A206 part 2 (S 9833): `verse` may also be a LIST of such verses (a quote that rests on several verses; each with its own `place`).
A206 (S 9833): the same `verse` may stand on the MAIN entry (the verse Gurudev recites before the quoted words) with
`"place": "before"` (shown above his words; print/EPUB too); without `place` it is shown under them. If the verse has no translation
into a language yet, the main quote is still written (without the verse) — the block must not disappear.
A95 (S msg 10431, 26.12.2026): an entry may carry `"relocate": {"when": "<node id>", "target": "<node id>"}` — in a language whose book HAS
the node `when` the quote goes to `relocate.target`, otherwise to `target` (the chapter «Порядок предложения бхоги» has new subsections in
en/ru/ru-iast only; the other languages keep the old ones). Several entries that resolve to the same node form ONE block in moods.json
order: the first entry is the block's main quote, the others (entries WITHOUT `more`) follow as its «more» quotes.
A95q (S msg 10651, 27.12.2026): an entry may carry `"skip_when": "<node id>"` — in a language whose book HAS that node the quote is left out (not shown anywhere).
The block is put at the start of the target's content in ALL language files:
  {"type": "mood", "quote", "translation", ["translation_note": "machine"], "source",
   ["more": [{"quote", "translation", ["translation_note": "machine"], "source"}, ...]]}
Source: `note` (e.g. a private recording without links) is shown after the source line; `i18n: {lang: {title, note}}`
overrides those fields for that language (and sets source.lang). English: translation "". Idempotent: existing mood blocks are removed first.
Re-run after scripts/translate/tr.py rebuilds a book.<lang>.json.
Choices and alternatives: Отчёты/_исходники/2026-10-02_resheniya-citaty.md (Satkirti folder).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data")
LANGS = ["en", "ru", "ru-iast", "lv", "de", "fr", "es", "it", "uk", "hu", "pt", "lt"]


def fname(lang):
    return os.path.join(DATA, "book.json" if lang == "en" else "book.%s.json" % lang)


def nodes(book):
    for s in book["sections"]:
        yield s
        for sub in s.get("subsections") or []:
            yield sub


def src_for(src, lang):
    """The source of a quote for one language: `i18n.<lang>` (e.g. a Russian title/note) overrides the
    English fields and then `lang` is set (the source line's language); `i18n` itself is not written."""
    out = {k: v for k, v in src.items() if k != "i18n"}
    loc = (src.get("i18n") or {}).get(lang)
    if loc:
        out.update(loc)
        out["lang"] = "ru" if lang.startswith("ru") else lang
    return out


def verse_for(v, lang):
    """The verse(s) of a quote for one language: {sanskrit, translation, ref[, place]} (a list of them if `v` is a list)."""
    if isinstance(v, list):
        return [verse_for(x, lang) for x in v]
    out = {"sanskrit": v["sanskrit"], "translation": v["translation"][lang], "ref": v["ref"].get(lang) or v["ref"]["en"]}
    if v.get("place"):
        out["place"] = v["place"]
    return out


def has_verse(v, lang):
    """True if every verse of `v` (one or a list) has a translation into `lang`."""
    return all(lang in x["translation"] for x in (v if isinstance(v, list) else [v]))


def main():
    moods = json.load(open(os.path.join(HERE, "moods.json"), encoding="utf-8"))
    for lang in LANGS:
        p = fname(lang)
        raw = open(p, encoding="utf-8", newline="").read()
        book = json.loads(raw)
        by_id = {n["id"]: n for n in nodes(book)}
        for n in by_id.values():
            n["content"] = [b for b in n["content"] if b.get("type") != "mood"]
        n_more = 0
        groups = {}   # node id -> [moods.json entries that are shown there in this language], moods.json order
        for m in moods:
            tgt = m["target"]
            if m.get("skip_when") and m["skip_when"] in by_id:
                # A95q (S msg 10651): in a language whose book HAS the node `skip_when` (new «Порядок предложения бхоги» structure) the quote is not shown.
                continue
            rel = m.get("relocate")
            if rel and rel["when"] in by_id:
                tgt = rel["target"]
            if tgt not in by_id:
                # A section not yet translated into this language (the app shows the English one, with its mood).
                continue
            if lang != "en" and lang not in m["translations"]:
                # New quotes are written in RU + EN by day; the other languages get their (machine) translation
                # at the night release — until then that language shows no mood block here (no KeyError, no English).
                print("%s: %s — no translation yet, mood block left out" % (lang, tgt))
                continue
            groups.setdefault(tgt, []).append(m)
        for tgt, entries in groups.items():
            m = entries[0]
            node = by_id[tgt]
            block = {"type": "mood", "quote": m["quote"],
                     "translation": "" if lang == "en" else m["translations"][lang]}
            if lang != "en" and lang in m.get("machine", []):
                block["translation_note"] = "machine"
            block["source"] = src_for(m["source"], lang)
            if m.get("verse") and has_verse(m["verse"], lang):   # A206 (S 9833): verse of the main quote
                block["verse"] = verse_for(m["verse"], lang)
            more = []
            for a in list(m.get("more", [])) + [dict(e, translation=e["translations"] if "translations" in e else None) for e in entries[1:]]:
                # an entry merged into this block (A95) has no `more` of its own
                assert not a.get("more"), "merged mood entry must not have its own `more`: " + str(a.get("candidate"))
                if lang != "en" and lang not in a["translation"]:
                    continue
                alt = {"quote": a["quote"], "translation": "" if lang == "en" else a["translation"][lang]}
                if lang != "en" and lang in a.get("machine", []):
                    alt["translation_note"] = "machine"
                alt["source"] = src_for(a["source"], lang)
                v = a.get("verse")
                if v:
                    # A203 (S 9792): a prayer (Sanskrit + translation, no word-by-word) under the quote.
                    if not has_verse(v, lang):
                        # A206 part 2 (S 9833): a language without the verse translation (the retired ones) keeps the quote, without the verse
                        # (as the main quote; before, the whole quote waited) — the quote must not disappear because of its verse.
                        more.append(alt)
                        continue
                    alt["verse"] = verse_for(v, lang)
                more.append(alt)
            if more:
                block["more"] = more
                n_more += len(more)
            node["content"].insert(0, block)
        nl = "\n" if raw.endswith("\n") else ""
        open(p, "w", encoding="utf-8", newline="").write(json.dumps(book, ensure_ascii=False, indent=2) + nl)
        print("%s: %d mood blocks, %d more quotes" % (lang, len(groups), n_more))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
