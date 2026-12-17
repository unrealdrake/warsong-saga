# Описания новых юнитов и героев для генерации другим ИИ

Лист с текущими спрайтами: `out/review/hero/all_units.png`. У каждого класса три боевых кадра (стойка, удар,
третий кадр: падение, замах или зарядка), справа кадр карты 16×16. Гигант 104 — `out/review/hero/all_units_giant104.png`.
Общий блок стиля вставлять перед каждым юнитом.

## Общий стиль (вставлять в каждый запрос)

16-bit Sega Mega Drive / Genesis tactical RPG battle sprite sheet, in the style of Warsong / Langrisser (1991).
Pixel art on a flat solid background. One unit per sheet, facing right in a 3/4 view. Frames side by side:
1) idle stance, 2) attack (weapon swung or spell cast forward), 3) third pose as listed for the unit,
4) small map figure. Battle frames are 24×24 px for large units or 16×16 px for small ones; the map figure is
16×16 px. At most 15 colours, hard 1-pixel black outline around the figure, and 1-pixel black lines that separate
every part (head, armour plates, arms, cloak, weapon, mount). Each material in 3 tones (light, mid, shadow) plus a
1-pixel white highlight on metal. Light from the upper left. Adult heroic proportions: head about 1/6 of the
height, never chibi or cartoonish. A clear, recognisable silhouette, with no noise and no mush of effects.

---

## Герои (повышения классов игрока)

**91 Sword Saint** (большой, предок — 7). Samurai swordmaster in dark lacquered armour, red cloak wrapped across
the front, long nodachi held at 45°. Attack: a wide forward slash. Third frame: falling.

**92 High King** (большой, 8). King in a large gold crown and a long royal-blue cloak with gold trim, holding a
sceptre with a glowing orb. Attack: sceptre raised, lightning from the sky. Third frame: falling.

**93 Rune Knight** (большой, 16). Knight on a white horse, blue-steel armour with a red cape, a sword with
glowing blue runes. Attack: a lunge, runes flaring.

**94 Star Ranger** (большой, 9). Ranger in a black suit with a red-and-gold cape, holding a blazing fiery star.
Attack: a pillar of fire. Third frame: falling.

**95 Cavalier Lord** (большой, 16). Commander on a white warhorse, blue-and-gold armour, crowned helm, long lance.
Attack: a lance charge.

**96 Spellblade** (большой, 16). Battle-mage knight on a white horse, green-and-blue robe over armour, a sword
crackling with cyan magic.

**97 Bastion** (большой, 19). Heavy armoured knight on a golden armoured warbeast, tower shield with a blue cross,
an axe raised. Attack: a shield bash and chop.

**98 Tide Lord** (большой, 22). Rider on a blue sea serpent, silver armour, a golden trident. Attack: a trident
thrust with water splashing.

**99 Dragon Lord** (большой, 23). Rider on a black wyvern with spread wings, a very long lance. Attack: a diving
lance strike.

**100 Archsage** (большой, 27). Old archmage without a staff, dark-blue robe, purple cloak with red lining,
lightning crackling between his palms. Attack: a charged bolt.

**101 Hierophant** (большой, 28). High priest turned 45°, narrow purple cloak with gold lapels, a glowing white orb
held in both hands. Attack: a white beam from the orb across the whole field.

**102 Songkeeper** (малый, 31). Mina: young singer-mage in a red dress, turned 3/4, a golden lyre-staff; levitates
only in battle. Third frame: falling.

**103 Seraph** (малый, 32). Angelic priestess in a white dress with one large feathered wing, a glowing trident.
Third frame: falling.

**109 Valkyrie** (малый, 23). Vesna on a dark dragon, red braid, blue pauldrons, a long pike. Third frame: falling
together with the dragon.

## Враги

**104 Revenant / Pale King** (гигант 48×80 в бою, малый на карте). Giant undead king: black armour with blue
trim, horns and a gold crown on the helm, a cloak with red lining, a tall staff topped with a horned skull,
magenta flame in the raised hand. Attack: a raised hand, lightning from the sky.

**105 Death Knight** (большой). Horned helm, red cloak, a scythe, on a black horse with a red caparison with gold
border. Attack: the scythe swept low in front of the horse.

**106 Lich** (малый, 54). Green hood, a skull with one red eye, a staff with pale-blue soul fire. Cast: staff
raised, a flash. Third frame: collapsed robe and skull.

**107 Herald** (большой). Man in a white mask turned 3/4, two eye slits with purple glow, a narrow purple robe with
silver edge, a brooch, a belt, a scroll with a white seal, a crescent-moon staff. Third frame: charging the staff.

**108 Ash Wyrm** (большой). Lindworm: two clawed forelegs, a serpent body, an S-shaped neck, one membrane wing
with finger bones, a glowing ember belly. Attack: a cone of fire from the jaws.

**110 Warlord** (большой, 37). Barbarian chief: triangular horns on the helm, a red beard, a fur mantle, a red
cloak, a bearded axe. Attack: the axe brought down forward. Third frame: a wind-up over the shoulder.

**111 Dark Bishop** (большой, 46). 3/4 view, a mitre, a hood with gold edge, a red eye, pauldrons, a crimson
stole, a staff topped with a sphere. Cast: the sphere flares. Third frame: it darkens.

**112 Grave Lord** (большой, 50). Bone crown, a skull with a green eye, a dark-blue shroud, a censer of green fire
on a chain. Cast: the fire flares. Third frame: it smoulders.

## Наёмники

**113 Ghoul** (малый, 83). Hunched green ghoul with claws, torn rags.

**114 Bonebow** (малый, 67). Skeleton archer in a blue hood with a longbow.

**115 Reaver** (большой, 76). Raider on a grey-black horse with a chamfron, green hood, red scarf, leather vest, a
huge lance with a red pennant: stance up and forward, attack couched, wind-up vertical.

**116 Wraith** (малый, 88). Dark-blue hooded ghost without legs, glowing eyes.

**117 Pikeman** (малый, 65). Soldier in a helmet with a plume, red tunic, a long pike.

**118 Paladin** (большой, 66). Knight on a white horse with a blue chamfron, blue armour with a gold cross, a lance.

**119 Arbalest** (малый, 67). Crossbowman in a kettle hat and brigandine, a heavy crossbow.

**120 Templar** (малый, 79). Knight in a great helm, white surcoat with a red cross, a sword with a gold guard.

**121 Serpent** (большой, 87). Green sea serpent in coils, a red crest. Attack: a lunge with poison spit.

**122 Drake** (малый, 70). Small red dragon with brown wing membranes.

**123 Moon Lord** (большой, 49). Warlock in a dark-blue hood with glowing pale-blue eyes, a purple cloak, a gold
crescent on the chest, a staff with a floating sickle moon.

**124 Chimera** (большой, 82). A lion with a mane, a goat's head growing from its back, a snake for a tail.
Attack: fire from the lion's mouth. Third frame: rearing up.
