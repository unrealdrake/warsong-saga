---
name: sprites-no-recolor
description: "User rule: new class sprites must be genuinely new art in the game's style, never recolours of original sprites"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 0e4aa27c-297c-4070-a565-50afe2b81358
  modified: 2026-12-08T16:31:02.685Z
---

New classes/units/heroes in Warsong Saga must get newly drawn sprites in the game's style — never a recolour or kitbash of an original sprite ("это же паль"). Stated 2026-12-08 when I showed a recolour sample; an earlier recolour version (saga/sprites.py) had already been dropped for the same reason.

**Why:** recolours read as cheap copies of the original units; the user (and their son, who called the current hand-drawn set "toy-like, weakly drawn") want serious, detailed, original pixel art.

**How to apply:** improve the hand-drawn pipeline (saga/sprites2*.py) — more tones, texture, realistic proportions, all frames facing RIGHT like the originals (see [[warsong-saga-build]]). Do not propose recolours as an option again.

**Standing sprite rules (user, 2026-12-09, "запомни раз и навсегда"):** every sprite fills the whole 16x16 frame like the originals; straight, even lines (nothing crooked); adult proportions (no big heads, no cartoon/pony horses); real detail (faces with eyes, 2 tones per material, dense black inner lines); every unit its own look (no one template in different colours). What worked: Wesnoth (GPL) unit poses as reference, redrawn by hand pixel by pixel (saga/sprites10.py). Hand-drawn animals at 16x16 keep failing (wolf reads as cat/dog) — show ONE sample before doing a batch.

**Art-direction rules (user, 2026-12-09, from a ChatGPT critique the user endorsed — "запомни детально"):** no cartoonishness at all. Check every new sprite/portrait against:
1. One detail level across all units (no polished unit next to a schematic one).
2. Volume, not flat fills: every material (armour, cloth, hide, scales) gets dark/mid/light tones.
3. No over-bright areas — dragons, mages and shiny armour were the worst (pure white/red/yellow blobs); keep highlights small.
4. Readable silhouette per class: classes must be told apart by shape (mount, weapon, headgear, cloak), not by colour.
5. One lighting model for all: light from upper-left, shadow lower-right, metal = black-dark-mid-1px white glint, same rule everywhere.
Also: sprites must be full-frame and uncut (no cropped edges/atlas border lines, whole silhouette visible, ground shadow); a hero's tier-3 class keeps the hero (and his mount/identity, gender) — e.g. Tiberon's Tide Lord must stay a rider, never become a plain serpent/beast.
**SIDE VIEW (user, 2026-12-09, "запомни!"):** all new unit sprites are pure side view facing right, never 3/4. Faces are profiles in the game's own style (ONE eye, no protruding cartoon nose - see [[hero-sprite-lessons]]). Horses/mounts: only the two near legs drawn clearly, far legs at most a dark sliver behind them (four separate legs looked like a table/bulldozer). Horse head = long wedge hanging from the poll, flat underside, no black dots for bridle/mouth on the muzzle (they read as a smile). Keep a black line between head, cape and body (no colour touching colour).
