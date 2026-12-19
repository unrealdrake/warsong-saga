---
name: warsong-saga-build
description: "Warsong Saga (40-scenario ROM hack) build pipeline, engine pitfalls and emulator test recipes"
metadata:
  node_type: memory
  type: project
  originSessionId: 4ea1d57d-7a4b-4d09-8aff-e7f82eec5802
  modified: 2026-11-26T19:06:55.416Z
---

Warsong Saga is built by `saga/build.py` from `rom/Warsong (USA).gen` into `out/Warsong Saga.gen` (1 MB, grows to 2 MB when the art needs it); docs in `docs/saga.md` (2026-11-26).

**Why:** non-obvious engine rules found the hard way, easy to break again.

**How to apply:**
- Engine treats class >= 65 as a mercenary (render/AI); new commander classes 91..112 rely on trampolines at reserved vectors $30-$5F (content.py). New merc classes start at 113.
- Event stubs are 16 bytes (pea.l + jsr.l + addq + rts); undersizing them crashed the game.
- Savestates are invalid after a rebuild (data addresses move); regenerate via `saga/playtest.py ROM N PREFIX` (new game -> poke $AEAC at first hire screen).
- In-battle controls in the emulator: START -> "End of Phase" -> C; deploy screen: C (who), C (where), RIGHT to next hero, C on END when all placed; space presses ~60 frames apart.
- Per-class tables hidden inside code: $FCBE (combat animation handlers), $FD74 (combat graphics), class+29 icons at $DF66/$DF82; any new class id must be covered there or the combat scene jumps to garbage.
- UI limits: hire window 3 troop kinds, item window 9 items + END; merc price is class field +$62 (not +$64).
- Full regression: `SAGA_DEBUG=1 python saga/build.py ... out/dbg.gen` then `TURNS=4 python saga/test_all.py out/dbg.gen 1 40 -j 6` (RAM-driven, ~10 min).
- In-game text is Russian (see docs/saga.md, section "Русская версия"). Story strings stay English in saga/story*.py as KEYS; the Russian is looked up in saga/rutr/ru_*.txt by index (python tools/ru_sheet.py FROM TO, tools/ru_check.py). Dialogue box 22 chars x 4 lines; use backtick for apostrophe (text.py converts).
- Combat scene draws troops with palette line 0 (true colours); the battle map tints the same tiles with team lines 2/3. New sprite art must use line-0 indices (pixelart.HW map) or it looks wrong in combat.
- Original engine bug: reinforcement placement ($145A4 commander, $146EE troops) walks the 24-entry offset table at $31B92 with no end check -> endless loop when the entry area is crowded. Patched in content.py; keep reinforcement/wave spawns in open areas anyway.
- Part I maps overwrite table entries 0..19; Part II must copy map/ai16/waypts from a snapshot (orig_t in campaign.py), not from t[] after Part I is built.
- Stall diagnosis: state long at $FF8010 (6f48 = turn start, 139f8 = prep screen after a defeat); the 68k PC can be found in a GPGX savestate at offset 0x23454 (LE u32).
- Test switches: SAGA_NEAR=n:k:x:y[:size[:class[:merc]]] puts enemy group k next to (x,y) for combat-scene captures (saga/combat3.py); size = troops, class = its commander, merc = its troops' class; SAGA_NOWAVES=1 disables Part II waves.
- $FF311A char->unit table has only 16 entries: player-side units with char id >= 16 (guest allies) overflowed into $FF3158 group counts; stores at $1451C/$1498A are now bounded. Keep guest ally ids in mind.
- Third unbounded placement loop: battle-start troop placement $14BDC (counter $E89E, list $E8AC). campaign.fit_deploy + lint.check_deploy keep a full 8-troop party placeable.
- Jump tests (poke $AEAC) only have Garett+Baldarov; use saga/campaign_run.py (one continuous game S1->S40, ~1h) to catch party-size bugs. Prep states: 130e2 "Select a Leader", 13458 item screen, 139f8 hire, 115d2/11356 deploy who/where. Fallen heroes leave the party for good (engine rule at $196C0).
- Enemy factions: $FF5E7C per group (0 player, 1 AI ally, 2 enemy, 3 monsters hostile to all); original loader made chars >= 74 (initial, $147A4) / >= 68 (reinforcements, $14492) faction 3. Patched to one enemy side in saga/mechanics.py; hostility test is $1A914.
- asm68k pitfalls: writes '0x..' numbers as 0 silently (use '$..'); `#LABEL` as immediate gives 0 (two-pass with a numeric value); code larger than its r.alloc overwrites the next r.add data (assert sizes).
- MD colours are 0BGR: line-0 index 7 = gold (0ae), 5/6 = light blue/blue, 8 = red. Effect-object slots 32-39 are dispatched every frame by the main loop ($4770) but spell effects fill them; my pop-ups are RAM records at $FF0E20 drawn from $4778. Sprite table (SAT) is at VRAM $F000-$F27F; $10E0-$1A00 is overwritten by combat panel text. Pop-up letters live at $F280, strike art at $F820 (empty through whole battles, scanned). Free RAM used: $FF0800-$FF08FF (palette flash), $FF0E00-$FF0EA5 ($FF0EA4 = the Revenant giant's caster). Low ROM below $8000 is now full: $2510-$2545 = T104, reserved vectors $5A-$5F = the giant's GFR trampoline ($54-$59 still free). $4FDA advances a1 (sprite def) - reload it before every call.
- Combat soldiers: objects $9D12+ (60 x $4A); $22 bit0 side (unreliable on arrows), bit2 dead; $23 bit4 commander (HP $2C); $36 descriptor (0 for projectiles), $18(desc) = falling handler + jsr $F4D4. All kills go through $ED54 callers (E970 melee + 7 one-sided sites).
- Betrayal event op 'betray' (events.py A_BETRAY): moves an ally group into enemy slot 8+$FF316A; counts against the 8 enemy groups (campaign.n_betray). Allies that betray need a char id unique within the scenario (58 Oswin, 59 Kestrel are free ids).
- ROM is 1 MB and grows to 2 MB on demand (romlib.Rom.alloc; tools/emu.py maps the whole ROM): the extension area runs $80000..$1FFFFF, SRAM stays at $200001. Test that data above 1 MB works: `SAGA_EXT_HI=1` starts every addition at $100000 (checked 2026-12-17: all 40 load and play). A 2 MB ROM shifts RNG (longer boot checksum): the 'ally dies on turn 3' regression failure moves between S6 and S7 depending on the size (S7 passes TURNS=2).
