"""V61 step 2 — Враджа Лила 31.10.2026 02:52 «продолжай по другим задачам, всё по плану» (plan step 2, approved: «Основа без видимых
изменений: шкала отступов и роли становятся токенами (одно место, где они заданы); плюс вопросы 7, 8, 9»; answers 7 ✔, 8 ✔, 9 ✔
«подключить, где подходит, остальные удалить»; spacing scale: Vraja_Lila/faili/2026.10.30_V61 Шкала отступов.md).
Visible change = 0. Checks (static, no server):
  A) the spacing scale 4·8·12·16·24·32 (+48, +2 dense) and the role tokens are declared ONCE, in design-system/tokens.css;
  B) every declaration of app/globals.css and design-system/components.css, after expanding the new tokens back to their value,
     equals the same declaration at the step-1 commit (BASE_REF) — nothing but the token substitution changed (computed value identical);
  C) q7 the gold has one name (--accent): --rd-accent, --ds-accent, --ds-accent-deep are gone; q8 scrim / 44 px / 150 ms / 220 ms read
     tokens; q9 the six dead tokens: --ds-band, --ds-band-active, --ds-row-lit are connected, --ds-row-hover, --ds-text, --ds-text-muted removed.
# tehniskais slieksnis Lipikāra, nav S noteikums: minimum counts of substituted places (spacing >= 25, 44 px >= 5, durations >= 12).
  E) Q8 «тонкие линии» (Враджа Лила 31.10.2026 08:42, V grupa msg 2018, variant «а»: «один токен, в сепии свой оттенок #DCCCAC — линии
     боковой панели в сепии станут чуть темнее»): the thin lines read ONE token --line-hairline (tokens.css: day #E8DCC8, sepia #DCCCAC,
     night #3A3128 = the same visible colour as the night rules gave before); no #E8DCC8 thin line is left in tsx / css.
     B is adapted: the three --rd-border declarations (day / sepia / night) now read var(--line-hairline) and are compared with the step-1
     values through the token (HL); every other declaration is still compared one to one.
usage: python s126_spacing_tokens_v61.py
"""
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
BASE_REF = "19e7f5f"  # V61 step 1 (mantri/v61-s1 head): the values before step 2
FILES = ["app/globals.css", "design-system/components.css"]
results = []


def check(where, name, ok, info=""):
    results.append(bool(ok))
    print(f"  [{'PASS' if ok else 'FAIL'}] {where} {name} {'' if ok else str(info)[:500]}", flush=True)


def strip(t):
    return re.sub(r"/\*.*?\*/", "", t, flags=re.S)


def now(path):
    # Vraja Lila 31.10 14:07 «сделай и выпусти наконец» (the cover's place by its proportion, s58): the rules between the
    # /*@cover-place*/ markers are a later addition, not part of the step-2 token substitution
    # V71 (Vraja Lila msg 2360/2362): the highlights / notes CSS and tokens sit between /*@v71*/ markers (a later addition, like v61s5)
    # A143 (Satkirti msg 7447–7450): the verse tone-mark rules sit between /*@a143*/ markers (a later addition, like v71)
    # V81 (Vraja Lila msg 7729): the cover button / chapter-end cards CSS sits between /*@v81*/ markers (a later addition, like a143)
    # V82 (Vraja Lila msg 7768): the menu-above-the-bar rule sits between /*@v82*/ markers (a later addition, like v81)
    # V87 (Vraja Lila msg 7789): the «Аа»-bar and landscape-menu rules sit between /*@v87*/ markers (a later addition, like v82)
    # V94 (Vraja Lila msg 7952): the heading word-break / no-sideways-scroll rules sit between /*@v94*/ markers (a later addition, like v87)
    # V97 (Vraja Lila msg 8231-8233): the «Сбросить настройки» row CSS sits between /*@v97*/ markers (a later addition, like v94)
    # V109 (Vraja Lila msg 8601/8605/8609): the note window / title field rules sit between /*@v109*/ markers (a later addition, like v99)
    # V99 (Vraja Lila msg 2980): the low-screen «Аа» compact rules sit between /*@v99*/ markers (a later addition, like v97)
    # V110 (Vraja Lila msg 8612–8614): the «new version of the book» strip CSS sits between /*@v110*/ markers (a later addition, like v99)
    # V112 (Vraja Lila msg 8621): the cover gap / rise CSS sits between /*@v112*/ markers (a later addition, like v110)
    # V113 (Vraja Lila msg 8643): the «strip only on the cover» rule sits between /*@v113*/ markers (a later addition, like v112)
    # A95 v39 (Satkirti msg 10773–10782): the «image-row» (hand gestures) CSS sits between /*@a95v39*/ markers (a later addition, like v113)
    # A234 (Satkirti msg 10651/10849): the «plain ⟦term⟧» rule sits between /*@a234*/ markers (a later addition, like a95v39)
    # A250 (Satkirti msg 10992/11018): the centred titles / bold black ślokas sit between /*@a250*/ markers (a later addition, like a240)
    # A240 (Satkirti msg 10897): the «Пояснения» row-name colour sits between /*@a240*/ markers (a later addition, like a234)
    # A259 (Satkirti msg 11364/11367): the «checklist» (Памятка пуджари) rules sit between /*@a259*/ markers (a later addition, like a240; spacing only var(--space-…))
    return strip(re.sub(r"/\*@a2(?:34|40|50|59)\*/.*?/\*@/a2(?:34|40|50|59)\*/", "", re.sub(r"/\*@a95v39\*/.*?/\*@/a95v39\*/", "", re.sub(r"/\*@v113\*/.*?/\*@/v113\*/", "", re.sub(r"/\*@v112\*/.*?/\*@/v112\*/", "", re.sub(r"/\*@v110\*/.*?/\*@/v110\*/", "", re.sub(r"/\*@v109\*/.*?/\*@/v109\*/", "", re.sub(r"/\*@v99\*/.*?/\*@/v99\*/", "", re.sub(r"/\*@v97\*/.*?/\*@/v97\*/", "", re.sub(r"/\*@v94\*/.*?/\*@/v94\*/", "", re.sub(r"/\*@v87\*/.*?/\*@/v87\*/", "", re.sub(r"/\*@v82\*/.*?/\*@/v82\*/", "", re.sub(r"/\*@v81\*/.*?/\*@/v81\*/", "", re.sub(r"/\*@a143\*/.*?/\*@/a143\*/", "", re.sub(r"/\*@v71\*/.*?/\*@/v71\*/", "", re.sub(r"/\*@v61s5\*/.*?/\*@/v61s5\*/", "", re.sub(r"/\*@v61s4\*/.*?/\*@/v61s4\*/", "", re.sub(r"/\*@cover-place\*/.*?/\*@/cover-place\*/", "", open(os.path.join(ROOT, path), encoding="utf-8").read(), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S), flags=re.S))


def before(path):
    t = subprocess.check_output(["git", "-C", ROOT, "show", f"{BASE_REF}:{path}"]).decode("utf-8")
    # the same later addition: .home-cover-box had `width: fit-content` before the cover's place was reserved by width (s58)
    t = t.replace(".home-cover-box {\n  position: relative;\n  width: fit-content;", ".home-cover-box {\n  position: relative;")
    # V82 (Vraja Lila msg 7768, variant A, cancels the V35 part): the rule that hid the bottom bar while the contents are open is gone
    t = t.replace(".reader-chrome[data-menu-open] .reader-bar-bottom {\n  transform: translateY(100%);\n  pointer-events: none;\n  z-index: 30;\n}\n", "")
    # A315c (Satkirti msg 12928, 01.01.2027): the «Аа» panel's ✕ (36 px round button) is replaced by the word «Свернуть» with a touch area of the whole top row:
    # the rule of the step-1 commit is swapped for the approved one (values written out; the comparison expands --target / --space-4 to them)
    t = re.sub(r"(?m)^\.reader-panel-close \{[^}]*\}\n", ".reader-panel-title {\n  flex: 0 0 auto;\n}\n.reader-panel-close {\n  display: flex;\n  flex: 1 1 auto;\n  align-items: center;\n  justify-content: flex-end;\n  min-height: 44px;\n  margin: -10px -14px -6px 0;\n  padding: 0 14px 4px 0;\n  font-size: 14px;\n  color: var(--rd-muted);\n  -webkit-tap-highlight-color: transparent;\n}\n", t, count=1)
    # A326 (Satkirti msg 13068, 01.01.2027): the bottom bar «Вернуться» / «Вперёд» is removed — its rules, and the rules that only reserved its place, are gone
    for sel in (r"\.reader-bar-bottom", r"\.reader-nav-row", r'\.reader-nav-row \[data-reader-nav="forward"\]', r"\.reader-history-btn", r"\.reader-history-arrow",
                r"html\[data-reader-bars\] \.reader-toast", r"\.reader-chrome\[data-shown\] \.reader-status", r"\.reader-chrome\[data-shown\] \.reader-hint",
                r"\.reader-chrome\[data-menu\] \.reader-bar-bottom", r"\.reader-chrome(?=\s*\{\s*--rd-bottom-bar-h)"):
        t = re.sub(r"(?m)^" + sel + r"\s*\{[^}]*\}\n", "", t)
    # V90 (Vraja Lila msg 7939/7945, variant D): the two ::selection colour rules (day, night) are gone - the system selection colour shows
    t = t.replace("/* Selection color */\n::selection {\n  background-color: #F5E6C8;\n  color: #2C1810;\n}\n", "")
    t = t.replace('html[data-reader-theme="night"] ::selection {\n  background-color: #5A4528;\n  color: #fff;\n}\n', "")
    return strip(t)


# new token -> the literal / old reference it stands for
EXPAND_NEW = {
    "--space-4": "4px", "--space-8": "8px", "--space-12": "12px", "--space-16": "16px", "--space-24": "24px", "--space-32": "32px",
    "--target": "44px", "--dur-fast": "150ms", "--dur-slide": "220ms", "--mark-scrim": "rgba(0, 0, 0, 0.6)",
    "--accent": "var(--ap-gold)", "--ds-row-lit": "var(--ap-band-toc)", "--ds-band-active": "var(--rd-row-active)",
    "--ds-band": "var(--rd-row-stripe)", "--radius-pill": "9999px", "--line-hairline": "HL",
}
EXPAND_OLD = {"--rd-accent": "var(--ap-gold)", "--ds-accent-deep": "var(--ap-gold)", "--ds-accent": "var(--ap-gold)",
              "--ds-radius-pill": "9999px"}
REMOVED_DECL = {"--rd-accent", "--ds-accent", "--ds-accent-deep"}


def expand(v, table):
    for _ in range(3):
        v = re.sub(r"var\((--[\w-]+)\)", lambda m: table.get(m.group(1), m.group(0)), v)
    return re.sub(r"\s+", " ", v.strip())


HL_OLD = {"#E8DCC8", "#DCCCAC", "#3A3128"}  # Q8: --rd-border at step 1 (day / sepia / night) = now the token --line-hairline


def decls(css, table):
    out = []
    for m in re.finditer(r"([\w-]+)\s*:\s*([^;{}]+);", css):
        if m.group(1) in REMOVED_DECL:
            continue
        v = expand(m.group(2), table)
        if m.group(1) == "--rd-border" and v in HL_OLD:
            v = "HL"
        out.append((m.group(1), v))
    return out


# V61 step 5 (Vraja Lila msg 7167 «3 - 48», q4 «принять»; sections on the scale): the declarations that were deliberately moved (new, step-1 value);
# the two added rules (padding-inline from 1024 px; the one main dark text) sit between /*@v61s5*/ markers. Checked in s128.
STEP5_CHANGES = {
    (("padding", "1.25rem 12px 2rem"), ("padding", "1.25rem 13px 2rem")),
    (("padding", "2.25rem 24px 3rem"), ("padding", "2.25rem 4.5vw 3rem")),
    (("padding", "8px 32px 8px 16px"), ("padding", "7px 34px 7px 12px")),
    (("bottom", "8px"), ("bottom", "6px")),
    (("background", "var(--rd-panel-bg)"), ("background", "#1B1712")),
    (("border-color", "var(--rd-border)"), ("border-color", "#3A3228")),
    (("padding", "12px 16px"), ("padding", "11px 12px")),
    (("gap", "8px"), ("gap", "10px")),
    (("gap", "8px"), ("gap", "9px")),
    (("padding", "4px"), ("padding", "2px 4px")),
    # V69 (Vraja Lila msg 7394): the card at the top leaves room for its ✕ above itself (clear of the top bar when it is shown)
    (("top", "calc(env(safe-area-inset-top, 0px) + var(--window-close-room) + 8px)"), ("top", "calc(env(safe-area-inset-top, 0px) + 20px)")),
    (("top", "calc(env(safe-area-inset-top, 0px) + 57px + var(--window-close-room) + 8px)"), ("top", "calc(env(safe-area-inset-top, 0px) + 72px)")),
}


def gone(name, text):
    return not re.search(re.escape(name) + r"(?![\w-])", text)


def static():
    tok = now("design-system/tokens.css")
    allcss = "\n".join(now(f) for f in ["app/globals.css", "design-system/components.css", "design-system/tokens.css"])
    side = open(os.path.join(ROOT, "components", "Sidebar.tsx"), encoding="utf-8").read()
    # A one place
    for n, v in [("4", "4px"), ("8", "8px"), ("12", "12px"), ("16", "16px"), ("24", "24px"), ("32", "32px"), ("48", "48px")]:
        d = re.findall(rf"(?m)^\s*--space-{n}\s*:\s*([^;]+);", allcss)
        check("src", f"A --space-{n} declared once = {v}", len(d) == 1 and d[0].strip() == v, d)
    check("src", "A --space-dense (2px exception) declared once", len(re.findall(r"(?m)^\s*--space-dense\s*:\s*2px;", allcss)) == 1)
    roles = ["--gap-row", "--gap-buttons", "--gap-label-field", "--gap-group", "--gap-paragraph", "--pad-window", "--gap-heading",
             "--pad-screen", "--pad-screen-wide", "--pad-window-wide", "--gap-block", "--gap-section", "--pad-page-bottom"]
    for r in roles:
        d = re.findall(rf"(?m)^\s*{r}\s*:\s*var\(--space-(\d+)\);", tok)
        check("src", f"A role {r} declared once in tokens.css as a scale step", len(d) == 1, d)
    check("src", "A the scale is declared only in tokens.css", all(not re.search(r"(?m)^\s*--space-\d+\s*:", now(f)) for f in FILES))
    # B equal to before
    for f in FILES:
        new, old = decls(now(f), EXPAND_NEW), decls(before(f), EXPAND_OLD)
        bad = [(i, a, b) for i, (a, b) in enumerate(zip(new, old)) if a != b and (a, b) not in STEP5_CHANGES]
        check("src", f"B {f}: {len(new)} declarations equal the step-1 values after expanding the tokens",
              len(new) == len(old) and not bad, (len(new), len(old), bad[:3]))
    css = now("app/globals.css") + now("design-system/components.css")
    n_sp = len(re.findall(r"var\(--space-\d+\)", css))
    check("src", f"B spacing declarations read the scale (>= 25, now {n_sp})", n_sp >= 25, n_sp)
    # C q7
    for n in ["--rd-accent", "--ds-accent", "--ds-accent-deep"]:
        check("src", f"C q7 {n} is gone", gone(n, allcss) and gone(n, side))
    check("src", "C q7 the one gold name --accent is used", len(re.findall(r"var\(--accent\)", css)) >= 10)
    # q8
    check("src", "C q8 scrim via --mark-scrim in 3 rules, rgba(0,0,0,0.6) only in --lang-dim",
          css.count("var(--mark-scrim)") >= 3 and len(re.findall(r"rgba\(0, 0, 0, 0\.6\)", css)) == 1, css.count("var(--mark-scrim)"))
    check("src", "C q8 44 px reads --target (>= 5)", css.count("var(--target)") >= 5 and not re.search(r":\s*44px;", css), css.count("var(--target)"))
    check("src", "C q8 150 ms / 220 ms read --dur-fast / --dur-slide (>= 12)",
          css.count("var(--dur-fast)") + css.count("var(--dur-slide)") >= 12 and not re.search(r"\b(150|220)ms", css))
    # q9
    check("src", "C q9 --ds-row-lit connected in the lit «Содержание» rows (6), --ap-band-toc not used there",
          side.count("var(--ds-row-lit)") == 6 and "var(--ap-band-toc)" not in side, side.count("var(--ds-row-lit)"))
    check("src", "C q9 --ds-band / --ds-band-active connected (selected row, zebra)",
          css.count("var(--ds-band-active)") >= 5 and css.count("var(--ds-band)") >= 1)
    for n in ["--ds-row-hover", "--ds-text", "--ds-text-muted"]:
        check("src", f"C q9 dead token {n} removed", gone(n, allcss))
    # D) a CSS rule that targets a Tailwind class like .bg-[var(--x)] must still find that class in the components — a renamed
    #    class leaves the rule dead and changes the look (31.10 pixel check: sepia lit «Содержание» row text after --ap-band-toc
    #    -> --ds-row-lit in Sidebar.tsx; app/globals.css V47b sepia selector kept the old name)
    src = ""
    for d in ["components", "app"]:
        for dp, _, fs in os.walk(os.path.join(ROOT, d)):
            for f in fs:
                if f.endswith((".tsx", ".ts")):
                    src += open(os.path.join(dp, f), encoding="utf-8").read()
    for path in FILES:
        for pre, var in sorted(set(re.findall(r"\.([a-z-]+)-\\\[var\\\((--[a-z0-9-]+)\\\)\\\]", now(path)))):
            cls = f"{pre}-[var({var})]"
            check(path, f"D class selector .{cls} still used in components", cls in src)

    # E) Q8 thin lines: one token
    t = strip(open(os.path.join(ROOT, "design-system/tokens.css"), encoding="utf-8").read())
    g = now("app/globals.css")
    for theme, val in [(None, "#E8DCC8"), ("sepia", "#DCCCAC"), ("night", "#3A3128")]:
        if theme is None:
            blk = re.search(r":root\s*\{[^}]*?--line-hairline\s*:\s*([^;]+);", t)
        else:
            blk = re.search(r'html\[data-reader-theme="' + theme + r'"\]\s*\{[^}]*?--line-hairline\s*:\s*([^;]+);', t)
        check("src", f"E q8 --line-hairline {theme or 'day'} = {val} in tokens.css", blk and blk.group(1).strip().upper() == val, blk and blk.group(1))
    check("src", "E q8 --line-hairline declared 3 times only (day, sepia, night)", len(re.findall(r"(?m)^\s*--line-hairline\s*:", allcss)) == 3)
    rb = re.findall(r"(?m)^\s*--rd-border\s*:\s*([^;]+);", g)
    check("src", "E q8 --rd-border (day, sepia, night) all read var(--line-hairline)", rb == ["var(--line-hairline)"] * 3, rb)
    check("src", "E q8 --ds-line (control lines) reads var(--line-hairline) at :root",
          re.search(r":root\s*\{[^}]*?--ds-line\s*:\s*var\(--line-hairline\)", t) is not None)
    # no #E8DCC8 thin line left; allowed = the two dead night override selectors (kept so B stays equal)
    left = []
    night_sel = re.compile(r'^\s*html\[data-reader-theme="night"\] \.(bg|border)-\\\[\\#E8DCC8\\\]')
    for d in ["components", "app", "design-system"]:
        for dp, _, fs in os.walk(os.path.join(ROOT, d)):
            for f in fs:
                if f.endswith((".tsx", ".ts", ".css")):
                    txt = open(os.path.join(dp, f), encoding="utf-8").read()
                    if f.endswith(".css"):
                        txt = strip(txt)
                    for ln, line in enumerate(txt.splitlines(), 1):
                        if re.search(r"E8DCC8", line, re.I) and not night_sel.match(line) and not (f == "tokens.css" and "--line-hairline" in line) \
                                and not (f == "globals.css" and line.strip() == "border: 1px solid #E8DCC8;"):
                            left.append(f"{f}:{ln}")
    check("src", "E q8 no #E8DCC8 thin line left in tsx / css (allowed: the day value of the token, 2 dead night selectors, the .hs-peek frame)", not left, left[:8])
    n_tok = sum(open(os.path.join(ROOT, c), encoding="utf-8").read().count("border-[color:var(--line-hairline)]")
                for c in ["components/Sidebar.tsx", "components/SectionContent.tsx", "components/MoodBlock.tsx"])
    check("src", f"E q8 the 10 + 3 + 3 (+ 1 V71 notes card) thin lines of Sidebar / SectionContent / MoodBlock read the token (now {n_tok}, want 16: +1 the notes card of V71, -1 the row under the tabs removed by A325, S msg 12933 / 12952 / 12957)", n_tok == 16, n_tok)
    # the .hs-peek (floating picture) frame is NOT a sidebar line and has no night rule: it stays #E8DCC8 in all three themes, otherwise night would
    # change from #E8DCC8 to #3A3128 (night must stay 0 px, Vraja's choice «а» concerns the sidebar lines)
    check("src", "E q8 .hs-peek frame stays #E8DCC8 (night 0 px)", re.search(r"\.hs-peek\s*\{[^}]*?border:\s*1px solid #E8DCC8;", g) is not None)


static()
n = sum(results)
print(f"\n{n}/{len(results)} passed")
sys.exit(0 if results and all(results) else 1)
