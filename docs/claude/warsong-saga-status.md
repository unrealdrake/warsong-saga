---
name: warsong-saga-status
description: "Current state of the Warsong Saga ROM hack (as of 2026-11-28): features done, test recipes, open points"
metadata:
  node_type: memory
  type: project
  originSessionId: 4ea1d57d-7a4b-4d09-8aff-e7f82eec5802
  modified: 2026-12-08T23:54:42.463Z
---

State of Warsong Saga after the 2026-11-27/28 sessions. Engine pitfalls live in [[warsong-saga-build]]; docs in `docs/saga.md` (Russian, kept current).

**Why:** the user keeps asking for gameplay additions and reports bugs from real play in a browser emulator; a new chat must know what exists and how it is checked.

**How to apply:**
- Done and verified in the emulator (full `test_all.py` 40/40, checksum OK):
  - `saga/mechanics.py`: one enemy faction (fix for enemies fighting each other); crit/deadly only for commanders who fight in person, extra hero damage booked via `$EF48` (fixed a false death animation); magic strike for casters (2.5-5.2%/blow, once per battle) with spell-shaped visuals; palette flashes; pop-up words over the striker; status pop-ups ASLEEP/CONFUSED; confused units face the other way; randomised heal AI; sounds via Z80 `$A01FFF` ($2C crit, $2A deadly/bolt, $32 cast, $29 fire/ice, $35 holy/dark).
  - `saga/fx.py`: effect art (bolt, fireball, ice, holy, dark), 32 tiles per kind.
  - `saga/tactics.py`: tactician replacing target choice (`$1AAE8`/`$1AB5E`), story roles from scenario `roles` (defend r / escort / attack), teamwork scoring, Treat when idle (`$1A0C6`), good-ground tile swap (`$1AF7C`, only for empty destination tiles).
  - Betrayal event op `betray` in S14, S23, S28 (Kestrel, char 59), S30 (Brother Oswin, char 58).
  - Fixes: Sword Master has no tier 3 (Baldarov reached it in S1); Royal Soldier removed from hire; S15 lose = the dragon (char 66) enters the city; S2 ambush on turn 5; S3 group moved back.
- Test builds: `SAGA_DEBUG=1` (exception trap), `SAGA_NEAR=n:k:x:y`, `SAGA_CRITTEST=deadly|magic`, `SAGA_SFXTEST=1`, `SAGA_TPOSCOUNT=1`, `SAGA_NOTPOS=1`. Probe scripts were written ad hoc in %TEMP%, not kept in the repo.
- p7 (2026-12-02, AI idle/heal fixes from the user's S1 play, `out/review/fix/p7`): STAYQ (AI commander who stays and attacks nobody treats when hurt or troops lost >10%), retreat gaining <2 tiles = stay, FCAST (engine forecast $EC96 x2: defenders skip losing duels, attackers +8 tiles), defend leash r+4 from home, ASSIST (defender helps a friendly commander within 16 of home: Calais -> king), BLKT $FF6400 (unreachable goal penalised 2 turns). HEAL lone-retreat heal chance 20->50%. test_all 39/40 (S39 passive-player defeat: Baldarov killed, not a crash). Analyzer `out/review/fix/p7/scripts/wasted.py`; observe.py has PROTECT=floor. Second round same day after user screenshots: MOVEQ (HP<=8 commander whose move ends without attack treats instead), NOTGT/NT5 also call STAYQ, lone HOLD commander only attacks from his tile (engine $1ACF0 had sent the S1 Herald off the tower to finish Sabra - reproduced with observe.py POKE/NOMP), HOLD returns home. Lesson: the map 'E' before HP = unit already acted (engine), NOT confusion - don't misread screenshots.
- **2026-12-03: one project folder again, `C:\dev\p\warsong`.** The newer "warsong - Copy" (Dec 1 rewrite: tactics.py TEVAL forecast, hold roles + HELPQ, trained melee net, plus the p7 port MOVEQ/STAYQ/GOTOQ, S1 Herald goto, heal 50%) was moved into it and the old contents deleted at the user's request; "warsong - Copy" no longer exists. Backups inside: `backup/pre_p7`, `backup/Warsong Saga pre_aura.gen`.
- 2026-12-02/03 class/XP changes: class change never lowers AT/DF/MV/MP/cmd/cmd_at/cmd_df (content.py MONO pass); tier-3 auras >= previous +2, cap 10 (TIER3_AURA); Part II enemy commander auras +1/+1 and balance target x1.08 (balance.TIER3_P2; S20/25/29/30/32/35 sit at the engine ceiling); saga/xpcatch.py: hero behind the party average rank (tier*10+level) by 3/8 gets x1.5/x2 XP, hero healing spells +3 XP per unit in the area (hooks $F104, $D430; test_xpcatch.py). Class tree picture: docs/class_tree_stats.png (scratchpad png2.py).
- Smart-AI plan (from a Copilot session, `~/.copilot/session-state/7062a387...`): 1) TEVAL move evaluation with forecast + counter-risk (done Dec 1), 2) danger map + group roles/focus fire, 3) tune weights by training. Dec 2: WSET per-side weight table (WD/WL/WT, danger HP, finishing bonus; SAGA_TEW all / SAGA_TEWE enemies only), tuning in the real engine `out/review/tune` (tune.py/batch.py). 210 battles: no set beat 8/10/16 beyond noise (sd ~30), kept; danger 7 / finish bonus never fired in first 4 turns, left off. Better tuning needs mid-campaign save states.
- Regression notes: `test_all -j 6/8` gives TIMEOUT/FAIL flakes under load (S1/S5/S38 pass alone); "enemy phase did not finish" in S8/S10 = the Baldarov promotion dialog the harness doesn't dismiss; S22 = player menu left open. Copy unit tests: `PYTHONPATH=saga python -m unittest test_tactical_model test_tactics test_scenario1 test_scenario2 test_deployment test_mechanics` (47 OK with test_xpcatch).
- p8 (2026-12-03): S37 enemy phase hung on turn 4: TEENE listed a unit not on the tile map (record flag $40), the engine forecast $1B258/$D8A4 read 0 soldiers and $EC96 looped dbra from -1 (65536 rounds). Fix: FCG guard patched at $1B258 in tactics.py (both tiles must hold a unit with HP>0, else d3=d4=$FFFF). Probe scripts out/review/fix/p8/. FIX_BRIEF packages p1-p6 were all already in the sources.
- p9 (2026-12-03/04, tactics.py): AIDEC/AIEND hooks at $A74A/$A9EA — the engine re-picks the attack at the final tile ($A9D6 -> $1AF7C) after all tactician branches, so a hurt commander who stays with no attack/command now always treats (HP<10). HELPQ is also called for lone commanders (RETQ) — Calais lost her soldiers by turn 3-4 and the help code never ran; help = HP>=7, no enemy adjacent/enemy commander within 3, friend with an enemy within 3; help centre = the friend (r 4), spells only on his attackers; ('hold', r, char) limits whom to help (S1 Calais -> ALFADOR). Tactics block now 0x3000. observe.py got POKE lists (x=255 keeps position — moving a unit by POKE leaves the tile map stale and the AI skips it, a false "idle" repro), HURT=n, KILL=turn:g,g. test_all 39/40: S7 fail = Bayard (lose condition) dies to a passive player, timing-dependent, the old ROM fails it too under another timing.
- 2026-12-08 audit (docs/saga.md "Ревизия 2026-12-08"): new sprites now face RIGHT like all originals (animal bases mirrored, heads turned); wave pairs copy the real commander+troop pair; S16 dragon+Drakes, S35 flock Gargoyles; S5 Lance defend 5; mapgen.repair fixes Part I tile seams (~2120 -> ~500, terrain kept near stamps, SAGA_NOREPAIR=1 to compare), stray wall/bridge stubs removed, S1 bridge. test_all 40/40. test_scenario1 helps_a_friend fails also without the map changes (pre-existing). Next: redraw all 34 new sprites in more detail — NOT recolours ([[sprites-no-recolor]]).
- 2026-12-09: the 12-08 surface fix missed bridges — quilt put a tower/fort stub at the S1 bridgehead (user: "кусок башни") and left water gaps / no bridge in S6, S22, S25, S26, S28, S29, S34. `mapgen.bridges()` (called before and after repair in mapsP1/mapsP2.build) rebuilds every sketched bridge. Old ROM: `backup/Warsong Saga pre_bridges.gen`. test_all 39/40, S7 fail pre-existing (same in test_all_1208b, S7 map unchanged). Lesson: after a map fix, audit all sketch classes against the result, not just seam counts.
- **Part I = remade original levels (mapsP1, stamps allowed); Part II = 20 brand-new maps (mapsP2, no original pieces)** — the user was furious that Part II had used the original maps; never revert that. 2026-12-08 also: terrain_art.py adds tilesets 10-13 (ash/bog/stone/chaos, table $23F10 relocated, ptr $8C6C), mapsP2.THEME picks them; sprites3.py draws 24x24 combat frames, sprites2_classes.BIG classes are 37-tile (handler $1DAA cmd / $0488 merc). S7 repair is picture-only (terrain change stalled enemy phase). Later the same day: sprites4.py redrew 16px INF/ROBE/WRAITH/RIDER-map figures (faces, arms, wings on the back) and portraits.py paints 12 new 48x48 portraits (content.apply uses them before the PORTRAITS fallback).
- 2026-12-09 heal fix (user furious, "сотый раз"): real idle turns were ~0; the problem was hurt commanders at HP 8-9 walking instead of treating (PCMD 22%/8%). Now PCMD 100..95/85/30, PTRP raised, MOVEQ at HP<=9 (follow <=7, goto <=4), healers cast their heal spell instead of resting (mechanics HEAL reads MP table via $1B752), lone-in-danger 75%. Audit tools out/review/fix/p10/scripts (observe.py logs aidec/aiend/fight, healaudit.py [-t troops], runall.py J=, must run from repo root; dis.py renamed disr.py). Backup ROM `backup/Warsong Saga pre_heal.gen`. test_all 38/40: S6 Tiberon / S7 Bayard die to the passive test player (same with old AI). Lesson: "did nothing" in a log is often a missed poll or a 0-damage fight; check fight events and cmd tx/ty.
- Open points: balance with the smarter AI is not play-tested; a broken Baldarov portrait on the hire screen was seen by the user but not reproduced; Magic Arrows uses the 'dark' (purple pillar) look; mercenaries share colours on both sides (engine limitation).
- The user writes in Russian, short messages, tests in a browser emulator and sends screenshots; reply in Russian.
- 2026-12-09 sprites: user called sprites4 figures "детский сад". Foot units redrawn in `saga/sprites5.py` to the ORIGINAL composition (key lesson: big 10x8 head at (2,0) with front/3-4 face and two eyes, shield in front of chest at (2,7), weapon hand at (12,6) raised; body rows 7-15). Riders = sprites4 horse body + sprites5 heads; wolf redrawn heavier. Dispatch in sprites2_classes.material_frames. Comparison script out/review/spr/compare.py; emulator capture out/review/spr/emufight.py (harness end_phase + protect hook shots).
- 2026-12-09 heal round 2: commander HP<=3 always Treat (HEAL hl_y); AI soldiers now Treat too (AIEND no longer commanders-only, TATK at $19ED6 keeps HP<=3 soldiers from attacking, MOVEQ stops HP<=3 soldiers). Treat = +3 HP at once. observe.py env: HURT (enemy cmdr), HURTA (ally cmdr g1-7), HURTT (enemy soldiers). User tests old ROMs too: timestamps are CET (UTC+1).
- 2026-12-09 sprites round 4: user rejected sprites5 too ("детское, нет деталей, силуэта") and refused recolor/heavy edit of originals. New approach: draw each class directly in palette indices (letter map in out/review/spr6/t3.py: k=E black, g/G greens, s/b tan/brown, w/l/d white/grey, y gold, r red, u/v blues, p/m purple/magenta) at the originals' density, realistic-ish proportion (head ~6 rows). Drafts Templar/Ranger/Archsage/Berserker sent 2026-12-09 for approval; game-scale preview t3_game.png.
- 2026-12-09 sprites round 5 (current): user chose the FIRST bright draft ("темнее не надо"; grimmer = dark palette was rejected) and asked for bigger, menacing weapons and attack animation. `saga/sprites6.py` = 19 foot classes drawn in palette letters (DRAW dict), frames_of(): walk2 bob, attack = BLOW overlay (sword down / axe chop / spear thrust) or CAST flare (mages) or SHOOT arrow, guard crouch, fallen. sprites2_classes.pixels() prefers sprites6.PIX. Riders, wolves and 24x24 BIG frames still old — asked user whether to redraw. Regression: S6 known; S7 (test index 7) fails only by RNG timing (Bayard dies with passive player; also on old ROM with a 51-frame delay). Sheets: out/review/spr6/all6.py, game6.py.
- 2026-12-09 projectiles: in the combat scene a class commander/troop throws its sprite's tile 8-9 (16x8 'weapon' tile; engine object $0CFC, frame fn $F66 = tile 8). sprites6.PROJ gives every new class its own (lightning, beam, skull, rune...), used by sprites2_classes.resource. Named heroes (Garett, the S26 Valkyrie char 24...) are drawn with their own character combat sprites, so class changes do not change their look/attack there. Capture tools: out/review/fx/fx2.py (player group PG next to enemy group EG, sky-colour detection of combat frames), fxshot.py (pokes classes; commander graphics are loaded at scenario start so pokes only affect troops/generic).
- 2026-12-09 sprites round 6: user still called sprites6/7 (from-scratch letter drawings, even turned 3/4) childish, "скомканные", not detailed. New approach proposed and sampled: keep an ORIGINAL unit's body skeleton/pose and its density of black line work (orig 2 shield fighter, 67 archer, 32 staff mage, 4 caped fighter), redraw head/helm/hood, shield, weapon, clothes per class. Samples out/review/spr8/s8.py (Templar, Ranger, Archsage, Warlord); waiting for the user's verdict. Free packs checked: zwonky "Knights" CC0 16x16 on OpenGameArt (knights only) — offered as alternative.
- 2026-12-09 sprites round 7: the coordinator relayed that the user also refuses sprites built on the ORIGINALS' anatomy (round-6 samples discarded) - draw from scratch only, originals are just the quality bar. `saga/sprites9.py` (from-scratch 3/4-right figures, 1px limbs, inner black lines, stride legs, real bows) is now what sprites2_classes.pixels() uses; frames/attacks/projectiles still from sprites6. ROM sent as out/Warsong Saga-v9.gen; smoke test S1-S8 pass except known S6.
- 2026-12-09: sprites9 also holds troops 113/116/122 and map figures of all BIG classes (RIDER/WOLF/WYRM/SERP templates + per-class letter maps); ROM out/Warsong Saga-v9b.gen, 39/40 pass. Still old: 24x24 BIG combat frames (sprites3) - next step.
- 2026-12-09: user rejected sprites9 too (cartoon horses, thin necks, big heads). Free 16x16 packs are all chibi; auto-downscaling Wesnoth 72px units (out/review/wes, conv2.py) gives mush. Offered: pixel artist / PixelLab-RetroDiffusion with user's account / original sprites without recolour; awaiting choice.
- 2026-12-09 round 8: user approved the style of Templar (and accepted reworked Pikeman/Hierophant) = Wesnoth-pose-based hand redraw: fills 16x16, flat 2-tone colours, visible faces, dense black lines. saga/sprites10.py (19 foot classes, falls back to sprites9 for troops/BIG) wired into sprites2_classes.pixels(); ROM out/Warsong Saga-v10.gen, 39/40. Next: troops 113/116/122 and riders/beasts in this style once user OKs the 19.
- 2026-12-09 round 9: riders side-on (horse profile after Wesnoth horse, own weapon/horse per class) and beasts (wolves with ruff, dragons, sea serpent vs cobra) approved-ish ('коней пока таких оставим'); in saga/sprites10.py (rider13/beast13). ROM out/Warsong Saga-v12.gen 39/40. Next: 24x24 BIG combat frames (sprites2_classes.big_frames still uses sprites3).
- 2026-12-09 round 14: beasts approved ("ок") in style B = full-frame dynamic poses (user picked B over a low faithful Wesnoth wolf); saga/beasts15.py (B dict, loaded at end of sprites10.py). ROM out/Warsong Saga-v17.gen 40/40. Next: beasts' 24x24 combat frames (big_frames still sprites3 for 98,99,108,121,123,124).
- ROM output: keep ONE ROM, out/Warsong Saga.gen (user 2026-12-09: 'сделай один'); don't create versioned copies (-vNN) — old ones moved to out/old_roms.
- 2026-12-09 round 17: user brought a ChatGPT-made atlas of all 91-124 sprites and preferred it; extracted to game palette (out/review/gpt/ext.py, cells measured by hand, col 4 of the atlas is squeezed so its classes reuse frames) into saga/gpt_atlas.json, applied last in sprites10.py and first in sprites2_classes.big_frames. 40/40.
- 2026-12-09 hero redraw (review round, see [[sprite-review-workflow]]): Tide Lord 98 approved, hand-placed every pixel in out/review/hero (tide11.py = 24x24 stand, tide_frames.py strike/rear, tide16.py + tide16b.txt map 16x16 with levelled trident, tide_sheet.py walk1/walk2, projectile = WAVE in tide_proj2.py). Keeps Tiberon's original horned helm (+gold rim). Not yet wired into the ROM. User's notes that shaped it: "кривой человек / нет чёткости" -> black separators per part like the original; snake "раздавлена" -> arch with a gap; rider eye removed; water-head projectile looked like a fish. Next heroes in queue: 93,95,96,97,99,102,103,109.
- 2026-12-09: Rune Knight (93) main 24x24 frame APPROVED ("Супер") = out/review/hero/rune20.py. Key lesson: hero head + unicorn head copied pixel-for-pixel from ancestor class 16 (orig frame 3: rider rows 1-7 x4-13, unicorn head rows 3-12 x14-23); my own invented heads/noses were rejected as childish/style-breaking. New parts: silver armour w/ gold, big red cape, rune sword, blue mane, legs. Next: strike/rear 24x24, walk 16x16, projectile.
- 2026-12-09: Rune Knight 93 fully APPROVED: rune20.py stand (heads from class 16), rune_frames.py (stand w/ shoulders fix, strike, rear), rune_sheet.py (W1/W2 16x16, PROJ rune crescent), rune_anim.py GIFs. Not in ROM yet. Next: 95 Cavalier Lord.
- 2026-12-09: Cavalier Lord 95 main frame APPROVED (cav2.py; ancestor 13 = same rider+unicorn heads as 16; crown, blue gold-cross kite shield, couched wooden lance + red pennant, purple cape). Other frames/walk/proj in cav_all.py + cav_anim.py, shown, awaiting verdict.
- 2026-12-09: Tide Lord reworked to ancestor heads (user: original had more armour; my horns = ugly/crest). Now tide_heads.py (orig 22 rider head rows 4-12 x5-13 -> rows 2-10 x2-10, serpent head rows 1-11 x15-23 in place, trident re-applied in front; walk = orig walk rows 0-6 + new body). tide_frames.py imports tide_heads; strike shows full serpent head; rear jaws redrawn on the orig head. Backups *_pre_heads.py, *_pre_horn.*, *_pre_clean.*. Awaiting verdict, then 96 Spellblade.
- 2026-12-09: Spellblade 96 (ancestor 16, same heads as Rune Knight): main frame APPROVED = spell3.py (navy armour, dark green cape w/ gold hem, spell orb at chest, blade low slanted back, white tail). Frames/walk/proj in spell_all.py + spell_anim.py, shown, awaiting verdict. Next 97 Bastion (Bayard, orange beast of 19).
- 2026-12-09: Bastion 97 (Bayard, ancestor 19): main frame APPROVED = bast6.py (orig 19 rider+beast; spear removed from in front of the face, halberd w/ wooden shaft forward, navy tower shield gold rim/cross, banded iron plates gold trim on beast hump). Frames/walk/proj in bast_all.py + bast_anim.py; shown, awaiting verdict (projectile reads like a hammer). Next 99 Dragon Lord (Lance, white wyvern 23/24).
- 2026-12-09: Dragon Lord 99 (Lance, ancestor 23): user chose BLACK wyvern variant C (w->d with grey rim, l->p purple, d->n) + very long full-width lance (user idea). Main = drag6.py; frames/walk/proj (purple dragonfire) in drag_all.py + drag_anim.py (strike = orig frame-4 wing-down shift, rear = orig frame 5 raised wing blackened). Shown, awaiting verdict. Next 102 Songkeeper (Mina).
- 2026-12-09: Songkeeper 102 (Mina, ancestor 31) is a SMALL class: 16x16 walk1, walk2, 16x8 projectile, attack, guard, fallen (resource() fr[2:5]); no 24x24. Draft main = song3.py (orig 31 frame 0 + golden harp staff head + gold belt/hem); lyre attempts read as fork/skull. 103 Seraph (ancestor 32) and 109 Valkyrie (ancestor 23!) are small classes too.
- 2026-12-09: Songkeeper: user rejected harp (shield), C/aura ("каша"); wants levitation ONLY in battle, map = walking (no fly move type). Current draft song11.py: Mina head + hand-drawn clean A-line gown (4 colour options) + gold crescent-moon staff. Proposed 24x24 battle frames for her (add 102 to BIG) - not answered yet.
- 2026-12-09: Songkeeper 102 full set drafted (main approved = song13.py red open gown): song_all.py -> SMALL [walk1, walk2], BATTLE [stand levitating, attack, fallen], PROJ golden notes (no outline); song_anim.py -> song_battle.gif/song_map.gif. Levitation = battle frames only, skirt shortened 3 rows + light pool '+'; map walks. Awaiting user approval of frames.
- 2026-12-09: Songkeeper 102 APPROVED (song14.py turned 3/4 body; song_all.py frames, song_anim.py GIFs; battle levitation static). Seraph 103 (ancestor 32, T_FLY, small 16x16) started: seraph3.py draft = orig 32 head+staff shifted right 1px, white robe + gold stole, narrow wing at x0-3 behind back (reads weakly, too narrow), hover with shadow. Shown to user (seraph3.png), awaiting verdict; wing needs widening.
- 2026-12-10: Seraph 103: seraph4.py draft - wing widened to 4 px x 13 rows (arched top, coverts + dark line, w/l feather stripes, tips stepping down-left), robe back narrowed by 2 px so the wing fits; black line between wing and head/robe. Shown to user (seraph4.png), awaiting verdict.
- 2026-12-10: Seraph 103: user asked to make the wing better; seraph5.py (variant E, W env picks A-E) = arched top, white coverts, two tiers of long feathers shaded c/u like the robe, lit tips stepping down-left. Grey vertical stripes (v4) read as a curtain. Shown (seraph5.png), awaiting verdict.
- 2026-12-10: Seraph 103 main frame APPROVED (seraph5.py, wing variant E). Full set drafted: seraph_all.py -> SMALL [walk1 = main, walk2 = wing down-stroke 2 rows lower], BATTLE [stand = main, attack = staff tines white-hot + spark/glow, fallen = orig 32 fallen head + folded wing sloping right + lying white robe with gold belt/hem], PROJ holy light bolt (white core, gold rim, blue trail); seraph_anim.py -> seraph_battle.gif / seraph_map.gif, seraph_sheet.png. Awaiting user verdict.
- 2026-12-10: Seraph 103 fixes per user ("поправь, почётче"): attack = glowing trident (white tines, gold light between, white sparks, blue glow at back; star/orb versions read as a gold block); fallen = wing sloping right + skirt flaring to the ground with diagonal gold hem. Regenerated sheet/GIFs. Awaiting verdict.
- 2026-12-10: Seraph 103 APPROVED ("го"): seraph5.py main, seraph_all.py frames, seraph_anim.py GIFs.
- 2026-12-10: Valkyrie 109 (Vesna, ancestor 23, small 16x16) started. User chose PEGASUS (not the wyvern) and blonde hair + winged helm. valk4.py: rider head = orig 23 walk1 rows 0-6 pixel for pixel, recoloured (hair u/c->y, n->b; horns->white wings); pegasus head hand-drawn as a 4px band at 45 deg (ear, one eye, nose at frame edge) on a white neck; steel cuirass + blue cape; wing swept down-back with c/u feather stripes; two near legs, dark hooves. valk1-3 were white mush / dog head / stick head. Shown, awaiting verdict.
- 2026-12-10: Valkyrie: user "pegasus not great, maybe a dragon, black for example". valk5.py/png compares Dragon Lord 99 walk | A pegasus v5 (hind leg folded, helm wings tidied) | B black wyvern (= nearly Dragon Lord) | C ancestor white | D blue wyvern; dragon variants = orig 23 walk1 body recoloured + valk4 rider head + blue cape + spear. Awaiting choice.
- 2026-12-10: Valkyrie: user rejected the wyvern variants ("это гриф, а не дракон") and asked for the original BOSS dragon -> class 59 (silver-black, blue crest; Ash Wyrm 108 is also based on 59 but red). valk6.py: orig 59 walk1 pixel for pixel + Vesna head (valk4) on its back at top-left; E = original colours, F = darker (w->l, l->d, d->n). Shown valk6_E/F.png, awaiting choice.
- 2026-12-10: Valkyrie: user picked F (dark 59) and asked "Весну мельче + копьё". valk6.py variant G (valk6.G main): hand-drawn small Vesna (4px head: steel helm with white wing, blonde hair, one eye, blue cape, cuirass) at top-left, upright spear at the left edge (white/grey point, gold ferrule, brown shaft). Shown valk6_G.png.
- 2026-12-10: Valkyrie: user "героя плохо видно, смазано и перегруженно". valk6.py variant H (G = main): dark dragon cleaned to 2 greys + black (d no longer -> navy speckle; blue crest/claws, red eye kept), brighter Vesna (white helm, cape with light-blue edge, cuirass). Shown valk6_H.png.
- 2026-12-10: Valkyrie: user "копьё вправо, лицо плохо видно". valk6.py variant I (G = main): head moved to the left edge, face 3 px of skin with the eye in the middle + chin, spear upright on column 6 right of her (tip white/grey over the crest, brown shaft to her hand, black line to the dragon). Shown valk6_I.png.
- 2026-12-10: Valkyrie: user "копьё не вертикально, а длинное поперёк всего дракона; плоская голова некрасивая". valk6.py variant J: round head (helm dome narrow top / widest at brim, blonde hair falling behind to the shoulders, face 3 px, rounded chin), long lance on row 8 across the whole frame via drag_all.lance(), black line only above it (row 9 keeps the dragon). Shown valk6_J.png.
- 2026-12-10: Valkyrie: user "как будто дед" (white helm dome = grey hair). valk6.py variant K (last block, G = main): no helm, long blonde hair crown to shoulders (white glint, gold, brown at back), small white wing at the temple, small profile face; lance across the dragon. Shown valk6_K.png.
- 2026-12-10: Valkyrie: user "дурацкая жёлтая голова, сделай башку в стиле Тиберона". valk6.py variant L (last block, G = main): orig 22 walk1 rows 0-7 cols 0-8 pixel for pixel (closed helm, visor, small face, shoulders; his serpent cols 9+ excluded), his horn (row 0 cols 8-10) -> white wing, blonde lock at the back (1,4-6), lance on row 8 where his trident was. Shown valk6_L.png.
- 2026-12-10: Valkyrie: user "всё делай" -> valk6.py variant M (last block, G = main): wing 2 px from the helm with black next to the crest, blue shoulders, dragon brown leftover under the lance -> grey, left horn pixel back to grey, black above the lance only next to light, blonde braid down her back. Shown valk6_M.png.
- 2026-12-10: Valkyrie 109 main frame APPROVED (valk6.py variant M = valk6.G). Full set drafted: valk_all.py -> SMALL [walk1 = main, walk2 = main + dragon legs from orig 59 walk2 (rows 10-15)], BATTLE [stand = main, attack = lance point white-hot + sparks, claws raised 1 row, fallen = dragon lying with its head (walk1 crest/eye/snout) on the ground at the right, dark hump body, her Tiberon helm + braid + blue shoulder slumped on its back], PROJ = blue lightning bolt (white core, light blue, blue edge, no outline); valk_anim.py -> valk_battle.gif / valk_map.gif, valk_sheet.png. Awaiting verdict.
- 2026-12-10: Valkyrie 109 APPROVED ("поправь падение, потом встраивай"): fallen = dragon lying low, Vesna slumped on its back, lance dropped on the ground (valk_all.py). Hero group WIRED INTO THE ROM: out/review/hero/export_heroes.py -> saga/hero_art.json (9 heroes: small walk1/2, battle 16x16 or big 24x24, proj); sprites2_classes.hero_art() is read first by pixels(), big_frames(), resource(); 97 Bastion added to BIG (37-tile, handler $1DAA like the other riders). Checks: all 9 class resources decoded from the built ROM == hero_art.json; combat sweep (near ROM SAGA_NEAR=23:4:46:19, SEQ=C,DOWN,C,DOWN,C,C) 9/9 no exception (enemy commander art is loaded at scenario start, so the sweep shows old art - it only proves no hang); Vesna (ally char 24 in S23) shows the new dragon on the map. Note: named heroes use their character combat sprites, the class battle frames show for generic units of the class.
- 2026-12-10: user: "надо доделывать абсолютно все новые спрайты". Remaining 25 classes (out/test/todo_classes.png: ancestor vs current ROM art): tier-3 91,92,94,100,101; enemies 104-108,110-112; mercs 113-124. Started Sword Saint 91 (ancestor 7, small): saint2.py = orig 7 head rows 0-5 pixel for pixel + hand-drawn red cape, steel cuirass, gold belt, tassets/greaves, long sword raised diagonally forward-up with gold cross-guard, black line to the body. Shown saint2.png.

- 2026-12-10: регрессия S6 после встраивания героев — не баг арта. Другой размер ресурсов сдвигает тайминг → ГСЧ,
  гость Тиберон погибал в фазе врагов, тест висел на его реплике «The tide... recedes...». В test_all гости S6 теперь
  защищены (как S29/S39). Полный прогон `test_all.py out/dbg.gen 1 40` — 40/40.
- 2026-12-10: Sword Saint 91 — БОЛЬШОЙ класс (бой 24×24). Стойка одобрена (saint10: голова предка 7 над грудью, плащ прямо
  под затылком — иначе «горбатый», меч под 45° с остриём внутри кадра). Низ: штаны/«валенки»/длинный плащ «на колёсах»
  отвергнуты, выбран вариант C из saint11 — красный плащ запахнут спереди, ближняя нога в латах из разреза.
  Все кадры: saint_all.py (S стойка, A выпад, B замах, W1/W2, PROJ стальная волна), saint_anim.py. Ждёт «ок».
- 2026-12-10: Sword Saint 91 ОДОБРЕН («норм»): saint_all.py — главный. Встраивать вместе со следующей группой
  (добавить 91 в BIG в sprites2_classes и в export_heroes.py). Дальше 92 High King (предок 8: корона, посох с синей сферой).
- 2026-12-10: High King 92 — большой класс. Стойка одобрена (king8: голова предка 8 + большая золотая корона, белый
  меховой ворот, синий камзол с золотом, синий плащ, нога в латах, скипетр со сферой). Отвергнуто: «смято и неясно»
  (мелкая мозаика, красный шарф предка), серая пластина под головой. Все кадры: king_all.py, king_anim.py. Ждёт «ок».
- 2026-12-10: High King 92 — «молния огромная»: fx.CLASS_KIND[92]='bolt' (вертикальный разряд с неба вместо золотого
  столба), MAGIC в mechanics.py: класс 92 бьёт гарантированно раз в бой (проверено в near.gen: при том же ГСЧ класс 8
  без удара, 92 с ударом); у молнии убран звон $39 (только гром $2A); bolt32 стал уже (все молнии). Снаряд 16×8 —
  ломаная молния (king_all.py). Гинелон (слова пользователя) — последний босс перед Хаосом. test_all 40/40.
  Открыто: у «святого» удара звук попадания $22 — это крик класса (пользователь слышал «кричит девушка»).
- 2026-12-10: High King 92 ОДОБРЕН («да. ок»): king_all.py главный. Звук попадания «святого» удара $22 (крик класса)
  заменён на короткий звон $3B. Встраивать 91+92 со следующей группой. Дальше 94 Star Ranger (предок 9).
- 2026-12-10: Star Ranger 94 — пользователь: «у Гинелона не так: сбоку начинается вертикальная молния и движется в другую
  сторону». Изучено: Гинелон = персонаж 64, класс 54 Wight, обработчик боя $22E4 (как у 32 Saint и 102 Songkeeper):
  $23F4..$2545 спавнит невидимый «ударник» $2560 (3 px/кадр, бьёт всех на пути, след $1954) и 4 куска молнии $2654
  (тайлы $28A-$28E). Сделано: pixelart.anim_handler(94) = $22E4; перехват $23F4 → для класса 94 грузит набор 'flame'
  в FXV и ставит кускам свой кадр (FTILE, мигает отражением) и списки 32×32 (y −32/−64/−96) — всё в свободных
  байтах $44B0 (адреса словом). flame32 теперь с периодом 16 (столб без швов). Гарантированный магический удар 94
  снят (CLASS_KIND[94]='flame' оставлен). Проверено в near.gen (класс 94 на Гарете): star_sweep.gif. Ждёт «ок».
- 2026-12-10: огненный столб Star Ranger ОДОБРЕН («ок»), добавлены языки пламени: верхний кусок — fx.flamecap32 (три
  языка, низ стыкуется со столбом), в наборе 'flame' он заменил вспышку (тайлы 16-31; FTILE2 = FTILE+16, трамплин $44C8).
  91 Sword Saint и 92 High King ВСТРОЕНЫ: BIG += {91, 92}, export_heroes += saint_all, king_all → hero_art.json.
  Проверено в эмуляторе (новый тест-ключ SAGA_NEAR n:k:x:y:size:class, campaign.py): на карте и в бою новые модели,
  у 92 гарантированная молния, зависаний нет (rom_91/92.gif, .png).
- 2026-12-10: Star Ranger 94 v4 ОДОБРЕН («ок, делай остальные кадры»). Все кадры: star_all.py (S = star4, A бросок —
  рука вперёд, раскалённая звезда с искрами; B замах — большая звезда стойки над плечом; W1/W2 — голова предка 9
  пиксель в пиксель, чёрное тело; PROJ — раскалённая звезда с огненным хвостом), star_anim.py → star_battle.gif
  (огненный столб с языками идёт через поле), star_map.gif, star_sheet.png. Ждёт «ок». При встраивании: 94 большой
  (24×24), а обработчик Гинелона $22E4 рисует 16×16 — нужен гибрид: таблица больших классов $2094 с состоянием атаки
  $2392, таблица и трамплин инициализации — в мёртвых байтах $23FE-$2545 (после перехвата $23F4).
- 2026-12-10: Star Ranger GIF переделан («нет анимации», «переделай гиф»): выбегает, крутя 3 боевых кадра (как движок
  у больших классов), замах, бросок, столб; W2 с покачиванием корпуса; копии в MP4. «Уродская штриховая линия»
  после столба → языки пламени, мерцают и догорают. В игре след сейчас — общие клубы $1954 (дым/огонь); при
  встраивании сделать для 94 след из языков пламени.
- 2026-12-10: Star Ranger: пользователь «может, сюрикен не в тему?» → огненная пятиконечная звезда (star5.py, «давай»).
  star_all.py переделан: S = star5 (звезда над открытой ладонью), A — рука выброшена вперёд, звезда поменьше улетает
  вверх-вперёд, B — звезда разгорается (языки с лучей), ходьба — звёздочка перед грудью, PROJ — огненная звезда с
  хвостом. Ждёт «ок».
- 2026-12-10: Star Ranger: «звезда переходит в столб огненный» → в GIF звезда летит по дуге, падает, вспыхивает, из
  вспышки снизу вверх вырастает столб и идёт через поле; рука пустая (star_all.EMPTY/THROWN — только для анимации),
  новая звезда загорается в руке в конце. При встраивании: в игре столб должен вырастать из земли (куски $2654
  появляются снизу вверх) и оставлять языки пламени вместо клубов $1954.
- 2026-12-10: Star Ranger GIF: звезда стремительно летит вперёд и из центра рвётся в столб вверх и вниз (пользователь:
  «по-детски» про дугу и рост от земли). Пробежка в начале убрана: я ошибочно написал, что командиры выбегают;
  по записи эмулятора (High King) командир стоит на месте весь бой.
- 2026-12-10: Star Ranger 94 ОДОБРЕН и ВСТРОЕН («вставляй»): BIG += 94, export_heroes += star_all. Движок: 94 —
  гибрид: копия обработчика $1DAA с таблицей T94 = $2094, где атака = $2392 Гинелона (таблица и трамплины в мёртвых
  $2400.., pixelart.STAR_HANDLER = $2436). Столб раскрывается из середины (STAGE меняет списки спрайтов кусков:
  2 кадра всё в середине, 2 кадра наполовину, потом целиком), свой ударник HITL (копия $2564) оставляет вместо
  клубов $1954 языки пламени FLOBJ (44 кадра: высокий+низкий, потом низкий). Набор 'flame' перестроен: столб 0-15,
  шапка 16-27 (без пустых верхних углов, три спрайта), языки 28-31. Эмулятор (near94.gen, SAGA_NEAR …:0:94):
  rom_94.mp4/.gif, rom_94_open.png. Полёт звезды до раскрытия в игре не сделан.
- 2026-12-10: Star Ranger: «часть тела исчезает» — лимит VDP 20 спрайтов на строку: языки пламени были по 2 спрайта и
  44 кадра. Теперь FLOBJ — один спрайт 8×16, 28 кадров (как клубы $1954), высокий/низкий по x. Проверено
  покадрово (160 кадров): герой целый; провал в кадрах ~93-110 — дым от удара по нему, как у всех. test_all 40/40.
  Урок: эффекты на линии земли считать в спрайтах (≤ 20 на строку вместе с бойцами).
- 2026-12-10: аудит «чтобы ни при каких атаках не было таких косяков»: saga/spritecheck.py читает SAT из VRAM
  (сериализованное состояние) и считает кадры, где боец срезан лимитом VDP из-за наших эффектов. Найдено: всплывающая
  надпись «MAGIC STRIKE!» была по спрайту на букву (13 на строке) — теперь до 4 букв в спрайте. Перегруз строк
  «толпой» больших юнитов без наших эффектов — поведение движка/оригинала.
- 2026-12-10: Star Ranger: «чуть медленнее звезда в столб, и пусть звезда исчезает из рук». В игре: кадр удара A —
  бросок с пустой рукой (star_all.BIG = S, A0, B); атака: 8 кадров S, 8 кадров B, бросок; после броска SRFI
  держит пустую руку до конца столба (HEND в ударнике). Звезда — тайл 31 набора flame (8×8, fx.STAR8), летит 8
  кадров со скоростью столба, потом 4 ступени по 3 кадра (STAGE, таблицы BOTL/MIDL/CAPL). Низкий язык — тайл 30
  (8×8). spritecheck 94: худшая строка 18 спрайтов, срезов 0. Видео: rom_94.mp4, rom_94_star.png.
- 2026-12-10: Archsage 100 (предок 27 Arch Mage), большой 24×24. v4 с посохом — «сильно похож на оригинал»; v6 —
  без посоха, руки вперёд, молния между ладонями, чёрно-синяя мантия с золотым швом, фиолетовый плащ с красной
  подкладкой, шипастый воротник; голова предка пиксель в пиксель. Атака (макет arch_anim.py, arch_battle.mp4 /
  arch_battle_hero.mp4): заряд 0,9 с, затем 10 горизонтальных ломаных молний (все разные) — каждая в своего бойца
  отряда (в одиночного командира все 10), гром $2A на каждой, крик $21 у каждого сражённого (канал B). Заряд —
  «сирена» ОДОБРЕНА («супер»): гул $24 + PSG с 68000 каждый кадр: шумовой канал в режиме periodic от тона 3
  (период 63→10, ~110→700 Гц) + тон 2 чуть выше (биения), громкость растёт, обрывается первой молнией.
  Звуки игры записаны по одному из эмулятора: SNDQ $FF0E98 = n, перед этим $FE глушит музыку
  (scratchpad sfxrec.py). Крик класса — слово +$7E записи класса ($2C542 + 128·класс). Дальше: кадры ходьбы/снаряд
  (arch_all.py, arch_sheet.png, arch_map.gif/mp4) ждут «ок», затем встраивание: молния в каждую цель.
- 2026-12-10: Archsage 100 ОДОБРЕН («ок, вставляй») и ВСТРОЕН. BIG += 100, export_heroes += arch_all, pixelart
  ARCH_HANDLER $24EC. Механика (mechanics.py, блок после Star Ranger): ATK100 — заряд 54 кадра (гул $24, сирена PSG
  SIREN/SIRTK), ARCHGO — заклинатель CAST (объект $6544): 10 молний раз в 13 кадров, цель — следующий враг из $E7CC,
  гром $2A каждый раз (SNDT сбрасывается), вспышка FLASH, через 2 кадра бросок $ED54 и убийство как в $2564; начало
  молнии — от текущего положения рук. BDRAW в конце $EBE6 ($EC90) рисует молнию последней. Эмулятор:
  rom_100_squad.mp4 (против отряда), rom_100_cmd.mp4 (одиночный командир). spritecheck 100: срезов бойцов 0.
  test_all 39/40: S7 встал на ходу врага на сюжетной реплике Баярда («They're on the walls! Highness, forgive me!»),
  харнесс не листает диалоги в фазе врага; ROM без кода Archsage S7 проходит — событие зависит от случайности боя
  (код 100 в S7 не работает). Проверить при следующем полном прогоне.
- 2026-12-11: Hierophant 101 (предок 28 Bishop) ОДОБРЕН и ВСТРОЕН. Путь: v2 митра/посох — «сильно похож на оригинал»;
  v4 нимб/алая мантия — «стог сена»; v6 боевой жрец с молотом; v9 огромный плащ — «жирное непонятное»; v12/v14 —
  «гора, бочка на колёсиках», «толстый фонарь, нет угла 45°»; v16 (развёрнут на 45° как Songkeeper, узкий
  фиолетовый плащ с золотыми отворотами, серая ряса, белый орб в обеих руках) — «лучше». Главные скрипты: hiero16,
  hiero_all (S стойка, A выстрел, B зарядка, шаги 16×16, снаряд 16×8), hiero_anim (макет со звуком).
  Звук: заряд «тзззз» (шум PSG periodic, 60→230 Гц, треск) — «норм»; луч — хриплый писк ~3,1 кГц, «выше, жёстче».
  Луч: «быстрее и жёстче» — в игре 32 px за кадр до края, вспышка, горит 36 кадров, мерцает.
  Встраивание: 101 делит с Archsage обработчик ARCH_HANDLER/T100/трамплины (свободных байт ниже $8000 нет);
  ATK100/ATKST/CAST/BDRAW различают его по классу бойца своей стороны ($FFE3DA/$FFE422). Луч бьёт всех врагов
  (бросок $ED54 при проходе фронта и раз в 12 кадров, пока горит), рисуется последним (fx.beam_set, куски 32×8),
  начало луча следует за орбом. Эмулятор: rom_101_squad.mp4 (отряд лёг весь), rom_101_cmd.mp4.
  test_all 39/40: снова только S7 (ход врага встал на сюжетной реплике, как после Archsage; известная проблема харнесса).
- 2026-12-11: Revenant 104 — ГИГАНТ (формат Хаоса, класс 60: тело + части-объекты, 130 тайлов; в бою с отрядом
  проверено в эмуляторе — chaos_battle.mp4). Пользователь просил Дарксола (Shining Force) — отказано, вместо него свой
  рогатый колдун-владыка. Путь: rev1–rev8 (24×24) → «а это большая модель, как Хаос?» → giant1–4 (48×80) → v6 «доработай
  все детали» → v7/v8 «разверни вполоборота как Иерофанта» / «как будто вышел ко мне спиной» (лицо шлема шире, оба
  глаза) → v9 «костюм в голубой-чёрный» → v10 «чернее, меньше красного» (чёрный доспех с синим кантом/отливом,
  чёрный плащ с красной подкладкой, красная вставка спереди) → v11 «в районе рук сливается» (обе руки перерисованы).
  ОДОБРЕН v11 (giant11.py; база giant7base → giant8 оверлеи → giant10 цвета → giant11 руки), размер 48×80, с отрядом.
  Атака ОДОБРЕНА («все норм», макет giant_anim.py → rev_battle.mp4/gif): заряд — пламя в поднятой руке раздувается
  в шар ~52 px перед ним (тззз PSG, растёт), взрыв — 3 мега-разряда в небо, небо тёмно-фиолетовое, гигант темнеет
  вдвое, глаза разгораются красным (свечение вокруг); шар остаётся и всё время бьёт молниями вверх, пока с неба
  падают 10 толстых ветвистых фиолетовых молний — каждая в своего бойца, гром на каждой, вспышка у земли; финал —
  резко вскидывает посох, огромная жёлтая молния из черепа в небо и с неба в командира (11-й удар).
  Дальше: кадры получения урона и падения, потом встраивание (свой обработчик по образцу $3478, посох — отдельная часть).
- 2026-12-11: Revenant 104 — удар и смерть ОДОБРЕНЫ («ок, встраивай»; макет giant_death.py → rev_death.mp4:
  удар — звук $3B (не $22 — это женский голос), кадр пропадает, откат на 2 и 1 px; смерть — мерцание, рассыпание по тайлам
  снизу вверх с искрами, глаза последними, $24 + гром + рык PSG). ВСТРОЕН: saga/giant104.py + giant104.json
  (экспорт out/review/hero/giant_export.py), код в mechanics.py (блок «Revenant (104)»), описание — docs/saga.md.
  Эмулятор: rev_ingame_g1.mp4 (атакует отряд упырей), rev_ingame_g2.mp4 (защищается, в конце принудительная смерть).
  Карта: шаги 16×16 у 104 пока старые (серый рыцарь) — нужен черновик на одобрение.
