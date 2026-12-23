# Прослеживаемость требований

Сгенерировано `python -m sdd.report` 2026-12-23. Всего требований: 90. проверено: 54, частично: 29, провал: 0, не сделано: 7.

«Проверено» — тесты требования прошли и закрывают всю приёмку; «частично» — прошли, но названная часть приёмки не проверена.

## 01. Классы, повышения, найм, персонажи

| ID | Статус | Требование | Тесты |
|---|---|---|---|
| CLS-01 | ✅ проверено | 34 новых класса 91–124 с именами, статами, заклинаниями и бонусами против типов войск из `classes.toml`. Классы 91–112 и 123 — командиры, 113–122 и 124 — отряды. | test_classes.Classes.test_records_hold_the_data, test_classes.Classes.test_tables_equal_the_approved_build |
| CLS-02 | ✅ проверено | Класс 63 — копия босса Хаоса (60) с усиленными статами: Хаос S40 намного сильнее Хаоса S20. | test_classes.Classes.test_records_hold_the_data |
| CLS-03 | ✅ проверено | У Голема (86) DF 34, у Хаоса S20 (60) MP 24. | test_classes.Classes.test_records_hold_the_data |
| CLS-04 | ◐ частично: выбор класса у King 10 ур. в эмуляторе не проверен | Третья ступень: герой меняет класс на 10-м уровне финального класса оригинала. Ветки из `class_change.toml`. | test_classes.Classes.test_change_table, test_classes.Classes.test_tables_equal_the_approved_build |
| CLS-05 | ✅ проверено | Смена класса никогда не уменьшает AT, DF, ход, MP, радиус и бонусы командования (для всех пар, включая оригинальные). | test_classes.Classes.test_a_class_change_never_lowers |
| CLS-06 | ✅ проверено | Бонус отрядам (+AT, +DF) у класса 91–103 не меньше, чем у предыдущего класса +3, но не выше 11. | test_classes.Classes.test_tier3_auras_grow |
| CLS-07 | — не сделано | Верховным королём (92) может стать только Гаретт. Баярду на Короле доступен только Рунный рыцарь. |  |
| CLS-08 | ✅ проверено | Последняя ступень заметно сильнее предыдущей: AT и DF не меньше лучшего класса-предшественника +2. | test_classes.Classes.test_the_last_tier_is_clearly_stronger |
| CLS-09 | ✅ проверено | Опыт на уровень: классы перед последней ступенью — не больше 40 (×8 в движке: 5), классы 91–103 — 40. | test_classes.Classes.test_records_hold_the_data |
| CLS-10 | ✅ проверено | Найм: у новых классов героев не больше 3 видов отрядов из `hire.toml` (окно найма вмещает 3). Нет грифонов и гвардейцев; «Royal Soldier» не нанимается. | test_classes.Classes.test_hire_lists, test_classes.Classes.test_tables_equal_the_approved_build |
| CLS-11 | ✅ проверено | Движок считает «класс ≥ 65 — наёмник»: командиры 91–112 и 123 должны вести себя как командиры, наёмники 113–122 и 124 — грузить спрайт родственного наёмника в собственный слот видеопамяти. | test_emu_classes.EveryClassFights.test_every_class_fights_without_crash, test_emu_classes.EveryClassFights.test_every_mercenary_troop_fights |
| CLS-12 | ✅ проверено | Спрайты и имена новых классов предзагружаются на экране подготовки и в бою (значки `класс+29`, обработчики анимации, графика боя). | test_emu_classes.EveryClassFights.test_every_class_fights_without_crash |
| CLS-13 | ✅ проверено | 10 героев оригинала; новые лица — гости и враги в свободных слотах (имена из `characters.toml`). | test_classes.Classes.test_character_names |
| CLS-14 | ✅ проверено | У 11 новых персонажей — портреты из листа пользователя, у Ворна — оригинальный портрет 60. | test_art.Art.test_portraits |
| CLS-15 | — не сделано | Балдаров в роли Рыцаря Смерти (S26, S33) говорит с призрачным портретом. |  |

## 02. Магия и предметы

| ID | Статус | Требование | Тесты |
|---|---|---|---|
| MAG-01 | ✅ проверено | Новые заклинания 17–27 (MP, радиус, дальность, урон из `spells.toml`) используют анимацию базового заклинания. | test_emu_magic.EveryNewSpell.test_every_new_spell_can_be_cast, test_magic_items.Spells.test_records_and_costs |
| MAG-02 | ✅ проверено | У класса не больше 3 заклинаний: 4-е не оставляет метку конца списка, и меню магии роняет игру. | test_magic_items.Spells.test_no_class_has_four_spells |
| MAG-03 | ✅ проверено | ИИ применяет новые заклинания: каждое получает категорию базового (атака, лечение, сон). ИИ берёт только последнее заклинание категории, поэтому нужное стоит последним. | test_magic_items.Spells.test_ai_category |
| MAG-04 | ✅ проверено | **Баг оригинала:** заклинания урона не должны переставать действовать на отряд с номером, чей командир раньше погиб от магии. | test_emu_magic.SpellsInGame.test_a_marked_group_still_takes_damage |
| MAG-05 | ✅ проверено | Кто чем владеет — по `classes.toml` (например: Sword Saint — Blade Storm, Archsage — Starfall, Hierophant — Judgment, Songkeeper — Sanctuary). | test_classes.Classes.test_records_hold_the_data |
| ITM-01 | ✅ проверено | Свойства предметов табличные: AT, DF, радиус командования, бонус отрядам AT/DF, половина MP, дальность и сила заклинаний (`items.toml`). | test_emu_magic.ItemsInGame.test_an_item_changes_at_and_df_in_battle, test_magic_items.Items.test_routines_apply_the_item, test_magic_items.Items.test_tables_hold_the_data |
| ITM-02 | ✅ проверено | Lirien (бывший Dragon Slayer): +2/+4, радиус +2, отряд +2 DF, половина MP, заклинания +1. | test_magic_items.Items.test_routines_apply_the_item, test_magic_items.Items.test_tables_hold_the_data |
| ITM-03 | ✅ проверено | Evil Axe: +9/−8, отряд в ярости +3/−3. Wand: дальность +2. Orb: половина MP. Cross: заклинания +2. Amulet: радиус +5. Warsong: +6/+4, радиус +1, отряд +2/+2. | test_magic_items.Items.test_routines_apply_the_item, test_magic_items.Items.test_tables_hold_the_data |
| ITM-04 | ✅ проверено | Окно предметов вмещает 9 предметов + END. | test_magic_items.Items.test_nine_items |

## 03. Баланс и прогрессия

| ID | Статус | Требование | Тесты |
|---|---|---|---|
| BAL-01 | ✅ проверено | Процент опыта по сценарию: 1–10 — 100, 11–20 — 110, 21–40 — 130. | test_balance.Experience.test_scenario_percent, test_emu_balance.InGame.test_scenario_percent_in_battle |
| BAL-02 | ✅ проверено | Догоняющий опыт: герой отстаёт от среднего ранга (ступень×10+уровень) на 3+ — ×1.5, на 8+ — ×2; убийства и заклинания. | test_balance.Experience.test_a_lagging_hero_catches_up |
| BAL-03 | ✅ проверено | Лечащее заклинание героя даёт +3 опыта за каждого юнита в области. | test_balance.Experience.test_healing_gives_experience_per_unit |
| BAL-04 | ◐ частично: в эмуляторе в бою S36 не проверено, только тестом кода | Ветераны Части II: каждый вражеский юнит получает скрытые +AT/+DF: S21–25 +1/0, S26–30 +1/+1, S31–35 +2/+1, S36–40 +3/+2. | test_balance.Veterans.test_enemy_groups_get_the_bonus_of_the_scenario |
| BAL-05 | ✅ проверено | В начале каждого хода нежить восстанавливает 1 солдата сверх обычного лечения. | test_balance.NewTurn.test_the_undead_regain_one, test_emu_balance.InGame.test_the_undead_regain_one_each_turn |
| BAL-06 | ✅ проверено | Боссы (таблица `boss_regen`) и все живые юниты их отрядов восстанавливают 2 HP в начале хода, не тратя действия; павшие не воскресают; выше своего максимума не лечатся. | test_balance.NewTurn.test_great_bosses_and_their_groups_regain_two, test_emu_campaign.Campaign.test_a_great_boss_regains_two_in_the_last_scenario |
| BAL-07 | ✅ проверено | У боссов HP выше 10 по таблице `boss_hp`; движок не срезает его до 10 лечением и считает HP ≥ 10 полным; лишние HP продлевают жизнь, но не дают командиру новых ударов (не больше, чем при 10 HP). | test_balance.BossHP.test_extra_hp_give_no_extra_strikes, test_balance.BossHP.test_healing_fills_up_to_the_own_maximum, test_emu_campaign.Campaign.test_bosses_get_their_hit_points |
| BAL-08 | ◐ частично: решение ИИ «наступать или отдыхать» на S40 проверено только тестом модели | ИИ читает HP командира по шкале 0–10 от собственного максимума; босс считается раненым только при трети HP и меньше. | test_ai.Pieces.test_a_boss_rests_only_when_really_hurt, test_balance.BossHP.test_a_boss_is_hurt_only_at_a_third |
| BAL-09 | ✅ проверено | Враг Warlord (110) пробиваем героями в S1–S7 (AT 31, DF 22). | test_classes.Classes.test_records_hold_the_data |
| BAL-10 | — не сделано | Гибель гостей-союзников не делает сценарии S1–S7, S13, S23, S26, S34, S39 непроходимыми: условия «союзник не должен погибнуть» сняты (2026-12-20). |  |
| BAL-11 | — не сделано | Сила врагов по сценариям подобрана: Часть I — кривая оригинала +10…25%, Часть II — продолжение с ростом ~2% за сценарий. |  |

## 04. Сцена боя: удары, эффекты, звуки, атаки крупных классов

| ID | Статус | Требование | Тесты |
|---|---|---|---|
| CMB-01 | ✅ проверено | Крит и смертельный удар — только у командиров, дерущихся лично. Крит: падает ещё 1 солдат, смертельный: ещё 2; по командиру крит снимает лишние HP. | test_combat.Combat.test_a_commander_is_wounded_but_not_killed_by_the_bonus, test_combat.Combat.test_chances_grow_with_the_level, test_combat.Combat.test_how_many_fall, test_combat.Combat.test_only_commanders, test_emu_combat.Battles.test_critical_and_deadly, test_emu_combat.Battles.test_nothing_without_chance |
| CMB-02 | ✅ проверено | Шансы от уровня (≤9): крит 4.5%+0.4%×ур, смертельный 1.2%+0.2%×ур. | test_combat.Combat.test_chances_grow_with_the_level |
| CMB-03 | ✅ проверено | «УДАР МАГИИ» заклинателя в ближнем бою (2.5%+0.3%×ур), один раз за бой, падают двое; вид — по первому заклинанию (молния, огонь, лёд, свет, тьма). | test_emu_combat.Battles.test_magic_strike_once_a_battle |
| CMB-04 | ◐ частично: лимит спрайтов на строку проверен только построением: не больше 4 букв в спрайте | Всплывающие надписи КРИТ. УДАР! / СМЕРТЕЛЬНО! / УДАР МАГИИ!; не больше 4 букв в одном спрайте (лимит 20 спрайтов на строку). | test_emu_combat.Battles.test_critical_and_deadly |
| CMB-05 | ✅ проверено | Вспышки: крит — затемнение 8 кадров, смертельный — белая вспышка и кровавый отсвет; палитра возвращается. | test_emu_combat.Battles.test_critical_and_deadly |
| CMB-06 | ◐ частично: запись звука не делалась: проверены номера команд и защита канала | Звуки из оригинала: крит $3B, смертельный $23, магия $39 + по виду; без $2C/$35/$32; наши звуки не обрываются движковыми и не теряются Z80. | test_combat.Combat.test_our_sound_is_not_cut_by_the_engine |
| CMB-07 | ◐ частично: отдых и надписи проверены по снимкам эмулятора, не тестом | На карте видны СПИТ и СМЯТЕНИЕ; сбитый с толку повёрнут к противнику и помечен «E»; при отдыхе — надпись ОТДЫХ. | test_combat.Combat.test_sleeping_and_confused_units_look_different |
| CMB-08 | ✅ проверено | High King (92) гарантированно бьёт молнией с неба один раз в каждом личном бою; звук — только гром. | test_emu_combat.Battles.test_the_high_king_always_strikes |
| CMB-09 | ◐ частично: тест видит только, что атака запущена без зависания; вид проверен по снимкам эмулятора | Star Ranger (94): звезда летит вперёд и из центра раскрывается огненный столб через всё поле; на земле догорают языки пламени; звезда исчезает из руки. | test_emu_combat.Attacks.test_every_bespoke_attack_runs |
| CMB-10 | ◐ частично: тест видит только, что атака запущена без зависания; вид проверен по снимкам эмулятора | Archsage (100): заряд 0.9 с с «сиреной» PSG, затем 10 ломаных молний, каждая в своего живого врага, гром на каждой. | test_emu_combat.Attacks.test_every_bespoke_attack_runs |
| CMB-11 | ◐ частично: тест видит только, что атака запущена без зависания; вид проверен по снимкам эмулятора | Hierophant (101): заряд «тзззз», луч белого света до края поля бьёт всех врагов и горит 36 кадров; писк. | test_emu_combat.Attacks.test_every_bespoke_attack_runs |
| CMB-12 | ◐ частично: тест видит только, что атака запущена без зависания; вид проверен по снимкам эмулятора | Revenant (104) — гигант 48×80: шар, разряд в небо, 10 молний с неба по врагам, золотая молния в командира; удар — откат и мигание; смерть — рассыпается с искрами. | test_art.Art.test_sizes, test_emu_combat.Attacks.test_every_bespoke_attack_runs |
| CMB-13 | ◐ частично: тест видит только, что атака запущена без зависания; вид проверен по снимкам эмулятора | Враги 110–112 и крупные классы атакуют по сценарию поз: замах → выпад, снаряд вылетает из оружия (топор, жезл, кадило), а не из центра. | test_emu_combat.Attacks.test_every_bespoke_attack_runs |
| CMB-14 | — не сделано | У крупных классов фазы ног в боевых кадрах — это галоп: всадники и химера не «плывут». |  |
| CMB-15 | ✅ проверено | Бойцы не исчезают из-за перегруза строки спрайтов: бойцы рисуются раньше взрывов, пыли и снарядов; эффекты не больше 20 спрайтов на строку вместе с бойцами. | test_combat.Combat.test_fighters_are_drawn_before_effects |
| CMB-16 | ✅ проверено | Летающий наёмник с крупными кадрами вешает игру (обработчик $0488): Drake (122) остаётся 16×16. | test_art.Art.test_sizes, test_emu_classes.EveryClassFights.test_every_class_fights_without_crash, test_emu_classes.EveryClassFights.test_every_mercenary_troop_fights |

## 05. Поведение ИИ

| ID | Статус | Требование | Тесты |
|---|---|---|---|
| AI-01 | ✅ проверено | Враги — одна сторона: персонажи с номером ≥ 68/74 не воюют со своими. | test_emu_ai.Phases.test_monsters_are_on_the_enemy_side |
| AI-02 | ◐ частично: роли проверены тестом модели; поведение по ролям в прогоне сценариев не проверялось | Роли из описания сценария: defend r, escort, follow r, goto точка, hold, attack. Боссы держат позиции, VIP держатся Гаретта, беглец уходит в лес, дракон идёт на город. | test_ai.Pieces.test_each_role_fights_only_what_it_should, test_ai.Pieces.test_roles_come_from_the_scenario |
| AI-03 | ✅ проверено | Выбор цели по пути и HP, с бонусом за совместный удар; кавалерия не стоит у башни, на которую не может зайти. | test_ai.Pieces.test_the_target_is_chosen_by_path_hp_and_help |
| AI-04 | ◐ частично: обход большой преграды в самой игре не проверен | Подход к далёкой цели по карте стоимости местности: отряд не застревает за препятствием. | test_ai.Pieces.test_the_approach_goes_round_a_wall |
| AI-05 | ◐ частично: отказ от безнадёжного обмена в эмуляторе не проверен | Ход оценивается прогнозом боя движка: урон, потери, защита местности, риск; безнадёжный обмен не ведётся. | test_emu_ai.Phases.test_an_adjacent_enemy_strikes |
| AI-06 | ◐ частично: доли 95/85/30% — по таблице; 40 сценариев не прогонялись | Раненый ИИ лечится: командир HP ≤ 3 — всегда; выше — по вероятности (≤6: 100%, 7: 95%, 8: 85%, 9: 30%); солдаты тоже; целитель лечит заклинанием самого раненого. Пустых ходов у раненых нет. | test_ai.Pieces.test_who_rests, test_ai.Pieces.test_wounded_soldiers_go_back, test_emu_ai.Phases.test_a_wounded_commander_treats |
| AI-07 | ◐ частично: колдовство ИИ в эмуляторе не проверено | Сон и смятение не тратятся на уже спящих; против толпы — атакующее заклинание; лечение союзника при HP ≤ 8; цели только в дальности. | test_ai.Pieces.test_spell_aim |
| AI-08 | ◐ частично: возвращение на пост после помощи в эмуляторе не проверено | Защитник помогает соседу в беде (S1: Калаис идёт к королю) и возвращается. | test_ai.Pieces.test_a_holder_helps_a_friend_in_trouble |
| AI-09 | ✅ проверено | ИИ не зависает и не падает: проверка пустой клетки перед прогнозом боя; занятая клетка не считается свободной. | test_ai.Pieces.test_no_forecast_for_an_empty_tile, test_ai.Pieces.test_only_living_units_on_the_map_are_counted, test_emu_ai.Phases.test_enemy_phases_run_without_crash |
| AI-10 | ◐ частично: ветеранство и предметы учитывает прогноз движка; в игре не проверено | Ветеранство, предметы, боссы с HP > 10 учитываются (BAL-07, BAL-08). | test_ai.Pieces.test_a_boss_rests_only_when_really_hurt |

## 06. Кампания на 40 сценариев

| ID | Статус | Требование | Тесты |
|---|---|---|---|
| CAM-01 | ◐ частично: прогон S1→S40 одной игрой — отдельно (sdd/tools/playthrough.py), победы в нём приближаются подменой состояния | 40 сценариев: Часть I «Нарушенная клятва» (1–20), Часть II «Песнь пепла» (21–40); финал после 40-го. | test_campaign.Content.test_forty_scenarios, test_emu_campaign.Campaign.test_every_scenario_loads |
| CAM-02 | ✅ проверено | События: победа/поражение по зоне, смерти, ходу, числу врагов; подкрепления, реплики, награды, смена класса, уход героя, звук и музыка. | test_campaign.Actions.test_extra_data_of_an_operation_is_not_encoded, test_campaign.Actions.test_party_and_items, test_campaign.Actions.test_units, test_campaign.Actions.test_victory_and_defeat_are_queued, test_campaign.Conditions.test_deaths_and_counts, test_campaign.Conditions.test_nothing_follows_a_defeat, test_campaign.Conditions.test_places, test_campaign.Conditions.test_turns_fire_once, test_emu_campaign.Campaign.test_bosses_get_their_hit_points, test_emu_campaign.Campaign.test_reinforcements_arrive |
| CAM-03 | ✅ проверено | Предательства (S14, S23, S28, S30): союзник переходит к врагу на месте. | test_campaign.Conditions.test_deaths_and_counts, test_emu_campaign.Campaign.test_betrayals |
| CAM-04 | ✅ проверено | Воскрешение павших (S19, S20, S24, S38), превращения (S14 химеры и лунные жрецы, S39), зеркало (S13). | test_campaign.Actions.test_extra_data_of_an_operation_is_not_encoded, test_campaign.Actions.test_units, test_emu_campaign.Campaign.test_the_fallen_rise_the_beasts_change_and_the_mirror |
| CAM-05 | ✅ проверено | Гибель сюжетных героев = поражение в указанных сценариях; гости приходят со своим классом и возвращаются в отряд. | test_campaign.Actions.test_defeat_only_in_the_named_scenarios, test_campaign.Conditions.test_a_fallen_hero, test_campaign.Joining.test_a_guest_is_parked_and_comes_back_with_his_class |
| CAM-06 | ✅ проверено | Часть II с менее чем 8 группами получает волны на 3/5/7 ходу, не совпадающие с сюжетными подкреплениями, только там, где помещается весь отряд. | test_campaign.Content.test_part_two_is_filled_up_with_groups |
| CAM-07 | ◐ частично: что говорящий существует на поле, линт не проверяет | Реплики помещаются в бокс 22×4; говорящий существует; погибший не говорит. | test_campaign.Content.test_every_line_fits_its_box |
| CAM-08 | ✅ проверено | **Баги оригинала:** размещение подкреплений и отрядов без проверки конца вешает игру; таблица «персонаж → юнит» на 16 персонажей переполняется гостями; повышение союзника в бою откатывается после победы; `sethp` не портит адрес диалога. | test_campaign.Actions.test_sethp_keeps_the_dialogue, test_campaign.Actions.test_units, test_campaign.Joining.test_a_class_earned_as_an_ally_stays, test_emu_campaign.Campaign.test_reinforcements_arrive |
| CAM-09 | ✅ проверено | Всё помещается в ROM ≤ 2 МБ, контрольная сумма верна, SRAM на $200001. | test_core.CoreTest.test_full_build_fits_the_cartridge, test_maps.Image.test_size_checksum_and_save_memory |

## 07. Карты и местность

| ID | Статус | Требование | Тесты |
|---|---|---|---|
| MAP-01 | ✅ проверено | Часть I — переделанные места оригинала; Часть II — только новые карты. | test_campaign.Content.test_maps_and_tilesets |
| MAP-02 | ◐ частично: типы местности наследуются записью тайлсета, ходы не измерялись | Собственные тайлсеты и палитры: снег, пустыня, лава, гавань, хрусталь, мрамор, Хаос, камень, пепел, мёртвый лес, склеп, осень, лето, небо. Типы местности и стоимости хода — от исходного тайлсета. | test_campaign.Content.test_maps_and_tilesets |
| MAP-03 | ◐ частично: целость мостов, рек и стен не проверяется (карты взяты одобренные) | Мосты целиком, реки без дыр, нет обрывков стен; наземные цели достижимы пешком; у каждой группы ~9 проходимых клеток. | test_maps.Maps.test_goals_are_reachable_and_groups_have_room |
| MAP-04 | ◐ частично: в эмуляторе ходы на островах не проверялись | S17 и S35 — небесные: пешие по островам и мостам, летающие везде. | test_maps.Maps.test_sky_scenarios |
| MAP-05 | ◐ частично: видимость зоны хода на экране не проверялась | Зона хода видна на всех палитрах (серая строка тёмная, светлая — тёплая). | test_maps.Maps.test_the_grey_palette_line_stays_dark |

## 08. Спрайты и портреты

| ID | Статус | Требование | Тесты |
|---|---|---|---|
| ART-01 | ✅ проверено | У всех 34 классов (91–124) свои спрайты (не перекраски): 2 шага карты 16×16, снаряд 16×8, боевые позы. Кадры — одобренные 2026-12-22. | test_art.Art.test_frames_arrive_pixel_for_pixel |
| ART-02 | ✅ проверено | В бою 24×24: 91–112, 115, 118, 121, 123, 124 (у 91, 93, 95–99, 102, 103, 105–112 — по 6 поз); 104 — гигант 48×80; 113, 114, 116, 117, 119, 120, 122 — 16×16. | test_art.Art.test_sizes |
| ART-03 | — не сделано | Новые позы и новый арт — только после аппрува пользователя. |  |
| ART-04 | — не сделано | Герои на 3-й ступени остаются собой; предки и средства передвижения по таблице в `CLAUDE.md`. |  |

## 09. Русский язык

| ID | Статус | Требование | Тесты |
|---|---|---|---|
| RU-01 | ◐ частично: вид на экране проверен глазами по снимкам эмулятора, не тестом | Вся игра по-русски: сюжет, названия, цели, эпилоги, имена, классы, предметы, заклинания, меню, панели, надписи-картинки, всплывающие слова. | test_russian.Russian.test_names_in_the_tables |
| RU-02 | ◐ частично: вид на экране проверен глазами по снимкам эмулятора, не тестом | Кириллица в 8×8 и 8×16 шрифтах; Ё = Е; нет коллизий с кодами движка (0x85 — не пробел, 0xA0 не рисуется); З не похожа на 8; Ы/ы читаются. | test_russian.Russian.test_letters |
| RU-03 | ✅ проверено | Длины: персонажи и классы ≤15, предметы ≤8, заклинания ≤12; реплики 22×4. | test_campaign.Content.test_every_line_fits_its_box, test_russian.Russian.test_too_long_names_stop_the_build |
| RU-04 | ◐ частично: вид на экране проверен глазами по снимкам эмулятора, не тестом | Строка найма «А20 ЗЩ14 ХД 6», поправка «А+2 ЗЩ+2»; окно «Условие победы», START-меню боя по-русски. | test_russian.Russian.test_strings_and_menus |
| RU-05 | ◐ частично: что на экранах не осталось английского, тестом не проверяется | По-английски остаются только логотип, копирайты, «VS», титры. | test_russian.Russian.test_logo_and_copyright_stay |

## 10. Нефункциональные требования

| ID | Статус | Требование | Тесты |
|---|---|---|---|
| NFR-01 | ◐ частично: сборка из чистого клона не проверяется тестом | Сборка одной командой из чистого клона (Python 3.10+, requirements.txt). | test_core.CoreTest.test_empty_build_is_the_original_game |
| NFR-02 | ✅ проверено | Два патча, два участка RAM, два резервных вектора не пересекаются; код помещается в выделенное место. | test_core.CoreTest.test_code_gets_exactly_its_size, test_core.CoreTest.test_overlaps_and_wrong_bytes_stop_the_build |
| NFR-03 | ✅ проверено | Ассемблер не должен молча принимать `0x..` как 0 и `#МЕТКА` как 0. | test_core.CoreTest.test_silent_zero_forms_are_refused |
| NFR-04 | ✅ проверено | Проверка загрузки всех сценариев кодом игры и прогон в эмуляторе без исключений и зависаний. | test_emu_campaign.Campaign.test_every_scenario_loads |
| NFR-05 | ✅ проверено | Отчёт прослеживаемости: по каждому требованию — статус (проверено / реализовано без проверки / не сделано). | test_quality.Quality.test_every_requirement_has_one_id |
| NFR-06 | ✅ проверено | Окончания строк старых файлов не меняются; новые файлы — LF. | test_quality.Quality.test_new_files_end_their_lines_with_lf |

## Замечания эксперимента

- **CMB-09..CMB-14: анимации крупных атак не написаны заново.** Звезда Star Ranger, молнии Archsage, луч Hierophant,
  гигант Revenant и сценарии поз - это около 1700 строк ассемблера против недокументированных объектов боевой сцены.
  Однострочные требования их не определяют, поэтому код перенесён из прежней сборки (`sdd/build/attacks.py`);
  новыми являются только обвязка, учёт патчей в реестре и проверки. Правила (баланс, магия, предметы, удары,
  вспышки, надписи, звуки) по спецификации написаны заново.
- **ИИ написан заново и проще прежнего:** нет нейросети оценки ближнего боя и пакета правок прежнего тактика
  против «пустых» ходов; прогноз боя делается один раз на цель (не больше восьми за ход). Солдаты ходят по правилам
  движка. Сравнения силы игры со старым ИИ нет.
- **Archsage против стрелка не колдует:** заряд (54 кадра) сбивается каждым попаданием, и против героя, который всё
  время стреляет, молнии не выходят. Замечено в новой сборке; прежняя так не проверялась.
- **Кампания: содержимое взято, код написан заново.** Карты, расстановки, события, тексты и переводы 40 сценариев
  выгружены из прежней сборки один раз (`sdd/tools/export_campaign.py` -> `sdd/assets/campaign.json`): их одобрял
  пользователь, и по однострочным требованиям 40 сценариев не восстановить. Заново написаны движок событий, таблицы,
  укладка текстов, тайлсеты и звук (`sdd/build/campaign.py`). Крупные цифры HP на карте и в бою - картинки прежней
  сборки (`sdd/assets/hp_digits.json`).
- **Особенность оригинала, не баг сборки:** при победе герой, в группе которого не осталось живых, навсегда
  выбывает из отряда. Прогон `sdd/tools/playthrough.py` поэтому держит защищаемых героев живыми.
- **Прогон S1→S40 - проверка переходов, а не игры:** цели выполняются подменой состояния (ход, гибель, место),
  баланс и интерес им не проверяются.
