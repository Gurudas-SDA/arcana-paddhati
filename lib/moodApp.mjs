// A306 + A307 (Satkirti msg 12544, 12568, 12574, 31.12.2026): how Gurudev's quotes are shown in the APP.
//
//   «в начале главы должно быть всегда настроение Гурудева, то есть литературный пересказ. А вот это окошко уже, цитата Гурудева,
//    она должна автоматически переходить на какую-то подглаву» (12568); «цитаты в подглаве по смыслу… Всё, полностью согласен» (12574).
//
// The book data (data/book*.json) is NOT changed — print, EPUB and scripts/moods use it as it is. The app reads it through
// applyMoodApp(): ONE map (MOOD_MAP: chapter → for each quote of the chapter-start window, the subsection it moves to) used by the
// page rendering (lib/content.ts getSection), the search index (scripts/build-search-index.mjs) and the highlights
// (components/Highlights.tsx, moodTarget). Plain ES module, no node imports — the browser may import it too.

/** Target "end": the quotes go to the END of the chapter (after all its text) — for a chapter without subsections («Эпиграф», «Молитвы о прощении…»). */
export const END = "end";

/** chapter id → for each quote of its chapter-start window (in the data order): the id of the subsection it moves to, or END.
 *  ANY chapter may be added here (the number of entries = the number of its chapter-start quotes). A chapter NOT in the map keeps its
 *  chapter-start quote window as it is (only renamed «Цитаты Гурудева»). The retelling window is independent of the map: it appears
 *  at the start of every chapter that has an entry in data/pereskaz.<lang>.json. */
export const MOOD_MAP = {
  // 7 «Предложение бхоги» (S 12574): 1 → 7.4, 2 and 3 → 7.5, 4 → 7.7
  "offering-bhoga": ["guru-ceremony", "bhoga-procedure", "bhoga-procedure", "maha-prasad-distribution"],
  // 9 «Маха-абхишека»: all four → 9.3
  "maha-abhiseka": ["abhiseka-bathing", "abhiseka-bathing", "abhiseka-bathing", "abhiseka-bathing"],
  // A308 (S 12592): the other chapters whose quotes stood at the chapter start
  "upadesha-sara": [END, END, END, END, END],
  "vigraha-tattva": ["vigraha-not-idol"],
  "arcana-procedure": ["1-asana", "1-asana"],
  "arcana-sri-guru": ["guru-varga-obeisances", "guru-meditation", "guru-arcana-procedure", "guru-meditation"],
  "worship-sixteen-articles": ["bahya-puja", "bahya-puja", "bahya-puja"],
  "mantras-honouring-caranamrita": ["general-caranamrita", "general-caranamrita", "general-caranamrita", "radha-krsna-caranamrita"],
  "prayers-forgiveness": [END, END, END, END, END, END, END, END, END, END, END],
  "major-festivals": ["janmastami-nandotsava", "janmastami-nandotsava"],
};

/** `data-mood-sub` of the window that holds the retelling (the chapter-start «Настроение Гурудева»). */
export const RETELL_WINDOW = "retell";

/**
 * Where quote `idx` of the OLD chapter-start window of `sectionId` is now: its subsection and its number (0-based) in that
 * subsection's window (the moved quotes come first, in their old order). null = the chapter is not in the map.
 * @param {string} sectionId
 * @param {number} idx
 * @returns {{ sub: string, idx: number } | null}
 */
export function moodTarget(sectionId, idx) {
  const map = MOOD_MAP[sectionId];
  if (!map || !Number.isInteger(idx) || idx < 0 || idx >= map.length) return null;
  return { sub: map[idx], idx: map.slice(0, idx).filter((s) => s === map[idx]).length };   // END → sub "end" (the window's data-mood-sub)
}

/** The names of the window with the quotes in the book's own text: «см. «Настроение Гурудева»» points to the QUOTES (lecture numbers), and
 *  in the app that window is now «Цитаты Гурудева» (S 12544). Print and EPUB keep the old name and read the data as it is. */
const QUOTES_NAMES = [
  [/«Настроение Гурудева»/g, "«Цитаты Гурудева»"],
  [/«Настроении Гурудева»/g, "«Цитатах Гурудева»"],
  [/Gurudev['’]s Mood/g, "Gurudev’s quotes"],
];

/** Blocks as the APP shows them: the window's name replaced in their text (quotes and verses are not touched); a verse with `appSplit` as two verses. */
function renameRefs(blocks) {
  return (blocks ?? []).flatMap((b) => {
    if (b.type === "verse" && b.appSplit) return splitVerse(b);
    if (b.type === "mood" || b.type === "verse" || typeof b.content !== "string") return [b];
    const content = QUOTES_NAMES.reduce((s, [re, to]) => s.replace(re, to), b.content);
    return [content === b.content ? b : { ...b, content }];
  });
}

/**
 * A316 (Satkirti msg 12823, 01.01.2027): «В приложении раздели: отдельно шлоки, отдельно пословный перевод и литературный перевод… для приложения очень
 * важно учить шлоки. В печатном варианте так не делай, оставь как есть, двойная.» A double verse (two stanzas separated by an empty line) that has
 * `appSplit` {wbw, translation} = the start of the 2nd part's text, becomes TWO verse blocks: stanza 1 + its part of the word-by-word and the translation,
 * stanza 2 + the rest. The words are not changed, only cut (the «; » between the word-by-word parts is the separator). Not split when a part does not
 * fit (an anchor not found / empty stanza) — the block stays as it is. Print and EPUB read the data as it is (they ignore `appSplit`).
 */
export function splitVerse(b) {
  const { appSplit: at, ...verse } = b;
  const stanzas = (verse.sanskrit ?? "").split("\n\n");
  const cut = (text, start, sep) => {
    const i = typeof text === "string" && start ? text.indexOf(start) : -1;
    return i > 0 ? [text.slice(0, i).replace(/[;\s]+$/, ""), text.slice(i).trim()] : null;
  };
  const wbw = cut(verse.wbw, at.wbw);
  const tr = cut(verse.translation, at.translation);
  if (stanzas.length !== 2 || !stanzas[0].trim() || !stanzas[1].trim() || !wbw || !tr) return [verse];
  return [0, 1].map((k) => ({ ...verse, sanskrit: stanzas[k].trim(), wbw: wbw[k], translation: tr[k] }));
}

/** A "mood" item as one quote (type / more dropped). */
function asQuote(item) {
  const { type: _type, more: _more, retell: _retell, ...q } = item;
  return q;
}

/**
 * The section as the APP shows it: the chapter-start quote window is replaced by the retelling window («Настроение Гурудева»,
 * `retell` = its paragraphs; none → no window) and its quotes are put at the start of the subsection's window they belong to
 * (before the quotes that were already there; a subsection without a window gets one). Not in the map, or the data does not fit
 * the map → the section is returned unchanged.
 * @param {any} raw
 * @param {string[] | undefined} retell
 * @param {string[] | undefined} [map] the chapter's map entry (default: MOOD_MAP; a parameter only so that the QA can try any chapter shape)
 */
export function applyMoodApp(raw, retell, map = MOOD_MAP[raw.id]) {
  const section = { ...raw, content: renameRefs(raw.content) };
  if (raw.subsections) section.subsections = raw.subsections.map((s) => ({ ...s, content: renameRefs(s.content) }));
  const head = retell && retell.length ? [{ type: "mood", quote: "", retell }] : [];
  const first = (section.content ?? [])[0];
  const fits = map && first && first.type === "mood" && 1 + (first.more ?? []).length === map.length
    && map.every((id) => id === END || (section.subsections ?? []).some((s) => s.id === id));
  if (!fits) return head.length ? { ...section, content: [...head, ...(section.content ?? [])] } : section;
  const quotes = [asQuote(first), ...(first.more ?? [])];
  const merge = (moved, own) => {
    const had = own && own.type === "mood" ? [asQuote(own), ...(own.more ?? [])] : [];
    const all = [...moved, ...had];
    return { had: had.length > 0, item: { type: "mood", ...all[0], more: all.slice(1) } };
  };
  const subs = section.subsections ?? [];
  const subsections = subs.map((sub) => {
    const moved = quotes.filter((_, i) => map[i] === sub.id);
    if (!moved.length) return sub;
    const m = merge(moved, sub.content?.[0]);
    return { ...sub, content: [m.item, ...(m.had ? sub.content.slice(1) : sub.content)] };
  });
  let content = section.content.slice(1);
  const atEnd = quotes.filter((_, i) => map[i] === END);
  if (atEnd.length) {
    const end = { ...merge(atEnd, null).item, msub: END };
    if (subsections.length) {
      const last = subsections.length - 1;
      subsections[last] = { ...subsections[last], content: [...subsections[last].content, end] };
    } else content = [...content, end];
  }
  return { ...section, content: [...head, ...content], subsections: section.subsections ? subsections : section.subsections };
}

/** Plain text of the retelling window's paragraphs (search index). */
export function retellText(retell) {
  return (retell ?? []).join(" ");
}
