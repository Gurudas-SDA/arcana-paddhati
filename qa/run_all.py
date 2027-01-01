"""Arcana-paddhati regresijas komplekts — viena komanda.

  python qa/run_all.py            pilnais: visi scenāriji, visas ierīces (~30–40 min)
  python qa/run_all.py --fast     ātrais (pre-push): galvenās ierīces, galvenie scenāriji (≤5 min)
  python qa/run_all.py --suites s07,s071 --devices pixel7,ipad-portrait
  python qa/run_all.py --list
  python qa/run_all.py --changed-from origin/main   pre-push / qa_run.py nodalas: only book TEXT changed →
                                  lint + s200 (changed sections × iPhone 14, iPad, desktop) + changed/added suites +
                                  data-only rule suites; anything else → exactly --fast (qa/lib/changed.py)

Palaiž lokālu statisku serveri no out/ (brīvs ports, NE 8899) zem /arcana-paddhati,
katru scenāriju (qa/suites/*.py) kā atsevišķu procesu (paralēli, pa ierīcēm),
apkopo [PASS]/[FAIL] rindas, saista kļūdas ar Satkirti likumiem (qa/likumi.json),
raksta qa/.results/last.json un logus qa/.results/<scenārijs>-<ierīces>.log.
Izejas kods 1 = kaut viena pārbaude krita (vai scenārijs avarēja).
Procesus aptur TIKAI pēc paša palaistā PID (kill_tree) — nekad pēc nosaukuma (python.exe).
Pārslodzes gadījumā: --jobs 3.
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import qa  # noqa: E402
import server as qa_server  # noqa: E402

RESULTS = os.path.join(HERE, ".results")
LINE = re.compile(r"^\s*\[(PASS|FAIL|SKIP|WARN|INFO)\]\s+(\S+)\s+(.*)$")
TOC_MODE_SUITES = {"s01", "s03", "s04", "s05", "s23", "s24", "s25", "s30", "s071", "s35"}

# name, file, devices (full run; None = the suite has no devices), in fast run?, extra env (fast), extra env (full)
SUITES = [
    dict(id="lint", file="lint_content.py", title="satura linteris (data/ + out/)", devices=None, fast=True, server=False),
    dict(id="s00", file="suites/s00_one_russian.py", title="viens «Русский» (ru → ru-iast)", devices=["iphone14", "pixel7", "desktop"], fast=True),
    dict(id="s01", file="suites/s01_reader_mode.py", title="lasīšanas režīms (Apple Books izvēlne, Аа, meklēšana, «Назад»)",
         devices=["iphone14", "pixel7", "ipad-portrait", "ipad-landscape", "ipad-mini", "ipad-pro", "desktop"], fast=True,
         env_fast={"LANGS": "ru-iast"}),
    dict(id="s02", file="suites/s02_columns_fonts.py", title="teksts pilnā platumā, burtu izmērs, «Аа» saglabājas",
         devices=["iphone14", "pixel7", "ipad-portrait", "ipad-landscape", "desktop"], fast=True),
    dict(id="s03", file="suites/s03_cover_back_steps.py", title="vāks: pieskāriens rāda izvēlni; «Назад» soli pa solim; pogas malās",
         devices=["pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "ipad-mini", "ipad-pro", "desktop"], fast=True),
    dict(id="s04", file="suites/s04_contents_expand.py", title="«Содержание»: nodaļa ar apakšnodaļām izveras; «Назад» uz to pašu vietu",
         devices=["pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "ipad-mini", "ipad-pro", "desktop"], fast=True),
    dict(id="s05", file="suites/s05_two_tap_mood_offline_ui.py", title="divi pieskārieni, «Настроение» logs, numuri rindā, bez tulkošanas, bez ārējiem",
         devices=["iphone14", "pixel7", "ipad-portrait", "ipad-landscape", "ipad-mini", "ipad-pro", "desktop"], fast=True),
    dict(id="s06", file="suites/s06_next_chapter.py", title="«Вперёд ›» katras nodaļas beigās",
         devices=["iphone14", "iphone-se", "pixel7", "ipad-portrait", "ipad-landscape", "desktop"], fast=True),
    dict(id="s07", file="suites/s07_path_intro_pictures.py", title="ceļa izgaismojums, «Вперёд», «Введение» grupa, attēls↔saraksts, vāks, «пословно» visiem",
         devices=["pixel7", "s23fe", "iphone14", "ipad-portrait", "ipad-landscape", "desktop", "mac-safari"], fast=True),
    dict(id="s071", file="suites/s071_reader_v71.py", title="Reader v7.1 (Satkirti 06.10, 1–19)",
         devices=["pixel7", "s23fe", "iphone14", "ipad-portrait", "ipad-landscape", "desktop", "mac-safari"], fast=True),
    dict(id="s10", file="suites/s10_rules_verifier.py", title="neatkarīgais verificētājs pa likumiem §1–§9",
         devices=["pixel7", "s23fe", "iphone14", "ipad-portrait", "ipad-landscape", "ipad-mini", "desktop", "mac-safari"], fast=False),
    dict(id="s11", file="suites/s11_headings_after_jump.py", title="apakšnodaļas virsraksts augšā pēc pārejas no «Содержание»",
         devices=["pixel7", "s23fe", "iphone14", "ipad-portrait", "ipad-landscape"], fast=False),
    dict(id="s12", file="suites/s12_back_to_search.py", title="«Назад» uz meklēšanu ar vaicājumu un atvērto rezultātu redzamu",
         devices=["pixel7", "iphone14", "desktop", "mac-safari"], fast=True),
    dict(id="s13", file="suites/s13_cards_no_overflow.py", title="teksts un tabulu kartītes neiziet pa labi ārā (visas nodaļas, «Аа» ×1 un ×1.35)",
         devices=["s23fe", "pixel7", "iphone-se", "iphone14"], fast=True),
    dict(id="s14", file="suites/s14_mood_transcript.py", title="«Настроение»: tap «транскрипт» atver transkriptu lietotnē (arī offline)",
         devices=["pixel7", "s23fe", "iphone14", "iphone-se"], fast=True),
    dict(id="s22", file="suites/s22_parampara_songs.py", title="Reader v7.4: parampara (8 lapas, paraksti, bez apgriešanas) + ārati dziesmas",
         devices=["pixel7", "iphone14", "s23fe", "iphone-se", "ipad-portrait", "ipad-landscape", "ipad-mini", "desktop", "mac-safari"], fast=True),
    dict(id="s23", file="suites/s23_ksv_0710_taps_back.py", title="КСВ 07.10: portrets=lapa, «Обложка»=home, «Назад»=tie paši soļi, divi pieskārieni (telefons+planšete+dators)",
         devices=["pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "desktop", "mac-safari"], fast=True,
         fast_devices=["pixel7", "iphone14", "ipad-portrait", "desktop"]),
    dict(id="s24", file="suites/s24_two_tap_all_rows.py", title="v7.6.1: divi pieskārieni KATRAI lapas rindai (nodaļa bez apakšnodaļām, apakšnodaļa) + «Назад» (dators visas, telefons/iPad ≥30)",
         devices=["desktop", "pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "mac-safari"], fast=True,
         fast_devices=["desktop", "pixel7", "iphone14", "ipad-portrait"],
         # darbs aug kopā ar grāmatu (129+ rindas dators) un pārsniedza 280 s; katra rinda joprojām tiek pārbaudīta,
         # tikai vairākos paralēlos darbos (QA_SHARD=i/n)   # tehniskais slieksnis Lipikāra, nav S noteikums
         shards={"desktop": 3, "iphone14": 2, "ipad-portrait": 2, "ipad-landscape": 2}),
    dict(id="s25", file="suites/s25_contents_reload_history.py", title="v7.6.1: «Содержание» pēc pārlādes, pārlāde vēstures vidū, dziļā saite, ātri dubultpieskārieni",
         devices=["pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "desktop", "mac-safari"], fast=True,
         fast_devices=["pixel7", "iphone14", "ipad-portrait", "desktop"]),
    dict(id="s26", file="suites/s26_ksv_0710_evening.py", title="v7.8 КСВ 07.10 vakars: «Аа» slēdži+valoda, nekustīgā «Обложка», pilna platuma rindas, autoritināšana, tilakas rindas+galvvidus, īsās mantras bez «пословно», meklēšanas izgaismojums, parampara bez rombiem",
         devices=["pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "desktop", "mac-safari"], fast=True,
         fast_devices=["pixel7", "iphone14", "ipad-portrait"],
         # s26 telefonā (13 rindu paraugs x 2 malas ar atjaunošanu) ilgst 250-400 s un fast 280 s robeža to nogalina uz noslogota servera
         # (v99-push, v99-push2, v100b-push, v100b-push2 17.11: TIMEOUT 280 s, atkārtojums 560 s dažreiz krīt uz tā paša soļa); pārbaude nemainīta
         timeout_fast=900),  # tehniskais slieksnis Lipikāra, nav S noteikums
    dict(id="s27", file="suites/s27_night_sync_safety.py", title="v7.8.3: nakts sinhronizācija nedzēš tulkotu sadaļu bez i18n ieraksta; atomiski faili",
         devices=None, fast=True, server=False),
    dict(id="s28", file="suites/s28_a68_night_0910.py", title="A68 nakts 09.10: sanskrits tikai sanskrits (RU-IAST = EN), avotu rakstība, HU cache pādya-pātra, night_sync exit≠0 pie FAIL",
         devices=None, fast=True, server=False),
    dict(id="s29", file="suites/s29_tulasi_patram_0910.py", title="nakts 09.10: 12-пушпа «tulasī-patram» (lapa), ne «pātram» (trauks) — avots p055; visas grāmatas, RU kirilica, 16 upacāra",
         devices=None, fast=True, server=False),
    dict(id="s30", file="suites/s30_a65_toc_loading.py", title="A65 КСВ 07.10: «Содержание» 2. pieskāriens — uzreiz ielādes josla + «загружается…», atkārtots pieskāriens nesabojā, vecā lapa nemirgo",
         devices=["pixel7", "iphone14", "ipad-portrait", "desktop", "mac-safari"], fast=True,
         fast_devices=["pixel7", "iphone14", "desktop"]),
    # s32: pt + lt removed from the book (S 23.10 Padomnieks 934–941) — not run while they are retired.
    dict(id="s32", file="suites/s32_lang_pt_lt.py", title="A73: valodas pt + lt — /pt/ un /lt/ atveras, «Аа» valodu izvēlnē, pilns tulkojums, IAST = EN, nav angļu teikumu, UI atslēgas, offline",
         devices=["pixel7", "iphone14", "desktop"], fast=True, fast_devices=["pixel7", "desktop"],
         skip="S 23.10 Padomnieks 934–941: valoda izņemta (pt, lt)"),
    dict(id="s33", file="suites/s33_toc_one_tap.py", title="TOC: chapter top, action-only Back, cover/search; one-tap default",
         devices=["s23fe", "iphone14", "pixel7", "desktop", "mac-safari"], fast=False),
    # s34 off: continuous reading is not used (Satkirti 14.10.2026 msg 3480); re-enable with CONTINUOUS_BOOK.
    # dict(id="s34", file="suites/s34_continuous_book.py", title="Continuous book: cover scroll, deep links, reload, Back/Forward and offline",
    #      devices=["s23fe", "iphone14", "pixel7", "desktop", "mac-safari"], fast=False),
    dict(id="s35", file="suites/s35_history_burst.py", title="History writes under fast tapping: app writes <= actions, no WebKit quota error, Back/Forward retrace (17 and 40 actions, Back burst)",
         devices=["pixel7", "iphone14", "ipad-portrait", "desktop"], fast=True, fast_devices=["pixel7", "iphone14"]),
    dict(id="s37", file="suites/s37_reading_place.py", title="Contents reading place: closing, subsection marks and opened chapter visibility",
         devices=["iphone14", "pixel7"], fast=True),
    dict(id="s38", file="suites/s38_cover_load.py", title="КСВ 14.10: vāks interaktīvs ≤3 s (Chromium emulācija, CPU 4×) + lejupielādētie MB",
         devices=["ipad-portrait", "iphone14", "pixel7"], fast=True, fast_devices=["ipad-portrait"]),
    dict(id="s39", file="suites/s39_images_loaded.py", title="КСВ 14.10: visi attēli ielādējas pēc ielādes, ritināšanas un pārlādes",
         devices=["ipad-portrait", "iphone14", "pixel7"], fast=False),
    dict(id="s20",file="suites/s20_offline.py", title="OFFLINE: Chromium (Android) — visas nodaļas, navigācija, transkripti", args=["chromium"],
         devices=None, fast=True, timeout_fast=200),
    dict(id="s20wk", file="suites/s20_offline.py", title="OFFLINE: WebKit (iPhone/iPad) — serveris izslēgts", args=["webkit"],
         devices=None, fast=False),
    dict(id="s49", file="suites/s49_offline_save_card.py", title="Vraja 5318: «Видимая загрузка» — bloks uz vāka (stāvokļi 1–4), bez lēciena, skaits = «Содержание» rinda",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s50", file="suites/s50_sw_updates.py", title="Vraja 5316 p.2: SW — jaunā versija pārņem arī nepilnu; tiešsaistē tīkls pirmais; updateViaCache none, update(), viena pārlāde",
         devices=["pixel7", "desktop"], fast=True, fast_devices=["pixel7"]),
    dict(id="s51", file="suites/s51_search_field.py", title="Vraja 5316 p.3: meklēšanas lauks 16 px, placeholder --ap-gold #965700 (V33), fokuss pieskāriena laikā, .mobile-menu[data-open]",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s53", file="suites/s53_fonts_own_cut.py", title="Vraja 5316 p.4: sava fonta nogriezne (taisnais + V49 īsts kursīvs), Google Noto Serif netiek lejupielādēts, preload ≤ 130 KB",
         devices=["pixel7", "iphone14", "desktop"], fast=True, fast_devices=["pixel7", "iphone14"]),
    dict(id="s59", file="suites/s59_emblem_numbers.py", title="Vraja 5429/5432: emblēmas numuri 1–12, 2.1–2.6 — #6E1A2E, balta 60 % pill + blur 3,5 px, HTML slānis bez mix-blend; 8/10/11 jaunās vietas; attēlā nav iededzinātu ciparu",
         devices=["iphone14", "ipad-portrait", "desktop"], fast=True, fast_devices=["iphone14"]),
    dict(id="s52", file="suites/s52_reading_place.py", title="Vraja 5316 p.5–7: lasīšanas vieta (klusi, liveLang), «Продолжить» uz vāka bez lēciena, cilne «Закладки»",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s54", file="suites/s54_bookmark_button.py", title="Vraja 5380: grāmatzīmes poga (variants A) augšējā joslā — tosts «Закладка поставлена · Отменить», 10.1 otrs pieskāriens noņem, 10.2 bez vēstures soļa, offline, 12 valodas 320–390 px",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s57", file="suites/s57_vraja_1020.py", title="Vraja 20.10 (5391–5402): «Настроение» aizveras ar pieskārienu fonam (kā ✕, Esc), numurēti attēli centrā, divkolonnu sarakstu joslas + līnija pirms grupas, «Next chapter» kolonnā",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s56", file="suites/s56_lang_menu.py", title="Vraja 5418 (variants Nr. 1): valodas izvēlne grāmatas stilā — listbox, ≥44 px, ✓, Esc/ārpuse aizver, izvēle maina valodu, Тёмный/Бежевый kontrasts, mazs horizontāls ekrāns ritinās",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s58", file="suites/s58_resume_arrow.py", title="Vraja 5430: «Продолжить чтение» — bultiņa › --ap-gold #965700 (V33) labajā apakšā, teksts nezem bultiņas, garie nosaukumi 2–3 rindās bez «…», vāks nelēkā",
         devices=["iphone14", "ipad-portrait", "pixel7"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s55", file="suites/s55_bookmark_lit.py", title="Vraja 5436: cilnē «Закладки» lasāmās vietas grāmatzīme izcelta tāpat kā «Содержание» (9.2), jaunākā no vairākām, pieritināta redzamā (9.12)",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s60", file="suites/s60_bookmark_remove_icon.py", title="Vraja 5439/5440: cilnē «Закладки» ikona labajā pusē noņem grāmatzīmi (2а) — rinda bāla līdz tosta beigām, «Отменить» atjauno, rinda pati joprojām ved uz vietu",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s61", file="suites/s61_paraphernalia_schema.py", title="V13 Vraja 736/738: «16 предметов» → Vraja shēma (oriģināls masters/ nemainīts, WebP 1254×1254 bez kropļojuma, 1:1 kaste no datiem, 18 objektu pieskārieni → rinda) + V20 Vraja 5617–5620: maskas veselas arī pelēko līniju krustojumos, cipari pilni; V20b 5637/5638: cipari ar serifiem, iepriekš sagatavots izgaismotais attēls (visas iekšējās līnijas tumšas); V20c 5658: maska N = Vraja SVG slānis N (līnijas + cipars, IoU ≥ 0.99), attēls un izgaismojums rasterizēti no tā paša SVG",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s62", file="suites/s62_ca_logo_vector.py", title="V8 Vraja 742: Chaitanya Academy logotips uz vāka — Vraja SVG inline (viewBox 257,42:83,23, bez kropļojuma), vecā logotipa vietā, WebP bez rastra logotipa, lasāms arī «Тёмный», vāks nelēkā",
         devices=["iphone14", "pixel7", "ipad-portrait", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s63", file="suites/s63_splash.py", title="Vraja 20.10 (ДА 5520, kods 762): starta ekrāns — balts slānis, CA zīme 200 px centrā, aiziet 450 ms ease-out pēc hidratācijas, reduced motion statiska, drošība 4 s bez JS; iOS startup attēli visiem izmēriem; manifest #ffffff",
         devices=["iphone14", "ipad-portrait", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s64", file="suites/s64_cover_cards_width.py", title="Vraja 20.10 (ДА 5520): kartītes zem vāka («Продолжить», «Сохраняется») tieši vāka platumā — malas sakrīt ±1 px (iPhone SE/14, iPad portrets/ainava, dators)",
         devices=["iphone-se", "iphone14", "ipad-portrait", "ipad-landscape", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s65", file="suites/s65_menu_slide.py", title="Vraja 20.10 (ДА 5520, 5521): «Содержание» izbīdās/iebīdās ar augšējās joslas easing un ilgumu, izvēlētā rinda #F5E6C8, A65 kārtība, «Аа» panelis aizveras plūstoši; reduced motion — bez animācijas",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s66", file="suites/s66_bottom_bar_still.py", title="Vraja 20.10 (pēc V16): apakšējā josla nemirgo, kad «Содержание» izbīdās/iebīdās — vieta, redzamība, nav zem aptumšojuma, «Назад»/«Вперёд» nemainās (iPhone, Android, dators)",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s67", file="suites/s67_menu_never_halfway.py", title="Vraja 20.10 (msg 5605): «Содержание» nekad nepaliek pusceļā — aizvērts izbīdoties, atvērts iebīdoties, ātri pieskārieni, ekrāna pagriešana; beigās pilnībā ārā vai prom, apakšējā josla virs aptumšojuma",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s68", file="suites/s68_dim_close_x.py", title="Vraja V18 (5603/5606/5610): aptumšojums melns 60 % bez izpludinājuma («Настроение», instalēšanas logs, «Содержание»), apakšējā josla neaptumšota; ✕ augšējās rindas līmenī (telefons/desktop ≥1024 px, «Аа» panelis)",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s69", file="suites/s69_chapter_nav.py", title="V17 Vraja 796/5639/5784: navigācija pa nodaļām (virsraksts pēc pārejas pilnībā zem augšējās joslas) — apakšā «‹ Назад»/«Вперёд ›» = iepr./nāk. nodaļa satura secībā (Pages un Scroll), pirmajā/pēdējā nav, bez «где мы / %» rindas, bez «Next chapter» bloka, nodaļas beigās joslas 1×, augšup aiziet",
         devices=["pixel7", "iphone14", "iphone-se", "ipad-portrait", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s70", file="suites/s70_en_theme_label.py", title="Vraja 5780: EN tumšais fons «Dark» (RU «Тёмный»), nekur EN saskarnē «Night»",
         devices=None, fast=True, server=False),
    dict(id="s71", file="suites/s71_bookmark_name.py", title="V34 Satkirti 5866 + Vraja 5869/5872: grāmatzīmes nosaukuma logs (vidū, aptumšojums 60 % bez izpludinājuma, ✕, noklusējums = apakšnodaļas nosaukums, Enter/Отмена/Esc), zīmulītis pa kreisi no dzēšanas, pārdēvētai tikai nosaukums 1 rindā ar «…», precīza vieta (bloks) atveras zem augšējās joslas un iezīmējas — «Страницы» un «Лента»",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s78", file="suites/s78_bg_dark_all_langs.py", title="V26b Vraja 5817: «Аа» fons «Тёмный» visās valodās nozīmē «tumšs», ne «nakts» (de/es/fr/hu/it/lt/lv/pt/uk + ru); visas V21 pārdēvētās atslēgas visās valodās, vietturi kā RU",
         devices=None, fast=True, server=False),
    dict(id="s75", file="suites/s75_aa_panel_v27.py", title="V27 Vraja 5769–5779: «Аа» panelis — «Язык» pirmā funkcija, logs nav apgriezts, kamēr ekrānā vieta, aiz tā aptumšojums melns 60 % (pieskāriens aizver), valodu sarakstam tie paši 60 % visos fonos (telefoni arī ainavā)",
         devices=["iphone14", "pixel7", "s23fe", "iphone-se", "ipad-portrait", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s76", file="suites/s76_item_peek_v28.py", title="V28 Vraja 5782: «16 предметов» peldošais attēla lodziņš vienmēr pilnībā ekrānā, ✕ virspusē un nospiežams (iPhone 14, Pixel 7, iPad, desktop; portrets/ainava; joslas rādītas/slēptas; lodziņš augšā/apakšā)",
         devices=["iphone14", "pixel7", "ipad-portrait", "ipad-landscape", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s77", file="suites/s77_resume_fade_v29.py", title="V29 Vraja 5783: «Продолжить» — mērķa lapa bez lēciena (vieta nekustas, kamēr lapa redzama), parādās ar īsu fade (CSS 200 ms, mērīts 100–450 ms); reduced motion — uzreiz, bez animācijas",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s101", file="suites/s101_front_um8_jaya.py", title="Satkirti 22.10 msg 6137/6139, 6151–6155: grāmata sākas ar «Упадеша-сара» (Upadeśāmṛta 8, BBT tulkojums + пословный no vedabase, «Настроение Гурудева» 5 citāti № 7717, 812, 554, 137, 447) → «Гуру-парампара» → «Джая-дхвани» (msg 6177/6180: 34 saucieni burtiski no «Gīti-guccha» 2016, 2. = mūsu guru vārds, needs_satkirti) → «Мангалачарана»; Ievadā panta vairs nav (ŚB 11.3.48 neatgriezts); 9 valodās tulkojums vai EN līdz nakts izlaidumam; emblēma nemainīta (msg 6038)",
         devices=None, fast=True, server=False),
    dict(id="s88", file="suites/s88_conclusion.py", title="Satkirti 21.10 msg 6065 + Idea №2 (msg 5692): «Заключение» — pēdējā sadaļa ārpus daļām, bez numura; dienas cikls no pamodināšanas līdz noguldīšanai; katram Gurudeva citātam avots (№, datums, laiks, saite); ru-iast bez kirilicas ar diakritiku",
         devices=None, fast=True, server=False),
    dict(id="s104", file="suites/s104_tulk_gaida.py", title="Gurudas 23.10 msg 868: tulkojuma trūkums neaptur izlaidumu — qa/tulkojumi_gaida.json pāri EN līdz tulkojumam; L27/L31 pieņem EN TIKAI šiem pāriem, citur stingri (mākslīgas kļūdas krīt); L38 saraksts aktuāls (tehniskais slieksnis Lipikāra, nav S noteikums)",
         devices=None, fast=True, server=False),
    dict(id="s100", file="suites/s100_ashtakala.py", title="Satkirti 22.10 msg 6141/6151 + 6169/6504 (pants tan-nāma-rūpa TIKAI 10. apakšnodaļas beigās, ne «Заключения» sākumā, visās 12 grāmatās): «Заключение» 11. apakšnodaļa «Аштакалия-лила» — tabula 8 rindas diennakts secībā (laiks no–līdz, IAST nosaukums, kas notiek — viena rinda), laiki 24 h bez spraugām no 3:36; beigās avots tikai Bhajana-rahasya + Gurudevs + Nārāyaṇa Mahārāja (bez noapaļoto laiku rindkopas); 10. apakšnodaļas beigās UM 8 pants vēlreiz pilnībā",
         devices=None, fast=True, server=False),
    dict(id="s82", file="suites/s82_one_block_highlight_v36.py", title="V36 Vraja 5962: atzīmēta saraksta rinda = VIENS bloks (numurs + teksts vienā taisnstūrī ar noapaļotiem stūriem) — 16 priekšmeti (11) асана), tilaka saraksts",
         devices=["iphone14", "desktop"], fast=True),
    dict(id="s84", file="suites/s84_bookmark_keyboard_v38.py", title="V38 Vraja 1315–1317: grāmatzīmes logs («Новая закладка»/«Переименовать») virs iPhone tastatūras (visualViewport) — «Отмена»/«Подтвердить» redzamas un nospiežamas (iPhone 13/14, SE), lauks iOS neizskatās pēc kontakta (AutoFill)",
         devices=["iphone14", "iphone-se", "desktop"], fast=True, fast_devices=["iphone14", "iphone-se"]),
    dict(id="s86", file="suites/s86_menu_full_height_v35.py", title="V35 Vraja 1226/1319: «Содержание» pilnā augstumā, apakšējā josla plūstoši aizbrauc lejā (vāks, nodaļa, Lente), aptumšojums līdz apakšai, aizverot josla atgriežas",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    # V45 (Vraja Lila msg 6178–6191 / nodots 1412, 22.10.2026) replaces s83 (V37 name → section page), s85 (V38b only the
    # top bar on the cover) and s91 (V39 «В этом разделе»): those rules are cancelled by Vraja Lila.
    dict(id="s97", file="suites/s97_section_row_one_button_v45.py", title="V45 Vraja 6178/6191 (nodots 1412): sadaļas rinda «Содержании» = VIENA poga (pieskāriens jebkur izvērš/sakļauj, nekur neved, lasīšanas vieta nemainās, ▸ tikai ikona); sadaļu lapu un «В этом разделе» nav; Назад/Вперёд — nodaļa→nodaļa pa «Содержание» secību; viena izceltā rinda, «… · N %»; vākā apakšējā josla tikai ar «Вперёд ›» → lapa pēc vāka, tur «‹ Назад» (vāks) un «Вперёд ›»; «Лента» secība = «Содержание» — Lapas un Lente × iPhone 14 / dators",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14"]),
    dict(id="s87", file="suites/s87_section_row_one_highlight_v38c.py", title="V38c Vraja 1321/1322: izceltā sadaļa izvēlnē — VIENS vienlaidu fons visai rindai (nosaukums + bultiņa ▸), arī pieskāriena izgaismojumā",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s89", file="suites/s89_pill_master_v40.py", title="V40 Vraja 6091–6094/6103: pārslēdzēja poga = viens master elements (design-system/Pill): fiksēts izmērs atvērta/aizvērta, mainās tikai krāsa/fons, bultiņa griežas vienmērīgi ap centru (panta čipi, «Настроение Гурудева»)",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s81", file="suites/s81_wcag_v33.py", title="V33 Vraja 5865/5900–5907 (variants B): WCAG 2.1 AA — viens akcenta tonis --ap-gold #965700 / tumšajā #E3A03C, kontrasti (teksts 4.5, ikonas/rāmji/fokuss 3) visos fonos, ikona = vārds, josla «Установить» balts teksts, ✕ zonas 44×44, fokuss «Содержание» ar tastatūru",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s105", file="suites/s105_transkripti7.py", title="Satkirti msg 6417 (23.10) «Убрать из книги, но сохрани у себя»: 7 расшифровок-сирот ārā no public/transcripts/ un lib/transcripts.json, atlikušie ieraksti = faili, kopijas arhīvā",
         devices=None, fast=True, server=False),
    dict(id="s_v115", file="suites/s_v115_path_steps_menu.py", title="V115 Vraja Lila msg 3399/8878: «Вернуться» / «Вперёд» переносят по шагам пути — содержание, оставшееся открытым при выборе подраздела, не добавляет лишний шаг: «Вернуться» ×3 из главы 9 = начало главы 7 (не обложка), «Вперёд» = 7.1 без открытого содержания; контроль (содержание закрывается между выборами)",
         devices=["pixel7", "desktop"], fast=True, fast_devices=["pixel7"]),
    dict(id="s_a315", file="suites/s_a315_aa_close.py", title="A315 Satkirti msg 12764/12768: «Аа» paneļa apakšā «Закрыть» (✕; EN «Close») vietā «Свернуть содержание» — aizver paneli, lasītājs paliek tajā pašā teksta vietā (Страницы + Лента), uz vāku nemet, saturu nesakļauj, vēsturi nemaina; iestatījumi paliek; pieskāriens blakus aizver kā līdz šim",
         devices=["pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "desktop"], fast=True, fast_devices=["pixel7", "iphone14"]),
    dict(id="s_v99", file="suites/s_v99_compact_aa_short_screens.py", title="V99 Vraja Lila msg 2980: «Аа» — kompaktāks logs TIKAI zemos ekrānos (augstums <= 700 px), ietilpst bez ritināšanas ar pēdējo pogu; augstās ierīcēs (iPhone 14, iPad, dators, Pixel 7) izmēri nemainīti",
         devices=None, fast=True),
    dict(id="s_v100", file="suites/s_v100_notes_one_color_ios_menu.py", title="V100 Vraja Lila: viens fragments = viens izcēlums, viena krāsa, viena piezīme (krāsas maiņa aizstāj, vecie dublikāti apvienoti); iPhone: krāsu panelis nepārklājas ar iOS izvēlni (Copy/Look Up)",
         devices=["pixel7", "iphone14"], fast=True, fast_devices=["pixel7", "iphone14"]),
    dict(id="s_v101", file="suites/s_v101_ios_panel_under_selection.py", title="V101 Vraja Lila msg 8393/8394: iPhone — krāsu panelis tieši zem atlases (nepārklāj atlasi un rokturus); nav vietas — virs atlases, augstāk par sistēmas izvēlni; Android/dators kā V100",
         devices=["pixel7", "iphone14"], fast=True, fast_devices=["pixel7", "iphone14"]),
    dict(id="s_v100b", file="suites/s_v100b_palette1_orange_note_sign.py", title="V100b Vraja Lila (msg 8357): palete 1 + 5. krāsa oranža; krāsas noņemšana saglabā piezīmi (ikona fragmenta beigās); ikona nepārklāj burtus",
         devices=["pixel7", "iphone14"], fast=True, fast_devices=["pixel7", "iphone14"]),
    dict(id="s_v100c", file="suites/s_v100c_no_color_variants.py", title="V100c Vraja Lila (msg 8358): piezīme bez krāsas — ikona + punktēta pasvītra; «bez krāsas» izvēle: 1. variants (pārsvītrots aplis) un 2. variants (atkārtots klikšķis); krāsas noņemšana saglabā tekstu",
         devices=["pixel7", "iphone14"], fast=True, fast_devices=["pixel7", "iphone14"]),
    dict(id="s120", file="suites/s120_rotation_keeps_place_v60.py", title="V60 Vraja 6949 (28.10, Android): ekrāna pagrieziens (portrets->ainava->portrets) lasot bhadžanu patur to pašu nodaļu (URL) un to pašu lasīšanas vietu — «Страницы» + «Лента»",
         devices=["pixel7", "iphone14"], fast=True, fast_devices=["pixel7", "iphone14"]),
    dict(id="s129", file="suites/s129_ui_not_over_images.py", title="V61 s4 fix, Vraja Lila msg 7168 31.10: «элементы UI не перекрывают картины, особенно изображения Божеств» — peek kartē ✕ stāv joslā virs bildes: ✕ ∩ bilde = 0 px (iPhone 14 + dators, diena + nakts), bilde neapgriezta, ✕ bez diska",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s128", file="suites/s128_sections_scale_v61.py", title="V61 Враджа Лила 31.10 (plāna 5. solis, msg 7167 «3 - 48», jautājumi 4, 5 «принять»): nodaļas sānu lauks datorā 48 px (planšete 24, telefons 16); sākumlapas un «Содержание» malas pēc skalas; naktī «Продолжить» = «Сохранение»; viens galvenais tumšais teksts (h2/h3 dienā neitrālāki, sēpijā siltāks)",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s127", file="suites/s127_window_master_v61.py", title="V61 Враджа Лила 30.10 (plāna 4. solis, jautājums 1 «согласен», jautājums 2 variants «А»): visi logi = viens meistarelements: viens rādiuss un viena ēna, krustiņš 44×44 apaļš, centrs 30/30, krusts 18 px 1:1 nesaspiests, viena krāsa; iekšējās malas pēc skalas (16; liels logs dators 24); «Аа» un valodu saraksts nemainīti",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s150", file="suites/s150_a112c_tulasi_worship.py", title="A112c Tulasi Sundari msg 179/181/183 05.11: nodala «Ежедневное поклонение Туласи» — «предлагают три предмета … по часовой стрелке», pasvārdiskais visām mantrām (ru-iast, en), EN nav stubs",
         devices=None, fast=True, server=False),
    dict(id="s155", file="suites/s155_tulasi_bullets_a112g.py", title="A112g Tulasi Sundari msg 7688-7697 06.11: «Ежедневное поклонение Туласи» — punkti «•» bez numuriem 1.1)–2.5), izsvītrotie vārdi noņemti, piezīme par rokām paliek (ru-iast, en)",
         devices=None, fast=True, server=False),
    dict(id="a112h", file="suites/s_a112h_tulasi_arati.py", title="A112h Tulasi Sundari bota msg 236-244 07.11: «Туласи-арати» — laiks 5:20, apvienots 1. punkts, izsvītrotie noņemti, упачары (дхупа/дипа/пушпа) rindās bez tabulas (ru-iast, en)",
         devices=None, fast=True, server=False),
    dict(id="a164", file="suites/s_a164_gaura_arati_bengali.py", title="A164 Satkirti msg 9139 18.12: «Шри Гаура-арати» — kā dzied bengāļi (dakhiṇe, nitāicānd, korena …) 14 vietās, visās valodās (sanskrit + wbw)",
         devices=None, fast=True, server=False),
    dict(id="a200", file="suites/s_a200_aparadha_shodhana_removed.py", title="A200 Satkirti msg 9656 24.12: «Молитвы о прощении оскорблений» — apakšsadaļa «Краткая молитва…» (aparādha-śodhana) izņemta, apakšvirsraksts bez -s (mantra), «Порядок арчаны» saite → aparādha-kṣamāpana, visās 12 valodās",
         devices=None, fast=True, server=False),
    dict(id="a203", file="suites/s_a203_prayers_forgiveness_quotes.py", title="A203 Satkirti msg 9789/9792/9795 25.12: «Молитвы о прощении оскорблений» — 2. citāts CA 10770 + lūgšana ŚB 10.47.63 (IAST + tulkojums, bez wbw/BBT), CA 4480 izņemts, transkripts",
         devices=None, fast=True, server=False),
    dict(id="a205", file="suites/s_a205_tulasi_arati_ca10898.py", title="A205 Satkirti msg 9818/9819 25.12: «Туласи-арати» → «Настроение Гурудева» — citāts CA 10898 (00:32:09), secība 3332, 895, 10898, 7603 (24а), transkripts",
         devices=None, fast=True, server=False),
    dict(id="a206", file="suites/s_a206_verse_before_quote.py", title="A206 Satkirti msg 9833 25.12: «Арчана Шри Гуру» (CA 6872) — pants Хари-бхакти-виласа 4.344 PIRMS Gurudeva vārdiem (verse.place=before, komponents + print/EPUB), CA 10770 pants joprojām pēc",
         devices=None, fast=True, server=False),
    dict(id="a206b", file="suites/s_a206b_verses_for_quotes.py", title="A206 2. daļa Satkirti msg 9824/9833 25.12: pie Gurudeva citātiem, kas balstās uz pantu, — pats pants (IAST + tulkojums + avots; verse var būt saraksts); Gurudeva teksti baits baitā nemainīti; moods.json + kods",
         devices=None, fast=True, server=False),
    dict(id="a211", file="suites/s_a211_prayers_forgiveness_mood.py", title="A211 Satkirti msg 9897 25.12: «Молитвы о прощении оскорблений» → «Настроение Гурудева» — 11 citāti (izņēmums > 6, S 9897/9927; tikai sevā-aparādha S 9931; nogludināts, noteikums 16): 5911, 578, 387, 567, 587, 3864, 7392, 8088, 734, 6505, 10770 (Uddhava pēdējais, 24а); pants pie 734; transkripti",
         devices=None, fast=True, server=False),
    dict(id="a212", file="suites/s_a212_smooth_quotes.py", title="A212 Satkirti msg 9916/9920/9923 25.12: «Настроение Гурудева» VISĀ grāmatā (EN/RU/ru-iast, arī turpmākie) — runa nogludināta («Стандарты» 16): nav (..), […], daudzpunktes, starpsaucienu, atkārtojumu, apraušanas; avots/CA nr/taimkods/secība/panti nemainīti pret «было»; ru = ru-iast; moods.json = grāmata",
         devices=None, fast=True, server=False),
    dict(id="a207", file="suites/s_a207_pranama_prayers.py", title="A207 Satkirti msg 9851 25.12: aparādha-kṣamāpana instrukcija izņemta no «Подношение махапрасада»; «Пранама» beigās padya-pañcaka + vijñapti-pañcaka (10 panti, IAST, tulkojumi, пословно)",
         devices=None, fast=True, server=False),
    dict(id="a215", file="suites/s_a215_puspanjali_before_arati.py", title="A215 Satkirti msg 10005/10008/10011/10016 25.12: pirms 4:30 / 12:30 / 7:00 arati instrukcija — puṣpāñjali + eṣa puṣpāñjaliḥ + mūla-mantra; bez ziediem — ūdens no pañca-pātra, meditējot uz ziediem, vai garīgi (3 vietas, 3 valodas)",
         devices=None, fast=True, server=False),
    dict(id="a229", file="suites/s_a229_brahma_numbers.py", title="A229 Satkirti 27.12 (balss): «Брахма-самхита» — numerācija kā «Ямунаштака»: nav «Текст N»/«Text N» rindu, virs panta skaitlis 1, 29–56 (verse num, nodaļa numbered), PDF/EPUB lieto to pašu",
         devices=None, fast=True, server=False),
    dict(id="a264b", file="suites/s_a264b_print_verse_numbers.py", title="A264b Satkirti msg 11507 29.12: «Я не вижу нумерации стихов… как Брахма-самхита, как все наши стихи» — drukā/EPUB numuri virs pantiem visās section.numbered nodaļās (Ямунаштака, Брахма-самхита 1, 29–56, Пуруша-сукта, Мангалачарана Гурудева) kā lietotnē",
         devices=None, fast=True, server=False),
    dict(id="a264", file="suites/s_a264_purusha_sukta.py", title="A264 Satkirti (balss) 29.12: «Пуруша-сукта» pēc «Брахма-самхита» (Арати), tādā pašā veidā — 16 panti Ṛg-vēdas secībā ar «пословно» un literāro tulkojumu no «Арчана-дипика» (RU, EN); numurēta nodaļa 1–16, wbw pēc BBT parauga",
         devices=None, fast=True, server=False),
    dict(id="a223", file="suites/s_a223_brahma_samhita.py", title="A223 Satkirti msg 10196/10197 26.12: «Брахма-самхита» pēc «Ямунаштака», pirms «Мангалачарана Гурудева»; 56. pants — viens pants, 8 rindas; wbw/translation; bez kirilicas sanskrita",
         devices=None, fast=True, server=False),
    dict(id="a234", file="suites/s_a234_plain_sanskrit_words.py", title="A234 Satkirti msg 10651 27.12 + 10849 28.12: «Жирные слова убирай везде в текстах» — ⟦…⟧ vārdi teikumos = parasts teksts (svars, krāsa, gaišā + nakts tēma); treknraksts paliek mantrām un saraksta rindas sākuma nosaukumam",
         devices=["pixel7"], fast=True, fast_devices=["pixel7"]),
    dict(id="a242", file="suites/s_a242_print_no_wbw.py", title="A242 Satkirti msg 10923 28.12: «в книге пословного перевода не надо» — drukas PDF bez vārdu tulkojumiem; literārie paliek; EPUB nemainīts",
         devices=None, fast=True, server=False),
    dict(id="a240", file="suites/s_a240_explanations.py", title="A240 Satkirti msg 10897 28.12 (balss): offering-bhoga 7.8 «Завершение» beidzas ar «Вымойте тарелки»; jauna 7.9 «Пояснения» — 8 rindas burtiski, katra rindkopa vienā plūstošā rindā (bez •, bez nobīdes, vienāds x), nosaukums trekns teksta krāsā; 412 px + iPad 820×1180, gaišā + nakts",
         devices=["pixel7", "ipad-portrait"], fast=True, fast_devices=["pixel7"]),
    dict(id="a250", file="suites/s_a250_centred_titles_bold_slokas.py", title="A250 Satkirti msg 10992/10995/11013/11018 28.12: nodaļu/apakšnodaļu nosaukumi ar numuru lasīšanas lapā un drukas PDF/EPUB centrā; visas šlokas un mantras treknas (700) un pamatteksta krāsā (gaišajā #1a1a1a), kreisajā pusē",
         devices=["pixel7"], fast=True, fast_devices=["pixel7"]),
    dict(id="a231", file="suites/s_a231_ty_vy.py", title="A231 Satkirti msg 10645/10646 27.12: «когда сказано „всем“, конечно, просится „вы“… Не „в Врадже“, а „во Врадже“» — «Эпиграф» CA 137, «Главное поклонение…» CA 4139, «Заключение»: «ты» → «вы»; «в Враджа-мандале» → «во …»; RU + ru-iast + avoti",
         devices=None, fast=True, server=False),
    dict(id="a235", file="suites/s_a235_predlozhenie_bhogi.py", title="A235 Satkirti msg 10856/10859 28.12: «Порядок подношения бхоги» → «Порядок предложения бхоги»; «Пишем „предложение бхоги“» — RU + ru-iast + avoti",
         devices=None, fast=True, server=False),
    dict(id="a236", file="suites/s_a236_apavitra_translation.py", title="A236 Satkirti msg 10866 28.12: «у тебя только пословный, а нету перевода. Почему?» — pants «oṁ apavitraḥ pavitro vā…» preparation: translation (en, ru, ru-iast)",
         devices=None, fast=True, server=False),
    dict(id="a237", file="suites/s_a237_mood_count.py", title="A237 Satkirti msg 10874 28.12: «Настроение Гурудева» — число цитат на кнопке и в шапке окна и при одной цитате («· 1»)",
         devices=["pixel7"], fast=True),
    dict(id="a306", file="suites/s_a306_mood_retelling.py", title="A306 + A307 Satkirti msg 12544/12568/12574 31.12: nodaļu 7 un 9 sākumā logs «Настроение Гурудева» (pārstāsts), citāti pa apakšnodaļām (7.4=2, 7.5=2, 7.7=5 (A322), 9.3=5), visi citātu logi «Цитаты Гурудева · N», poga vienā rindā 360/412/820 px, saglabātie izcēlumi atrodami jaunajā vietā",
         devices=["pixel7", "iphone14", "ipad-portrait", "desktop"], fast=True, fast_devices=["pixel7"], timeout_fast=900),  # S 12630, 12634: Android, iPhone, iPad, dators; 16 nodaļas × 2 valodas pixel7 367 s (a306-t4) — tehniskais slieksnis Lipikāra, nav S noteikums
    dict(id="a309", file="suites/s_a309_toc_home.py", title="A309 Satkirti msg 12598/12609/12612/12621/12630: satura paneļa galva «Обложка» (viens pieskāriens), pirmā rinda «В начало» — 1. pieskāriens sakļauj un izceļ tikai to (panelis un URL paliek, bez vēstures ieraksta), 2. aizver paneli un atver obложку; izvēršana noņem izcēlumu; no jauna atvērts panelis — izcēlums lasītāja vietā; Android, iPhone, iPad, dators",
         devices=["pixel7", "iphone14", "ipad-portrait", "ipad-landscape", "desktop"], fast=True, fast_devices=["pixel7", "iphone14"]),
    dict(id="a325", file="suites/s_a325_sidebar_head.py", title="A325 Satkirti msg 12933/12952/12957: kreisā paneļa galva — augšējā rindā pa kreisi ⌂ «В начало» (tas pats fonts kā pārējām rindām, bez rindas zem cilnēm), pa labi «Свернуть» (✕ vietā; aizver paneli, lasītājs paliek); «Обложка» galvā nav; pieskāriena laukumi; «В начало» no «Закладки»/«Заметки»/ar meklēšanu; visas valodas 360 px",
         devices=["pixel7", "iphone14", "ipad-portrait", "desktop"], fast=True, fast_devices=["pixel7", "iphone14"]),
    dict(id="a255", file="suites/s_a255_lampada.py", title="A255 Satkirti 27.12 msg 11211: «Упачара: не лампа, а лампада» — ru un ru-iast bez formas «лампа/лампу/лампы/лампой», visur «лампада» pareizā locījumā",
         devices=None, fast=True, server=False),
    dict(id="a256", file="suites/s_a256_greeting_deities.py", title="A256 Satkirti msg 11223: «Надо писать «Приветствие божеств»» — 2.6 virsraksts ru un ru-iast «Шрингара-арати — приветствие Божеств»",
         devices=None, fast=True, server=False),
    dict(id="a257", file="suites/s_a257_bhoga_bell.py", title="A257 Satkirti msg 11251–11271 29.12: 7. nodaļa «Предложение бхоги» — 9 izmaiņas (asana (коврике), bloks «звоня в колокольчик», 7.1 ūdens no panča-patras, 7.1/7.3/7.8 «Звоня в колокольчик, …», 7.4 bloks izņemts, 7.5 bez apļveida kustībām, 7.9 secība un «Их три.») ru, ru-iast, en",
         devices=None, fast=True, server=False),
    dict(id="a258", file="suites/s_a258_sprinkle_thread.py", title="A258 Satkirti msg 11276/11281 29.12: 7.5 apslacināšana — vīrieši ar brāhmaṇa vītni to uztin labās rokas īkšķim; maza čaula (śaṅkha) vai karotīte no pañca-pātra; ru, ru-iast, en",
         devices=None, fast=True, server=False),
    dict(id="a283", file="suites/s_a283_bhoga_prep_two_lines.py", title="A283 Satkirti msg 11710 30.12: 7.1 «Подготовка» — «прочитайте мантру очищения» un «Произнося три раза «ш́рӣ виш̣н̣у», окропите голову водой»; ru, ru-iast, en",
         devices=None, fast=True, server=False),
    dict(id="a282", file="suites/s_a282_bhoga_two_pictures.py", title="A282 Satkirti msg 11734 30.12: 7.1 «Подготовка» — divi zīmējumi (plauksta pie sirds, piles uz galvas; 1086×1448) jauni faili, alt, width/height, webp; ru, ru-iast, en",
         devices=None, fast=True, server=False),
    dict(id="a265", file="suites/s_a265_mood_vaidhi_clean.py", title="A265 (KSV) Satkirti msg 11467 29.12: «Порядок арчаны», «Настроение Гурудева», 1. citāts (CA 1940) — bez panta CC Madhya 8.69 (nānopacāra…, Rāmānanda Rāya) un bez atkārtotā «Vaidhi-bhakti.» / «Вайдхи-бхакти.»; otrais citāts (CA 7972) un avoti paliek; ru, ru-iast, en + moods.json",
         devices=None, fast=True, server=False),
    dict(id="a270", file="suites/s_a270_snana_srivasa_purusa_sukta.py", title="A270 Satkirti msg 11492 29.12: 5.8 «Снана (омовение)» — «Настроение Гурудева»: CA 3047 (Śrīvāsa Ṭhākura: «Bring water for abhiṣeka»… Puruṣa-sūkta), pilns fragments bez panta; ru, ru-iast, en + moods.json + transkripta lappuse",
         devices=None, fast=True, server=False),
    dict(id="a269", file="suites/s_a269_panchamrita_manah_siksa.py", title="A269 Satkirti msg 11487/11490 29.12: 9.3 «Порядок проведения омовения абхишека» — «Настроение Гурудева»: Manaḥ-śikṣā 11 (pañcāmṛta: arcana, saṅkīrtana, dhyāna, śravaṇa, nati) + CA 9910 (00:30:52) pilnā rindkopa; pants no GVP izdevuma; ru-iast, en + moods.json + transkripta lappuse",
         devices=None, fast=True, server=False),
    dict(id="a268", file="suites/s_a268_maha_abhiseka_lalana.py", title="A268 Satkirti msg 11482/11485 29.12: 9. nod. «Маха-абхишека», «Настроение Гурудева» — ceturtais citāts CA 10200 (lālanecchā — Kṛṣṇa patīk, ka Viņu lutina), pēdējais; skaitītājs «· 4»; ru, ru-iast, en + moods.json + transkripta lappuse",
         devices=None, fast=True, server=False),
    dict(id="a267", file="suites/s_a267_predlozhenie_actions.py", title="A267 Satkirti msg 11475 29.12: «везде пишем «предложение»» — «подношение» kā darbība → «предложение» (27 vietas: nosaukumi 5.17/завтрака/сандхья/ратри, soļi, Gurudeva citātu tulkojumi, wbw); priekšmets/vēstules/svāhā paliek; ru, ru-iast + moods.json + ch99 avots; EN nemainās",
         devices=None, fast=True, server=False),
    dict(id="a266", file="suites/s_a266_maha_prasada_mood.py", title="A266 Satkirti msg 11470 29.12: 5.17 «Подношение махапрасада», «Настроение Гурудева» — pirmais citāts (CA 49 + pants CC Madhya 8.248) izņemts pilnībā; paliek tikai CA 6028 «Уччхишта означает остатки» kā vienīgais galvenais citāts; ru-iast translation: «śrī-rūpa-mañjarī-karārcita-pāda-padma» IAST; ru, ru-iast, en + moods.json",
         devices=None, fast=True, server=False),
    dict(id="a247", file="suites/s_a247_print_9pt.py", title="A247 Satkirti msg 12058 31.12: «всю книгу нашу на девять пунктов… все девять пунктов — это стандарт» — drukas PDF pamatteksts 9 pt (CSS: html 9pt, vāks ≤ teksta lauks, table.dt zoom); ar PDF ceļu — izmērs, lapa A5, vāks, teksts lauka robežās",
         devices=None, fast=True, server=False),
    dict(id="a311", file="suites/s_a311_print_quote_refs.py", title="A311 nakts audits 01.01.2027 (tehnisks, nav S noteikums): drukas PDF un EPUB (ru-iast, en; druka visos --quotes režīmos) — atsauces «см. «Настроение Гурудева»» (14 datos + pielikuma ievads) ved uz to, kas formātā ir: rāmis «Слова Гурудева» un/vai pielikums «Цитаты Гурудева», pēc tā, kur minētā lekcija tiešām ir; bez pielikuma — atsauces uz to nav",
         devices=None, fast=True, server=False),
    dict(id="a293", file="suites/s_a293_print_typo.py", title="A293 Satkirti msg 12069 31.12: drukas PDF — mīkstie pārnesumi pamattekstā (ne mantrās/IAST/virsrakstos/saturā), mantras 9,5–10 pt, ievadnodaļās un noslēgumā rindkopu atkāpe 4 mm bez atstarpes; ar PDF ceļu — U+00AD nav teksta slānī, lappuse nebeidzas ar pārnesumu",
         devices=None, fast=True, server=False),
    dict(id="a294", file="suites/s_a294_bhoga_text_fixes.py", title="A294 Satkirti msg 12230 31.12: 7. nodaļa «Предложение бхоги» — 10 teksta labojumi (ievads, 7.4, 7.5, 7.6, 7.8, 7.9) ru un ru-iast, en 4/6/8; 7.7 nemainīts; retell prefiksi atrodas",
         devices=None, fast=True, server=False),
    dict(id="a259", file="suites/s_a259_pujari_sheet.py", title="A259 Satkirti msg 11364/11367 29.12: 7.10 «Памятка пуджари» (checklist bloki) — 7. nodaļas pēdējā apakšnodaļa pēc lapas v13: 6 daļas, mantras (burts burtā kā 7.1–7.8), darbības, 3×/1×/8×/10×, beigu «× — …»; ru, ru-iast, en («Pūjārī’s Quick Reference»); lietotne un PDF/EPUB",
         devices=None, fast=True, server=False),
    dict(id="a299", file="suites/s_a299_pujari_sheet_short.py", title="А299 Satkirti msg 12305 31.12: 7.10 «Памятка пуджари — полная» + jauna pēdējā 7.11 «Памятка пуджари — короткая» (checklist compact, sešas rindas burtiski pēc v10; sadaļas nosaukums trekns kursīvs, teksts 400, «·», bez lodītēm); ru, ru-iast, en; lietotne, druka, EPUB",
         devices=None, fast=True, server=False),
    dict(id="a299b", file="suites/s_a299b_pujari_title_colour.py", title="А299b Satkirti msg 12358/12363 31.12: «Памятка пуджари» (7.10 полная, 7.11 короткая) — названия шести частей тем же цветом, что номер подглавы (7.10., 7.11.); приложение (--ap-num, все темы), печать и EPUB (.num)",
         devices=None, fast=True, server=False),
    dict(id="a259c", file="suites/s_a259c_pujari_app_only.py", title="А259c Satkirti msg 12394 31.12: «Эти памятки в книгу не включаем. В приложение включаем» — 7.10 un 7.11 (appOnly) tikai lietotnē, ne PDF/EPUB (ru, ru-iast, en); lietotnē pilnajā kartītē viena atstarpe starp visām darbībām (S drukas paraugs 2,1 mm)",
         devices=None, fast=True, server=False),
    dict(id="a303", file="suites/s_a303_bhoga_prep_obeisance.py", title="A303 Satkirti msg 12441/12445 31.12: 7.1 «Подготовка» — jaunas rindas «Совершите поклон перед входом в комнату Божеств.» + «Очистите руки водой из панча-патры.», «Очистите колокольчик водой…» (ru, ru-iast, en)",
         devices=None, fast=True, server=False),
    dict(id="a304", file="suites/s_a304_explanations_rules.py", title="A304 Satkirti msg 12455/12469 31.12: 7. nodaļas ievada 4 vispārīgie noteikumi → 7.9 «Пояснения» beigās (bullet-list dot, pēc vārdnīcas atstarpe); ru, ru-iast, en; lietotne, druka, EPUB",
         devices=None, fast=True, server=False),
    dict(id="a305", file="suites/s_a305_short_sheet_pranama.py", title="A305 Satkirti msg 12476 31.12: 7.11 «Памятка пуджари — короткая», «Подготовка» — praṇāma pēc mānasa-snāna (ru, ru-iast, en); pilnā 7.10 nemainīta",
         devices=None, fast=True, server=False),
    dict(id="a305c", file="suites/s_a305c_hands_over_offering.py", title="A305c Satkirti msg 12499/12503 31.12: 7.5 — Rasamritas zīmējums «Пуджари держит руки над подношением» tūlīt aiz instrukcijas, paraksts «повторите гопала-мантру восемь раз» (ru, ru-iast, en); druka 78 mm, lietotne",
         devices=None, fast=True, server=False),
    dict(id="a328", file="suites/s_a328_bhoga_two_pictures.py", title="A328 Satkirti msg 13022 01.01: 7.5 — 07 zīmējums «руки над подношением» aizstāts (jauns nosaukums), jauns 08 «раковина» aiz «…туласи и водой», paraksti RU/EN, druka; attēli ielādējas telefonā/iPad/datorā",
         devices=["iphone14", "pixel7", "ipad-portrait", "desktop"], fast=True),
    dict(id="a254", file="suites/s_a254_round_brackets.py", title="A254 Satkirti msg 11201/11204: «нужно унифицировать всё в скобки или квадрат» — paskaidrojumi, norādījumi un avotu norādes apaļajās iekavās; kvadrātiekavas tikai tulkotāja iespraudumiem pantu/lūgšanu tulkojumos un citātos (ru, ru-iast, en)",
         devices=None, fast=True, server=False),
    dict(id="a250f", file="suites/s_a250f_neutral_titles.py", title="A250f Satkirti msg 11081-11084 28.12: apakšnodaļu nosaukumi neitrāli (7.6 «После предложения Господу», 7.7 «Предложение махапрасада», EN; «Омовение»), id nemainīti",
         devices=None, fast=True, server=False),
    dict(id="a95", file="suites/s_a95_bhoga_offering.py", title="A95 Satkirti msg 10431 26.12: «Порядок подношения бхоги» pēc galīgās versijas — 42 soļi (A303), mantras, sadaļas 7.2–7.9 (bez numuriem), vārdu tabula, «Настроение Гурудева» 13 citāti nemainīti pa sadaļām, EN tikpat soļu, citās valodās nemainīta",
         devices=None, fast=True, server=False),
    dict(id="s146", file="suites/s146_a143_tone_arrows.py", title="A143 Satkirti msg 7447–7450 04.11: bultas pie pantiem, kas dziedami citā tonī (Maṅgala-ārati 2,4,6,8 ↑; 5,7,9 →; Vibhāvarī-śeṣa 3,5,7 ↑) + «jaya jaya paurṇamāsī, ābhīra-nāgarī» visās valodās",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s142", file="suites/s142_mangalacarana_two_slokas_removed.py", title="A140 Satkirti msg 7403 03.11 (A133 «Убрать»): «Мангалачарана» — pranāmā Bhaktiprajñāna Keśava divas lieka šlokas (gaurāśraya-vigrahāya…, prabhupādāntaraṅgāya…) izņemtas visās valodās; šlokas 9–10 paliek",
         devices=None, fast=True, server=False),
    dict(id="s159", file="suites/s159_forward_after_back_real_tap_v87e.py", title="V87e Vraja Lila msg 7789 Nr.3 B: pec «nazad» izvelne atvera virs iepriekseja lapas, ISTS tap uz «Vperyod» aizver izvelni un atver pameto lapu, «Vernutsya» atpakal (iphone14, pixel7, ipad, desktop; bez pieskariena lapas videm)",
         devices=["iphone14", "pixel7", "ipad-portrait", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s162", file="suites/s162_selection_system_v90.py", title="V90 Vraja Lila msg 7939/7945 (variants D): gramatas CSS nepārdefine ::selection - teksta iezimesanas krasa pirms krasas izveles ir sistemas (ka iPhone), musu krasa tikai pec izveles (day + night; iphone14, pixel7, desktop)",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["pixel7"]),
    dict(id="s161", file="suites/s161_note_card_v91.py", title="V91 Vraja Lila msg 2841/7933/7934/7940 (variants A3): piezimes kartite sanu panelī rada TIKAI piezimes tekstu (bez nodalas/vietas rindas), piezime bez teksta - iezimetais teksts ka nosaukums, apgriezums lidz 3 rindam ar «…», datums paliek (iphone14, pixel7, desktop)",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["pixel7"]),
    dict(id="s164", file="suites/s164_menu_lands_at_start_v93.py", title="V93 Vraja Lila msg 7942/7953/7955: katrs satura raditaja ieraksts (visas nodalas un apaksnodalas, en un ru-iast, Lapas un Lenta) atver TIESI izveletas nodalas/apaksnodalas sakumu (pixel7, s23fe, iphone14, desktop)",
         devices=["pixel7", "s23fe", "iphone14", "desktop"], fast=False, timeout_fast=1800),  # pre-push (mainīts tests) 1 ierīce ~22 min (s164-pre-pixel7c 09.11); fast 280 s nepietiek — push-s164c 15.11
    dict(id="s165", file="suites/s165_no_horizontal_overflow_v94.py", title="V94 Vraja Lila msg 7952: telefona lapas platums fiksets - ne viena lapa (en, ru-iast; Lapas/Lenta; Aa parasts un lielakais) nav platāka par ekranu un rindkopa nepaplasina .app-main sāņus (pixel7, s23fe, iphone14)",
         devices=["pixel7", "s23fe", "iphone14"], fast=False),  # tikai pilnajā režīmā: pre-push pixel7 TIMEOUT 600 s/560 s (push-v94c 10.11, 21 pārbaude); V94 pārbaudīts s165-post 384/384 un pēc izlaiduma pret LIVE
    dict(id="s163", file="suites/s163_selection_menu_across_sections_v92.py", title="V92 Vraja Lila 09.11 msg 2850/2851: paplasinot iezimejumu uz citu sadalu, piezimju izvelne nepazud — paliek, ar skaidrojumu, krasas un Zametka neaktivas, Kopet strada (iphone14, pixel7, ipad, desktop)",
         devices=["iphone14", "pixel7", "ipad-portrait", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s160", file="suites/s160_menu_path_v89.py", title="V89 Vraja Lila msg 7859 (V85b izvele 1A 2B 3A 4C 5B): izvelne izcel nodalu un apaksnodalu, nodalas izvele ar bultinu ieraksta celaa, sadalas atversana neraksta vesture, pogas nekluust pelekas + īss indikators, lasot ar ritinasanu izvelne rada nodalu un apaksnodalu (iphone14, pixel7, ipad, desktop)",
         devices=["iphone14", "pixel7", "ipad-portrait", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s156", file="suites/s156_panel_in_menu_v82.py", title="V82 Vraja Lila msg 7768/7769: apaksejais panelis «Vernutsya / Vperyod» paliek redzams un aktivs ar atvertu izvelni (variants A), «Vernutsya» aizver izvelni un dara soli, pec izvelnes izveles «Vernutsya» neatver izvelni, pec soļa josla paliek lidz ritinasanai/klikskim",
         devices=["iphone14", "pixel7", "ipad-portrait", "ipad-landscape", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s155", file="suites/s155_cover_tap_chapter_end_cards_v81.py", title="V81 Vraja Lila msg 7729: apvalka pieskariens atver Epigrafu ar fade (ihsta poga), nodalu beigu kartites Pred. / Sled. glava (16/13 px, 323 px datora, fiksetas virs paneļa, paradas beigas), viena poga nestiepta",
         devices=["iphone14", "pixel7", "desktop", "ipad-portrait"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s154", file="suites/s154_prev_next_chapter_labels_v80.py", title="V80 Vraja Lila msg 7676: apaksejais panelis «Pred. glava» / «Sled. glava» (EN Prev chapter / Next chapter); bultas un uzvedba nemainas",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14"]),
    dict(id="s153", file="suites/s153_file_menu_labels_v78.py", title="V78 Vraja Lila msg 7621-7623: piezimju izvelne bez «Copy as text»; EN Download bookmarks/notes + Load from a file abas sadalas; RU Skachat zakladki/zametki + Zagruzit iz fayla",
         devices=None, fast=True, server=False),
    dict(id="s152", file="suites/s152_note_modal.py", title="V76 Vraja Lila 04.11 msg 7553: loga Zametka overlay + lapas ritinasanas bloketana, garam citatam citata nav, saglabatas piezimes popovers ta pasa platuma kaa logs, centrets, 3 pogas pa visu platumu",
         devices=["iphone14", "pixel7"], fast=True, fast_devices=["pixel7"]),
    dict(id="s151", file="suites/s151_bookmarks_file.py", title="V73 Vraja Lila msg 2415 + 7546: gramatzimju fails (Skachat / Zagruzit zakladki): eksports ar nosaukumu/citatu, imports aizstaj visas, nezinama vieta izlaista + ne najdeno: N, atrade pec nosaukuma, poga vieta ka piezimem",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["pixel7"]),
    dict(id="s147", file="suites/s147_v72_note_keyboard_panel_close.py", title="V72 Vraja Lila 04.11 msg 2406-2407 + 2409: loga Zametka virs tastaturas (visualViewport), sanu panelis aizveras pec gramatzimes/piezimes uzspiesanas",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["pixel7"]),
    dict(id="s143", file="suites/s143_highlights_notes_v71.py", title="V71 Vraja Lila 04.11 msg 2360/2362 (utverzhdayu; v fayl tolko zametki): teksta iezimesana (4 kraasas, izvelne, Zametka, Kopet), cilne Zametki (3 cilnes, filtri, meklesana, pavilksana), eksports/imports tikai piezimes; 3 temas",
         devices=["iphone14", "pixel7", "ipad-portrait", "desktop"], fast=True, fast_devices=["pixel7"]),
    dict(id="s141", file="suites/s141_image_modal_close_v69.py", title="V69 Vraja Lila msg 7394: attēla skaidrojuma logā krustiņš VIENMĒR virs attēla (labajā pusē), nekad zem; logs un krustiņš pilnībā ekrānā, neko nepārklāj, nospiežams; iPhone SE/14, Pixel, iPad (2), dators, Mac Safari",
         devices=["iphone-se", "iphone14", "pixel7", "ipad-portrait", "ipad-landscape", "desktop", "mac-safari"], fast=True, fast_devices=["pixel7"]),
    dict(id="s139", file="suites/s139_cover_centered_v67.py", title="V67 Vraja Lila msg 7365: vāks (+ karte zem tā: saglabāšana / grāmata saglabāta / «Продолжить») vertikāli centrā starp augšējo un apakšējo joslu, vāka augša nekad zem augšējās joslas; iPhone, Pixel, iPad, dators, Mac Safari",
         devices=["iphone14", "pixel7", "ipad-portrait", "desktop", "mac-safari"], fast=True, fast_devices=["pixel7"]),
    dict(id="s138", file="suites/s138_bookmark_reorder_v66.py", title="V66 Vraja Lila msg 7316: «Закладки» - ilga nospiesana pacel kartiti (ramis --ap-gold), vilksana maina secibu, seciba saglabajas; rokturis 6 punkti pirms nosaukuma, bez keksisiem/hairline, radiuss 10 px (--ds-radius-card); tastatura; 3 temas",
         devices=["pixel7", "iphone14", "ipad-portrait", "desktop", "mac-safari"], fast=True, fast_devices=["pixel7"]),
    dict(id="s136", file="suites/s136_token_autofix_v61s8.py", title="V61 Vraja Lila solis 8 (msg 7207, 7250 «автоматически на ближайший токен», 7251 «до и после»; bot msg 2132): token_guard --fix aizstāj jaunu cietu vērtību ar tuvāko tokenu (krāsa/atstarpe/rādiuss), bāze un izņēmumi neaiztikti, bez tokena grupā — bloķē; atskaite «до / после» ar заметно/мелко + selektors; TOKEN_FIX ZAMETNO",
         devices=None, fast=True, server=False),
    dict(id="s137", file="suites/s137_gurudeva_mangalacarana_a137.py", title="A137 Satkirti msg 7293 (02.11): chapter «Мангалачарана Гурудева» after «Ямунаштака» (8 verses in order, «пословно», 7th «Дополнительный стих на Картику»); «Картика» without «Дамодара-дхьяна»; datu pārbaude",
         devices=["desktop"], fast=True, fast_devices=["desktop"]),
    dict(id="s140", file="suites/s140_lang_hover_v68.py", title="V68 Vraja Lila msg 7392/7393 (03.11): valodu izvēlnē hover uz neizvēlētās valodas = tikai bold, fons nemainās; izvēlētajai fons + ✓; tālruņos nekas nemainās (desktop + mac-safari + pixel7 + iphone14)",
         devices=["desktop", "mac-safari", "pixel7", "iphone14"], fast=True, fast_devices=["desktop"]),
    dict(id="s133", file="suites/s133_lang_switch_keeps_place_v65.py", title="V65 Vraja Lila msg 7218 (01.11): valodas maiņa («Аа» izvēlne) patur to pašu nodaļu, apakšnodaļu un vietu tajā (en <-> ru-iast, «Листать» + «Прокручивать», tālrunis + dators)",
         devices=["pixel7", "iphone14", "desktop"], fast=True, fast_devices=["pixel7"]),
    dict(id="s132", file="suites/s132_window_close_v63.py", title="V63 Vraja Lila (msg 1983, 1948; gl.13 review 01.11): ✕ line 1.5 (token --window-close-stroke) in all 4 windows; hover and press = --surface-hover in light/sepia/night; night contrast >= 3:1",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s131", file="suites/s131_search_radius_focus_v62.py", title="V62 Vraja Lila 01.11 msg 7208 «строка поиска при нажатии не должна менять радиус углов» (7210: рамка толще — окей): search/bookmark name field - stūru rādiuss fokusā/pieskārienā = bez fokusa, biezāks rāmis paliek; iPhone + desktop, 3 tēmas",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s130", file="suites/s130_token_guard_v61.py", title="V61 Vraja Lila solis 6 (msg 1920, 30.10; msg 7164, 31.10): token_guard - jaunas cietas vērtības ārpus tokeniem = tikai BRĪDINĀJUMS (qa/token_guard.py + bāze), neloķē; --strict vēlāk",
         devices=None, fast=True, server=False),
    dict(id="s126", file="suites/s126_spacing_tokens_v61.py", title="V61 Враджа Лила 31.10 02:52 (plāna 2. solis; atbildes 7, 8, 9 ✔): atstarpju skala 4·8·12·16·24·32 (+48) un lomas = tokeni vienā vietā (tokens.css); 33 esošās vērtības lasa tokenus ar to pašu px; zelts viens vārds --accent; scrim/44 px/150-220 ms tokeni; 3 miruši tokeni pieslēgti, 3 dzēsti; redzamas izmaiņas 0",
         devices=None, fast=True, server=False),
    dict(id="s125", file="suites/s125_night_hover_one_shade_v61.py", title="V61 Враджа Лила 30.10 15:22 «вопрос 3 - принимаю»: naktī VIENS hover tonis rgb(46,39,31) (--surface-hover) rindai «Содержание», izvēlnes krustiņam un pogai «Аа» (teksts >= 4.5:1); gaišā un sēpijas tēma nemainīta",
         devices=["desktop"], fast=True, fast_devices=["desktop"]),
    dict(id="s124", file="suites/s124_token_aliases_v56.py", title="V56 Враджа Лила 30.10 (решение 7 «постепенно»): DS lomu nosaukumi (--accent, --surface-page, --text-primary, --line-hairline, --highlight-* …) = aliasi dzīvajiem tokeniem tokens.css; 36 pāri (--line-hairline kopš V61 Q8 ir avots, s126 E), viena vērtība baltajā/sēpijas/nakts tēmā (vizuālās izmaiņas 0)",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14"]),
    dict(id="s123", file="suites/s123_portrait_gold_v56.py", title="V56 Враджа Лила 30.10 «8) в единое золото»: Parampara portretu rāmju līniju krāsa datos (manifests, check.json, ģenerators) = var(--ap-gold), nav #8B6508/#D4A843; lietotnē rāmis zīmēts ar tēmas zeltu (#965700 / nakts #E3A03C)",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14"]),
    dict(id="s122", file="suites/s122_band_radius_v56.py", title="V56 Враджа Лила 30.10 13:09 «пример 1 — 6px»: visu izceltās rindas joslu stūru radiuss = 6 px (saraksts, tilaka saraksts, teksta josla, zebra), citi radiusi nemainīti",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14"]),
    dict(id="s121", file="suites/s121_yamunastaka_chapter_a127.py", title="A127 S msg 6961: «Арати» — «Джхулана-ятра» pirms «Ямунаштака» (Содержание 25/26); «Ямунаштака» bez apakšnodaļas: nodaļa pati ir bhadžans (9 panti, numurēti 1–9, \"numbered\" nodaļas līmenī); nav «song-yamunastakam»",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14"]),
    dict(id="s99", file="suites/s99_one_gold_v47.py", title="V47 Vraja (nodots 22.10 22:31) «цвета варианта B не везде»: VIENS zelts — josla «Saving to your phone», ❀ starp pantiem un visi rotājumi = tokens --ap-gold (variants B) baltajā/sēpijas/nakts tēmā; vecais zelts (#D4A843/#B8860B/#8B6508/#E8B04A) nekur — computed visiem elementiem (vāks, Maṅgalācaraṇa, Парампара, Распорядок, stāvokļu zondes, transkripts) + ielādētais CSS + avoti",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s102", file="suites/s102_true_italic_v49.py", title="V49 Vraja 6363/6364 «big да»: Noto Serif ĪSTS kursīvs savā nogriezumā — kursīvos elementos (IAST pants, avots, RU sanskrits) ielādēts mūsu italic woff2, katra zīme no ielādētas italic sejas (Chromium: platformas fonts = Noto Serif Italic, ne sintētisks), Google Noto Serif netiek lejupielādēts; offline precache bez 8 Google rezerves failiem; kursīvā nogriezumā tās pašas zīmes, kas taisnajā, un visas grāmatas zīmes (fontTools)",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s103", file="suites/s103_legacy_cleanup_v50.py", title="V50 Vraja 6368/6369/6370 «почисти»: legacy tīrīšana — 2 neizmantotie attēli (conch-shankha, frame-red-cartouche) ārā no public/ (oriģināli archive/), neviens cits attēls neaiztikts; offline precache bez PNG/JPG kopijām attēliem, kurus lapas rāda WebP, un bez nenosauktiem attēliem (faili paliek public/); lapas tos neielādē, offline visi attēli no keša; dead code (INLINE_SA_*, htmlLangFor, .book-cover, --ds-radius-band, lieki export)",
         devices=["desktop", "iphone14"], fast=True, fast_devices=["desktop", "iphone14"]),
    dict(id="s98", file="suites/s98_hint_above_bottom_bar_v46.py", title="V46 Vraja 6321 «Tap empty space to show the menu» zem apakšējā paneļa: vienreizējais padoms VISĀ augstumā virs apakšējā paneļa (panelis ārā un paslēpts, katrā paneļa kustības kadrā), «Страницы» + «Лента», en «Maṅgalācaraṇa» + ru-iast; kustībā necaurspīdīgs («Solid while moving»)",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s96", file="suites/s96_bars_opaque_while_moving_v44.py", title="V44 Vraja 22.10 «фон панели полупрозрачный при выезде — сквозь Back/Forward просвечивает текст»: augšējā/apakšējā josla un «Содержание» katrā kustības kadrā NECAURSPĪDĪGAS (tikai transform, bez opacity), en «Maṅgalācaraṇa» + ru-iast",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s95", file="suites/s95_bookmark_autofill_v43.py", title="V43 Vraja 22.10 «autofill пока вижу»: grāmatzīmes lauks iOS neizskatās pēc kontakta — name/id bez domuzīmes un kontakta vārda (name=search), bez placeholder, autocomplete off, etiķete/virsraksts ar U+200D starp burtiem (lasāms teksts nemainīts); TIKAI atribūti — īstā iPhone pārbaude Vrajam",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14"]),
    dict(id="s93", file="suites/s93_one_focus_frame_v43.py", title="V43 Vraja 22.10 «двойные рамки всё ещё там (на поиске тоже)»: fokusā VIENA rāmja līnija visur (border+ring / border+outline nav), lauki (grāmatzīme, meklēšana) — viena zelta 2 px līnija; fokusa krāsa = --ap-gold (design-system --ds-focus)",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s94", file="suites/s94_panels_close_smooth_v43.py", title="V43 Vraja 22.10 «задвигаются обратно дёргано и мерцают»: joslas slēpjas ar to pašu transition kā parādās, viena virziena kustība; «Содержание» aizveras ar savu ap-menu-out (forwards, ease, 220 ms) un pazūd tikai PĒC animācijas beigām; apakšējā josla atgriežas vienreiz",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s46", file="suites/s46_l21_field.py", title="L21 lauks ap figūru (noteikums 105): ≥ 1,5 % ovāla platuma — 1,0 % un ārpus krīt, 1,6 % iet (temp kopijas)",
         devices=None, fast=True, server=False),
    dict(id="s134", file="suites/s134_a132_poslovno_bbt.py", title="A132 Satkirti msg 7224/7201/7194: pasāža vārdu tulkojumi 18 pantos BBT formā — 36 vecie ieraksti (pārnesti, garie, saplūdušie) vairs nav, nav atslēgas ar «-» beigās; RU + RU-IAST",
         devices=None, fast=True, server=False),
    dict(id="s108", file="suites/s108_a110_spelling_four_words.py", title="A110 Satkirti msg 6501/6502: rakstība viśrāma, vyajana, puṣpāṇi, nityānandāya visās valodās (Method of Worship 2); vecās formas nav, jaunās ir; viśramya nemainīts",
         devices=None, fast=True, server=False),
    dict(id="s107", file="suites/s107_edge_bars_stay_v55.py", title="V55 Vraja 1728/1730 «ВАЖНО»: nodaļas SĀKUMĀ un BEIGĀS (ritinot līdz malai) abas joslas izbrauc un PALIEK — 10× sākums un beigas, «Страницы» un «Лента», pirksts + inerce (garš metiens >1,5 s) + iPhone rubber-band",
         devices=["iphone14", "pixel7"], fast=False),
    dict(id="s21", file="suites/s21_offline_deploy.py", title="OFFLINE pēc jauna deploy: vecais kešs strādā līdz jaunais pilns",
         devices=["pixel7", "desktop"], fast=False, server=False),
    dict(id="s45", file="suites/s45_scroll_option.py", title="A89: «Аа» «Страницы / Лента» — noklusējums lapas, režīms saglabājas pēc pārlādes, pārslēdzot vieta nezūd",
         devices=["iphone14", "ipad-portrait", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s40", file="suites/s40_chapter_during_update.py", title="КСВ 15.10 iPad: grāmata saglabāta → jauns izlaidums, lēns tīkls → nodaļa ≤2 s, teksta labojums lejupielādē tikai mainīto",
         devices=["ipad-portrait", "iphone14"], fast=False, server=False),
    dict(id="s92", file="suites/s92_update_reaches_open_book.py", title="КСВ 22.10 iPad (S msg 6133 «не вижу Заключение»): saglabāta grāmata + jauns izlaidums, lēns tīkls (pirmais baits 4 s) → 2. reload / atvērta no jauna / atgriezta no fona rāda jauno versiju (≤60 s), negaidot visu lejupielādi",
         devices=["ipad-portrait"], fast=False, server=False),
    dict(id="s109", file="suites/s109_two_languages.py", title="S 23.10 Padomnieks 934–941 «Оставляю два языка: английский и русский… оставить версию с IAST»: valodu izvēlnē tikai English + Русский (ru-iast); /ru/… → /ru-iast/…, /de/ /lv/ /uk/… → angliski (hash saglabāts), saglabātā izņemtā valoda → en/ru-iast; izņemtās valodas nav būvētas (nav meklēšanas indeksa, nav offline), dati saglabāti",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s110", file="suites/s110_splash_logo_smaller_v53.py", title="V53 Vraja Lila msg 6433: заставка — красное лого на мобильной на 15 % меньше (200 → 170 px), по центру, neapgriezts, animācija nesalauzta; planšete/dators nemainīti (200 px)",
         devices=["iphone14", "pixel7", "ipad-portrait", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s111", file="suites/s111_night_tokens_v54.py", title="V54 Враджа Лила msg 1714 (DS V1.1 §7): ночью --ds-row-lit = --ap-band-toc; карточка «Saving to your phone» — только токены",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14", "desktop"]),
    dict(id="s112", file="suites/s112_numbered_verses_a120.py", title="A120 S msg 6787/6793/6803 «По середине строки над стихом жирную»: apakšnodaļā ar \"numbered\": true (Шри Дамодараштака) virs katra panta numurs 1…8 — centrā, trekns, ≈1,15×; A121 msg 6826: visas dziesmas ar ≥3 pantiem numurētas, ar 1–2 — ne (en, ru-iast)",
         devices=["iphone14", "pixel7", "desktop"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s113", file="suites/s113_arati_part_a121.py", title="A121 S msg 6811/6812/6817/6818/6824 + 6826 + 6828: раздел «Арати» (Мангала-арати, Раджа-бхога-арати, Гаура-арати, Картика, Ямунаштака, Джхулана-ятра); dziesmas ≥3 panti numurētas, 1–2 ne; «Джая-дхвани» bez перевода/пословно",
         devices=["iphone14", "desktop"], fast=True, fast_devices=["iphone14"]),
    dict(id="s114", file="suites/s114_en_songs_a123.py", title="A123 S msg 6848/6849 + «Стандарты» 79: EN — katrai «song-…» apakšnodaļai visi panti ar translation + wbw (7 ārati dziesmas, 61 pants); IAST = ru-iast; lietotnē katram pantam «word-by-word» + «translation»",
         devices=["iphone14"], fast=True, fast_devices=["iphone14"]),
    dict(id="s117", file="suites/s117_dash_render_v57.py", title="V57 Враджа Лила msg 1732/6487: «--» tekstā tiek RĀDĪTS kā «—» (visās valodās, renderējot); avota dati nemainīti; ⟦…⟧, URL un «a--b» neskarti; en + ru-iast nodaļās lietotnē",
         devices=["iphone14"], fast=True, fast_devices=["iphone14"]),
    dict(id="s116", file="suites/s116_lang_field_descender_v59.py", title="V59 Враджа Лила msg 1789 + 6650/6651: valodas laukā «Аа» panelī «English» nav apgriezts «g» (fonta kaste ietilpst apgriešanas kastē; line-height ≥ 1,3); iPhone + Pixel",
         devices=["iphone14", "pixel7"], fast=True, fast_devices=["iphone14", "pixel7"]),
    dict(id="s115", file="suites/s115_das_declension_a124.py", title="A124 S msg 6859 «бери за основу что-то самое авторитетное»: «дас» locījumi RU (Джаганнатхе дасу, Рагхунатхи даса, nav «дасы»), «Гауракишор…» bez defises (Песенник 2015, БР 2005); autora rinda «Кришнадас» paliek",
         devices=None, fast=True, server=False),
    dict(id="a294c", file="suites/s_a294c_russian_style_ch7.py", title="A294c 01.01.2027: 7.7 «раздать всем вайшнавам» (EN «distribute to all the Vaiṣṇavas»); «маха-прасад» vienā rakstībā (Vedabase RU, «Арчана-дипика» RU) — ru, ru-iast, pereskaz.ru, moods ru",
         devices=None, fast=True, server=False),
    dict(id="a314", file="suites/s_a314_sanskrit_gurudev_spelling.py", title="A314 01.01.2027 (S msg 12741/12747): «Гурудев» locījumi (nominatīvs Гурудев, nav «Гурудева,»/«Гурудеве»-datīvs/«Гурудевы»/«Гурудевой») + sanskrita vārdu rakstība kirilicā pēc Vedabase RU (BBT), tad «Арчана-дипика» — ru, ru-iast, pereskaz.ru, moods ru",
         devices=None, fast=True, server=False),
    dict(id="a316", file="suites/s_a316_aparadha_verse_split_app.py", title="A316 Satkirti msg 12823 01.01.2027: 10. nodaļa «Оскорбления», 4. pants (dubults «ajñānād… / sthitiḥ…») — LIETOTNĒ divas šlokas ar savu pa vārdiem un literāro tulkojumu (visas data/book*.json valodas; vārdi nemainīti, tikai sadalīti; lib/moodApp.mjs), drukas PDF/EPUB (ģeneratora izvade un rādītājs) NEMAINĀS — dubultais pants vienā blokā",
         devices=None, fast=True, server=False),
    dict(id="a322", file="suites/s_a322_maha_prasada_serve.py", title="A322 Satkirti msg 12872 01.01.2027: 7.7 «Предложение маха-прасада», «Настроение Гурудева» — pēdējais citāts CA 452 (01:20:29, «Мы служим маха-прасаду»), nogludināts (r.16), ru/ru-iast/en + moods.json + transkripta lappuse; pārstāsts nemainīts",
         devices=None, fast=True, server=False),
]


# Day release of book TEXT (Padomnieks 2026.10.23_1609, S msg 946 + Gurudas msg 952) — chosen only by
# --changed-from (or --suites s200 + QA_SECTIONS); never part of the full / fast lists.
NODALAS_SUITE = dict(id="s200", file="suites/s200_changed_sections.py",
                     title="S dienas izlaidums: mainītās sadaļas atveras, virsraksti/apakšnodaļas/teksts = dati, nekas neiziet ārā, attēli, bez kļūdām (iPhone 14, iPad, dators)",
                     devices=["iphone14", "ipad-portrait", "desktop"], fast=False,
                     fast_devices=["iphone14", "ipad-portrait", "desktop"])


def changed_plan(base):
    """(suite ids or None, why) for --changed-from: None = the unchanged --fast gate."""
    import changed  # qa/lib/changed.py
    r = changed.classify(qa.REPO, base)
    if r["mode"] != "nodalas":
        return None, r
    ids = ["lint"] + (["s200"] if r["sections"] else []) + r["suites"]
    # the Satkirti rule checks on the data (no browser) — cheap, so every day release keeps them
    ids += [s["id"] for s in SUITES if s["devices"] is None and not s.get("server", True) and s["fast"] and s["id"] != "lint"]
    seen = set()
    return [x for x in ids if not (x in seen or seen.add(x))], r


def load_rules():
    p = os.path.join(HERE, "likumi.json")
    return json.load(open(p, encoding="utf-8"))["rules"] if os.path.exists(p) else []


def matches(ref, suite, name):
    s, _, prefix = ref.partition(":")
    return s == suite and name.startswith(prefix)


def jobs_for(suites, mode_fast, dev_filter, split):
    jobs = []
    for s in suites:
        devs = s["devices"]
        if devs is not None:
            devs = [d for d in devs if (dev_filter is None or d in dev_filter)]
            if mode_fast and dev_filter is None:
                # fast_devices: a suite may run on more than the two phones in the pre-push run
                # (v7.5, КСВ 07.10: the Contents rules on phone + tablet + computer every push)
                devs = [d for d in devs if d in s.get("fast_devices", qa.FAST_DEVICES)]
            if not devs:
                continue
            groups = [[d] for d in devs] if split else [devs]
        else:
            groups = [None]
        for i, g in enumerate(groups):
            # One Contents mode (Satkirti 13.10.2026): the two-tap mode was
            # removed from the app, so nothing is run against it any more.
            for toc_mode in (("default",) if s["id"] in TOC_MODE_SUITES else (None,)):
                n_sh = 1 if os.environ.get("QA_NO_SHARDS") else (s.get("shards", {}).get(g[0], 1) if g and len(g) == 1 else 1)
                for k in range(n_sh):
                    sh = {"shard": f"{k}/{n_sh}"} if n_sh > 1 else {}
                    jobs.append(({**s, "toc_mode": toc_mode, **sh}, g, i == 0 and k == 0))
    return jobs


def kill_tree(pid):
    """Stop ONE process this run started, with its children, BY PID.
    Never by image name (taskkill /IM python.exe / Stop-Process -Name python* would stop
    other sessions' work on this computer — incident 06.10 21:28)."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        try:
            os.kill(pid, 9)
        except OSError:
            pass


def run_job(job, base, mode_fast, timeout):
    s, devs, first = job
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    env.pop("ONLY", None)
    if s.get("toc_mode"):
        env["QA_TOC_MODE"] = s["toc_mode"]
    else:
        env.pop("QA_TOC_MODE", None)
    if devs:
        env["QA_DEVICES"] = ",".join(devs)
    if mode_fast:
        env["QA_FAST"] = "1"
        env.update(s.get("env_fast", {}))
    if s.get("shard"):
        env["QA_SHARD"] = s["shard"]
    if not first:
        env["QA_DATA_CHECKS"] = "0"  # data-only checks (s07) once per run
    cmd = [sys.executable, "-u", os.path.join(HERE, s["file"])]
    if s.get("server", True):
        cmd.append(base)
    cmd += s.get("args", [])
    tag = s["id"] + ("-" + "+".join(devs) if devs else "")
    if s.get("toc_mode"):
        tag += "-" + s["toc_mode"]
    if s.get("shard"):
        tag += "-sh" + s["shard"].split("/")[0]
    # QA_TIMEOUT_SCALE (default 1): the hang guard only, no check changes — 28.12.2026 the server ran ~1.4x slower than in the morning, s23 needed 347 s
    # both on the LIVE build 5dbe8bf and on the new one (A/B, scripts/state/s23_ab.sh), the 280 s guard cut valid runs
    timeout = round(timeout * float(os.environ.get("QA_TIMEOUT_SCALE") or 1))
    log = os.path.join(RESULTS, tag + ".log")
    t0 = time.time()
    p = subprocess.Popen(cmd, env=env, cwd=qa.REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        raw, _ = p.communicate(timeout=timeout)
        out, rc = raw.decode("utf-8", "replace"), p.returncode
    except subprocess.TimeoutExpired:
        kill_tree(p.pid)  # ONLY our own job (its PID + its children = its browsers), never by process name
        raw, _ = p.communicate()
        out = (raw or b"").decode("utf-8", "replace") + f"\n  [FAIL] {tag} TIMEOUT after {timeout}s\n"
        rc = -9
    open(log, "w", encoding="utf-8").write(out)
    checks = []
    for line in out.splitlines():
        m = LINE.match(line)
        if m:
            checks.append(dict(suite=s["id"], dev=m.group(2), status=m.group(1), name=m.group(3).strip()))
    kp = os.path.join(HERE, "known_failures.json")
    known = json.load(open(kp, encoding="utf-8"))["known"] if os.path.exists(kp) else []
    for c in checks:
        if c["status"] == "FAIL":
            k = next((k for k in known if matches(k["test"], c["suite"], c["name"])), None)
            if k:
                c["status"], c["known"] = "KNOWN", k["reason"]
    counted = [c for c in checks if c["status"] in ("PASS", "FAIL", "KNOWN")]
    if not counted:
        checks.append(dict(suite=s["id"], dev=tag, status="FAIL", name=f"suite produced no checks (rc={rc}), see {os.path.relpath(log, qa.REPO)}"))
    elif rc != 0 and not any(c["status"] == "FAIL" for c in checks):
        checks.append(dict(suite=s["id"], dev=tag, status="FAIL", name=f"suite crashed (rc={rc}), see {os.path.relpath(log, qa.REPO)}"))
    return dict(suite=s["id"], devices=devs, toc_mode=s.get("toc_mode"), shard=s.get("shard"), rc=rc, secs=round(time.time() - t0, 1), log=os.path.relpath(log, qa.REPO), checks=checks)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fast", action="store_true", help="pre-push: pixel7 + iphone14, galvenie scenāriji")
    ap.add_argument("--suites", help="komatiem: lint,s07,s071 …")
    ap.add_argument("--suites-skip", help="komatiem: scenāriji, ko izlaist (pre-push: lint jau palaists)")
    ap.add_argument("--devices", help="komatiem: pixel7,iphone14,ipad-portrait …")
    ap.add_argument("--jobs", type=int, default=int(os.environ.get("QA_JOBS") or max(2, min(6, (os.cpu_count() or 4) - 2))))  # QA_JOBS=1: iPhone14 laika testi bez paralēlās slodzes (09.11)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--changed-from", metavar="REF", help="nodaļu režīms, ja pret REF mainīts tikai grāmatas teksts; citādi = --fast")
    a = ap.parse_args()
    if a.list:
        for s in SUITES + [NODALAS_SUITE]:
            print(f"{s['id']:6s} {'fast ' if s['fast'] else '     '} {s['title']}  [{', '.join(s['devices'] or ['—'])}]")
        return 0
    label = None
    if a.changed_from:
        try:
            ids, plan = changed_plan(a.changed_from)
        except Exception as e:  # cannot tell what changed → the safe side
            ids, plan = None, dict(reason=f"diff pret {a.changed_from} nav nolasāms ({str(e)[:120]})", sections=[])
        a.fast = True
        if ids is None:
            print(f"QA režīms: pilnie vārti (--fast) — {plan['reason']}", flush=True)
        else:
            label = "nodalas"
            a.suites = ",".join(ids)
            if a.suites_skip:  # pre-push runs lint itself first
                ids = [x for x in ids if x not in a.suites_skip.split(",")]
            os.environ["QA_SECTIONS"] = ",".join(plan["sections"])
            NODALAS_SUITE["timeout_fast"] = 120 + 20 * len(plan["sections"])
            print(f"QA režīms: NODAĻAS — {plan['reason']}; sadaļas: {', '.join(plan['sections']) or '—'}; testi: {', '.join(ids)}", flush=True)
    os.makedirs(RESULTS, exist_ok=True)
    for f in os.listdir(RESULTS):
        # only the suite logs of the previous run (not build.log / push.log of the hook)
        if f.endswith(".log") and (f.split("-")[0].split(".")[0] in {s["id"] for s in SUITES}):
            os.remove(os.path.join(RESULTS, f))
    if not os.path.exists(os.path.join(qa.OUT, "precache-manifest.json")):
        print("out/ nav uzbūvēts — vispirms: npm run build")
        return 2
    stale, which = qa.out_is_stale()
    if stale:
        print(f"BRĪDINĀJUMS: out/ ir vecāks par avotu ({os.path.relpath(which, qa.REPO)}) — testē VECO būvējumu. Palaid: npm run build")
    suites = SUITES
    if a.suites:
        want = a.suites.split(",")
        suites = [s for s in SUITES + [NODALAS_SUITE] if s["id"] in want]
    elif a.fast:
        suites = [s for s in SUITES if s["fast"]]
    if a.suites_skip:
        suites = [s for s in suites if s["id"] not in a.suites_skip.split(",")]
    # A suite with "skip" (a reason) is not run — e.g. it checks only languages removed from the book
    # (S 23.10 Padomnieks 934–941); kept in the list, so it comes back by deleting "skip".
    for s in [s for s in suites if s.get("skip")]:
        print(f"  SKIP {s['id']}: {s['skip']}", flush=True)
    suites = [s for s in suites if not s.get("skip")]
    devf = a.devices.split(",") if a.devices else None
    jobs = jobs_for(suites, a.fast, devf, split=True)
    # longest first (better packing)
    weight = {"s23": 9, "s24": 9, "s071": 10, "s10": 10, "s11": 10, "s21": 10, "s07": 9, "s01": 8, "s20wk": 7, "s06": 6, "s03": 5, "s04": 5, "s05": 4}
    jobs.sort(key=lambda j: -weight.get(j[0]["id"], 2))
    srv = qa_server.Server().start()
    mode = label or ("fast" if a.fast else "full")
    print(f"QA {mode}: {len(jobs)} darbi, {a.jobs} paralēli, serveris {srv.base} (out/)", flush=True)
    t0 = time.time()
    results = []
    flaky = []
    timeout = 280 if a.fast else 2400
    try:
        with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
            futs = {ex.submit(run_job, j, srv.base, a.fast, j[0].get("timeout_fast", timeout) if a.fast else timeout): j for j in jobs}
            for f in cf.as_completed(futs):
                r = f.result()
                results.append(r)
                n_ok = sum(1 for c in r["checks"] if c["status"] == "PASS")
                n_bad = sum(1 for c in r["checks"] if c["status"] == "FAIL")
                print(f"  {'OK  ' if not n_bad else 'FAIL'} {r['suite']:6s} {','.join(r['devices'] or ['-']):28s} {n_ok:4d} pass {n_bad:3d} fail  {r['secs']:6.0f}s", flush=True)
        # one retry of every failed browser job: a real regression fails twice,
        # a timing hiccup under parallel load passes on its own (reported FLAKY)
        retry = [r for r in results if r["suite"] != "lint" and any(c["status"] == "FAIL" for c in r["checks"])]
        if retry:
            print(f"  atkārtoju {len(retry)} kritušos darbus vienu reizi …", flush=True)
            by_key = {(j[0]["id"], tuple(j[1] or []), j[0].get("toc_mode"), j[0].get("shard")): j for j in jobs}
            # atkārtojums tajā pašā paralēlajā slodzē nav atkārtojums — L 18.11, v102-push2/3: atkārtojumi pa vienam (pirmais gājiens paliek ar --jobs)
            with cf.ThreadPoolExecutor(max_workers=1) as ex:
                futs = {ex.submit(run_job, by_key[(r["suite"], tuple(r["devices"] or []), r.get("toc_mode"), r.get("shard"))], srv.base, a.fast,
                                  max(timeout * 2, by_key[(r["suite"], tuple(r["devices"] or []), r.get("toc_mode"), r.get("shard"))][0].get("timeout_fast", 0))
                                  if a.fast else timeout): r for r in retry}
                for f in cf.as_completed(futs):
                    old, new = futs[f], f.result()
                    n_bad = sum(1 for c in new["checks"] if c["status"] == "FAIL")
                    if not n_bad:
                        flaky.extend(f"{c['suite']} {c['dev']} {c['name'][:160]}" for c in old["checks"] if c["status"] == "FAIL")
                        results[results.index(old)] = new
                    else:
                        new["retried"] = True
                        results[results.index(old)] = new
                    print(f"  {'OK  ' if not n_bad else 'FAIL'} {new['suite']:6s} {','.join(new['devices'] or ['-']):28s} (atkārtoti) {n_bad:3d} fail", flush=True)
    finally:
        srv.stop()
    checks = [c for r in results for c in r["checks"]]
    known_hits = [c for c in checks if c["status"] == "KNOWN"]
    fails = [c for c in checks if c["status"] == "FAIL"]
    passes = [c for c in checks if c["status"] == "PASS"]
    skipped = [c for c in checks if c["status"] == "SKIP"]
    rules = load_rules()
    broken = []
    for r in rules:
        hit = [c for c in fails if any(matches(t, c["suite"], c["name"]) for t in r.get("tests", []))]
        if hit:
            broken.append((r, hit))
    dur = time.time() - t0
    json.dump(dict(mode=mode, finished=time.strftime("%Y-%m-%d %H:%M:%S"), seconds=round(dur), jobs=results,
                   passed=len(passes), failed=len(fails), skipped=len(skipped), known=len(known_hits), flaky=flaky), open(os.path.join(RESULTS, "last.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nQA {mode}: {len(passes)} pass, {len(fails)} fail, {len(skipped)} skip, {dur / 60:.1f} min")
    for c in skipped:
        print(f"  SKIP {c['suite']} {c['dev']} {c['name']}")
    if known_hits:
        print(f"KNOWN (zināmas, eskalētas kļūdas no qa/known_failures.json — {len(known_hits)}):")
        for c in known_hits[:10]:
            print(f"  ! {c['suite']} {c['dev']} {c['name'][:120]}")
    if flaky:
        print(f"FLAKY (krita, atkārtojumā izgāja — {len(flaky)}):")
        for x in flaky[:10]:
            print("  ~ " + x)
    for c in fails[:40]:
        print(f"  FAIL {c['suite']} {c['dev']} {c['name'][:220]}")
    if len(fails) > 40:
        print(f"  … +{len(fails) - 40} (qa/.results/last.json)")
    if broken:
        print("\nPārkāptie Satkirti likumi:")
        for r, hit in broken:
            print(f"  {r['id']} {r['text'][:110]}  ({len(hit)} fail)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
