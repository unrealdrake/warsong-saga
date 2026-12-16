# Warsong Saga — инструкции для Claude

ROM-хак Warsong (USA, Mega Drive): **Warsong Saga**, 40 сценариев, новые классы, магия, предметы, карты и спрайты.
Обзор проекта и инструменты — [README.md](README.md), устройство хака — [docs/saga.md](docs/saga.md).

## Как работать с пользователем

- Отвечать **по-русски**. Пользователь часто сидит с телефона (Remote Control / облако): картинки и GIF
  отправлять файлами, в конце сообщения повторять вопрос и варианты ответа одной фразой.
- **Арт сначала показывать, потом встраивать.** Черновик → «ок» пользователя → остальные кадры → «ок» →
  только после всей группы героев вставка в ROM, сборка и тесты.
- Перед каждым черновиком спрайта пройти чек-листы:
  - [docs/claude/sprites-no-recolor.md](docs/claude/sprites-no-recolor.md) — правила стиля
    (без перекрасок и мультяшности, объём 3 тона, свет сверху-слева, чёткий силуэт, кадр не обрезан, герой остаётся героем);
  - [docs/claude/hero-sprite-lessons.md](docs/claude/hero-sprite-lessons.md) — 16 уроков с прошлых героев
    (головы предка пиксель в пиксель, вид сбоку без носа, чёрные разделители, не перекрашивать тело предка по пикселю,
    без «каши» эффектов в 16×16 и т. д.);
  - [docs/claude/sprite-review-workflow.md](docs/claude/sprite-review-workflow.md).
- Карты и местность: при любой правке уровня/карты/тайлсета — скилл **map-review**
  ([.claude/skills/map-review/SKILL.md](.claude/skills/map-review/SKILL.md)) и анализатор `python saga/mapcheck.py N [--fast]`; постройки берутся из каталога `saga/structures.py` (`python saga/catalog.py` — картинки).
- Сборка, ловушки движка, рецепты тестов в эмуляторе — [docs/claude/warsong-saga-build.md](docs/claude/warsong-saga-build.md).
- Полная хронология и открытые вопросы — [docs/claude/warsong-saga-status.md](docs/claude/warsong-saga-status.md).
  Обновлять этот файл после каждого одобрения (дата, что одобрено, какой скрипт главный).

## Текущая работа: новые спрайты героев (`out/review/hero/`)

Каждый герой — скрипты в `out/review/hero/`: главный кадр, `*_all.py` (все кадры), `*_anim.py` (GIF боя и карты),
`*_sheet.png`, `*_battle.gif`, `*_map.gif`. Общие помощники: `draw.py` (буквенная сетка → палитра, авто-обводка,
`paste`), `out/review/spr/orig.py` (кадры оригинальных классов: `orig.frames(orig.tiles(cid))`).

Буквы палитры: `.`0 `l`1 серый `d`2 тёмно-серый `s`3 загар `b`4 коричневый `c`5 голубой `u`6 синий `y`7 золото
`r`8 красный `g`9 зелёный `G`10 тёмно-зелёный `m`11 маджента `p`12 пурпур `n`13 тёмно-синий `k`14 чёрный `w`15 белый;
`_` тень на земле, `+` голубое свечение и `*` белая искра — без обводки.

| Класс | Герой | Предок | Статус | Главные скрипты |
|---|---|---|---|---|
| 93 | Rune Knight | 16 | одобрен | rune20, rune_frames, rune_sheet, rune_anim |
| 95 | Cavalier Lord | 16 | одобрен | cav2, cav_all, cav_anim |
| 96 | Spellblade | 16 | одобрен | spell3, spell_all, spell_anim |
| 97 | Bastion | 19 | одобрен | bast6, bast_all, bast_anim |
| 98 | Tide Lord | 22 | одобрен | tide_heads, tide_frames, tide_sheet |
| 99 | Dragon Lord | 23 | одобрен (чёрная виверна, длинное копьё) | drag6, drag_all, drag_anim |
| 102 | Songkeeper (Мина) | 31 | одобрен (красное платье, развёрнута 3/4, левитация только в бою) | song14, song_all, song_anim |
| 103 | Seraph | 32 | **черновик** seraph3: белое платье, золотая полоса, крыло слева узкое — расширить | seraph3 |
| 109 | Valkyrie (Весна) | 23 | не начат (крылатый скакун, малый класс) | — |

- Большие классы (кадры 24×24): {93,95,96,98,99,105,108,115,118,121,123,124}. 102, 103, 109 — **малые**:
  шаг1, шаг2 16×16, снаряд 16×8, стойка/удар/падение 16×16.
- Тип передвижения классов не менять без слова пользователя (Songkeeper ходит пешком, левитирует только в бою).
- После всей группы: встроить кадры (большие — `sprites2_classes.big_frames` / `saga/gpt_atlas.json`,
  малые — переопределение `sprites10.PIX`, снаряды — `sprites6.PROJ`), собрать `python saga/build.py`,
  проверить в эмуляторе. Летающий наёмник с большими кадрами когда-то вешал игру — проверять бой.
- Потом: остальные классы и портреты.

## Окружение

- **Окончания строк:** `saga/*.py` старых файлов (campaign, mapgen, story*, terrain_art и др.) — CRLF. Правя их скриптом на Python,
  открывать/писать в бинарном режиме или вернуть `\r\n` — иначе git покажет diff на тысячи строк. Новые файлы (mapcheck, structures,
  catalog, skymaps) — LF.

- `pip install -r requirements.txt` (Pillow, numpy, capstone, unicorn).
- Скрипты не завязаны на `C:/dev/p/warsong`: корень вычисляется от `__file__`. Старые одноразовые скрипты в
  неотслеживаемых папках `out/` могут ещё содержать абсолютные пути.
- Настоящий эмулятор (`tools/retro.py`, `tools/play.py`, `saga/harness.py`) — ядро libretro Genesis Plus GX.
  В `tools/bin/` два ядра: `genesis_plus_gx_libretro.dll` (Windows) и `genesis_plus_gx_libretro.so`
  (Linux x86-64, nightly buildbot.libretro.com от 2026-12-10); скрипты сами берут нужное по `os.name`,
  `WARSONG_CORE` переопределяет. Проверено в Docker `python:3.12-slim`: сборка + загрузка ROM + меню новой игры.
  Сохранённые состояния эмулятора с Windows-ядра на Linux-ядре могут не загрузиться — тесты начинать с новой игры.
- Репозиторий должен оставаться **приватным**: в `rom/` лежит оригинальный ROM.
