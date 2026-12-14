---
name: hero-sprite-lessons
description: Checklist distilled from the Tide Lord + Rune Knight redraw rounds (2026-12-09) - what the user always flags on hero/class sprites; apply BEFORE showing a draft
metadata:
  type: feedback
---

User asked (2026-12-09, after Rune Knight approval): "сделай выводы о поправках, чтобы мы не обсуждали одно и то же с другими персонажами". Rune Knight took ~20 rounds; most were the same few mistakes. Check every draft against this list before sending it.

**Why:** each repeated mistake cost a full round of the user's time and tokens; the approved results came only when these points were respected.

**How to apply - order of work per hero:**
1. Start from the ancestor's ORIGINAL 24x24 frame (orig.frames(orig.tiles(cid))[3]) and keep its heads pixel-for-pixel: the rider's head and the mount's head (Rune Knight approved only after copying class 16's rider + unicorn heads). New work = armour, cape, weapon, barding, legs, effects. Never invent a new face or mount head from scratch - mine were "месиво", "сплющенное", "детский нос", "конь улыбается", "плюшка".
2. Keep the mount species of the ancestor (16 = unicorn, so Rune Knight = unicorn; Bayard = orange beast of 19; Lance = white wyvern 23/24; Vesna = winged mount).
3. Pure side view facing right. Face = profile in the original's style: one eye, NO protruding nose (the user called it childish / style-breaking).
4. Head must be original size (~8x8 at 24px), not squeezed to 6px and not a fat rectangle.
5. Mount legs: only the two near legs clear, far ones a dark sliver; long adult legs (no pony/dachshund/table/bulldozer); hooves dark.
6. Black 1px line between every part: head / cape / body / weapon / mount (colour touching colour = "нет чёткого деления").
7. Strong shading: 3 tones per material, light upper-left, real shadows (user said "слабые тени").
8. Top-tier heroes need grandeur: big cape, gold trim, plume/crest; bigger, menacing projectile ("высший класс").
9. Projectile must read as the intended thing (Tide's water-head read as a fish - user picked a wave).
11. Cape must END in a clear hem with a black line before the mount's rump; mount tail in the ancestor's colour, never the cape/hair colour (Cavalier: navy tail under purple cape = "странный переход плаща на коня").
12. Nothing dangling under the mount's head (a pennant there read as "красная штука"); keep the area under the head clean.
13. No black slabs: separators are 1px lines, never 2 full black rows or a black band across the mount's body (weapon outline only on the open-air side + one shadow line). After recolouring, hunt leftover ancestor colours (class 16/13 red scarf dot read as "краснота").
14. Never run automatic cleanups over approved art: an auto "no 2x2 black" pass widened Tiberon's serpent horn/crest and the user called it "уродский". Fix approved frames by hand, pixel by pixel, and diff against the approved version before showing.
15. Never recolour the ancestor's body pixel-by-pixel into new colours (Songkeeper: Mina's noisy robe mapped to red/purple/white = "мешанина, каша"). Keep the head, then hand-draw the body as clean big shapes, 3 tones in bands (light left, shade right, 1-2 fold lines).
16. 16x16 small classes have no room for effects (aura dots read as noise); offer 24x24 battle frames instead of cramming.
10. Don't mis-scope: "доведи основной кадр" = finish the main 24x24 frame first, then the other frames.
Workflow: main frame -> user OK -> strike/rear 24x24 -> walk 16x16 + projectile + sheet + battle/map GIFs -> user OK -> next hero; insert into ROM only after the whole hero group. See [[sprites-no-recolor]], [[sprite-review-workflow]].
17. Final-tier classes (2026-12-10, Sword Saint): "на последнюю степень всё должно быть максимально серьёзно, величественно,
    воинственно, опасно". No pale/white robes for warriors (the white cuirass of saint2 read as "белая ряса"): dark armour in the
    ancestor's colours, gold trim, a big cape, a long weapon held ready. Offer 24x24 battle frames for small classes.

18. (2026-12-14, Herald 107 / Ash Wyrm 108: 14 and 20 versions) Concept from the story first: grep the class's lines in saga/story*.py
    ("a figure in a white mask", "came and went like smoke") and write the image in 2 lines before drawing; my invented horn-herald
    cost 7 rounds. Two image-level critiques of one silhouette ("смешной", "детский", "собака") = change the concept, not pixels;
    give 2-3 variants of a contested part side by side.
19. Hand-drawn letter grids only: geometric capsules with auto-shading and downscaled foreign tiles (Wesnoth, DCSS) were mush every time.
20. Dragon silhouette: long legs + short back + upright neck = dog. Use a long S-neck, membrane wing with fingers and scallops,
    a serpent body, short clawed legs (lindworm) or none. Standing figures show feet/boot toes and a ground shadow (else "levitating").
    Masked/faced characters face 3/4 toward the viewer. Slim adults: robe ~9-10 px wide in 24x24, hood not wider than the shoulders.
21. Big classes (BIG, riders' handler $1DAA): frames are stand, strike, WIND-UP - the third frame is shown before the strike, not as a
    death; a fallen frame there makes the unit lie down at the start of the battle (caught in the emulator, Herald v14).
