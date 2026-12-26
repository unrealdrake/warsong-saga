"""Plain ASCII UI strings of the original ROM, translated in place (never longer than the English text)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ru_font

# (address, old text, new text); the new text is padded with spaces to the old length unless it is shorter
# and the record ends with $FF (then the rest stays spaces too: records are terminated by $FF at their end)
UI = [
    (0x7490, 'Scenario', 'Сценарий'),
    (0x768c, 'Sound', 'Звук'),
    (0x847e, '  No data', '  Пусто  '),
    (0x8488, 'Scenario ', 'Сценарий '),
    (0x8514, 'Correct RAM error', 'Ошибка RAM'),
    (0x852a, '   Cannot save', '   Нет записи'),
    (0x85a6, 'Correct RAM error', 'Ошибка RAM'),
    (0x85bc, '  Cannot access', '  Нет доступа'),
    (0xc90c, 'Scenario xx    Turn xx', 'Сценарий xx     Ход xx'),
    (0xd0be, ' Player`s phase ', '   Ход игрока   '),
    (0xd0d0, ' Enemy`s phase ', '   Ход врага   '),
    (0xd0e0, 'Player 1`s phase', ' Ход игрока 1   '),
    (0xd0f2, 'Player 2`s phase', ' Ход игрока 2   '),
    (0x23d62, 'Full Size Map', 'Вся карта'),
    (0x30dea, 'Enemy`s unit', 'Враг'),
    (0x30e0c, 'Immovable unit', 'Неподвижен'),
    (0x30e30, 'Not enough MP', 'Мало МР'),
    (0x30e52, 'Cannot use magic', 'Магия недоступна'),
    (0x30e8a, ' Unit   X  Y  HP END', ' Отряд  X  Y  HP КОН'),
    (0x30eb4, ' Unit   HP', ' Отряд  HP'),
    (0x31128, 'Cancel', 'Отмена'),
    (0x31170, 'New game\r\rLoad game\r\rContinue game\r\r', 'Новая игра\r\rЗагрузить\r\rПродолжить\r\r'),
    (0x311a8, 'Saving the data', 'Сохранение...'),
    (0x311ca, 'Loading the data', 'Загрузка...'),
    (0x315a0, 'Cannot use item', 'Нельзя исп.'),
    (0x315b2, 'ITEM', 'ВЕЩИ'),
    (0x31af8, 'Range', 'Даль'),
    (0x31afe, 'Revision', 'Поправка'),
    (0x31b10, 'ITEM', 'ВЕЩИ'),
    (0x31b1a, 'Automatic Selection', 'Автовыбор'),
    (0x31ae0, 'HP', 'ЗД'), (0x31ae4, 'MP', 'МП'), (0x31ae8, 'AT', 'АТ'), (0x31aec, 'DF', 'ЗЩ'),
    (0x31af0, 'MV', 'ХД'), (0x31af4, 'LV', 'УР'), (0x31b08, 'A+', 'А+'),
    (0x31b16, 'Pts', 'Оч.'), (0x316a6, 'END', 'КОН'), (0x30e9b, 'END', 'КОН'),
    (0x23cd6, 'Data saved.\r\rContinue playing?\r\r        Yes?\r\r        No?\r\r',
     'Игра сохранена.\r\rПродолжить?\r\r        Да?\r\r        Нет?\r\r'),
    (0x33084, '           can move\r\r  up to next level.\r\r', '           может\r\r  сменить класс.\r\r'),
    (0x330c2, '         moved up to', '         теперь'),
    (0x330f0, '        was\r\rupgraded.\r\r', '        был\r\rулучшен.\r\r'),
    (0xfa9e, 'LV', 'УР'), (0xfb4c, 'LV', 'УР'),
    (0x398dc, 'Win\r\rLose', 'Ура\r\rКрах'), (0x398e6, 'Player', 'Игрок'), (0x398ee, 'Enemy', 'Враг'),
    (0x398f4, 'Friend', 'Союз'), (0x39a60, 'Player', 'Игрок'), (0x39a68, 'Killing Score', 'Очки убийств'),
    (0x39a76, 'Clear Bonus', 'Бонус'),
]


def apply(b):
    r = b.rom
    for a, old, new in UI:
        o = old.encode('latin1')
        assert bytes(r.orig[a:a + len(o)]) == o, (hex(a), old, bytes(r.orig[a:a + len(o)]))
        n = ru_font.encode(new.replace("'", '`')).encode('latin1')
        if len(n) > len(o):
            raise ValueError(f'ui string {new!r} longer than {old!r}')
        if old.endswith('\r') and len(n) < len(o):
            # multi-line box: end the record right after the text, trailing spaces would be drawn on a row below
            # and wipe the frame (the gap in the bottom border of the New game box)
            r.put(a, n + b'\xff' + b' ' * (len(o) - len(n) - 1))
        else:
            r.put(a, n + b' ' * (len(o) - len(n)))
    title_prompt(b)
    goal_words(b)
    hire_stats(b)
    aura_digits(b)


def title_prompt(b):
    """'PRESS START': the title printer ($234F8) takes tile = code - $20 and skips the Cyrillic table"""
    at, old = 0x215A2, b'PRESS START'
    new = 'НАЖМИ СТАРТ'
    codes = bytes(0x20 + ru_font.TILE0 + ru_font.CODES.index(ru_font.CODE[c]) if ru_font.CODE.get(c) in ru_font.CODES
                  else ru_font.CODE.get(c, ord(c)) for c in new)
    assert len(codes) == len(old) and bytes(b.rom.orig[at:at + len(old)]) == old
    b.rom.put(at, codes)


CREDITS = {'STAFF': 'СОЗДАТЕЛИ', 'PRODUCER': 'ПРОДЮСЕР', 'ASSISTANT PRODUCER': 'АССИСТЕНТ ПРОДЮСЕРА',
           'PROGRAMMER': 'ПРОГРАММИСТ', 'GRAPHIC DESIGNER': 'ХУДОЖНИК-ГРАФИК', 'CHARACTER DESIGNER': 'ДИЗАЙН ПЕРСОНАЖЕЙ',
           'MUSIC COMPOSER': 'КОМПОЗИТОР', 'THANKS TO': 'БЛАГОДАРНОСТЬ', 'EXECUTIVE DIRECTOR': 'ИСПОЛНИТ. ДИРЕКТОР'}
CREDITS_AT = (0x204e0, 0x20960)


def apply_credits(b):
    """staff roll headers (23-character centered lines), names stay as they are"""
    import re
    r = b.rom
    lo, hi = CREDITS_AT
    seg = bytes(r.orig[lo:hi])
    for en, ru in CREDITS.items():
        found = [m for m in re.finditer(rb'(?<![ -~])( *)' + re.escape(en.encode()) + rb'( *)(?![ -~])', seg) if m.end() - m.start() == 23]
        assert len(found) == 1, (en, len(found))
        pad = (23 - len(ru)) // 2
        new = ru_font.encode((' ' * pad + ru).ljust(23)).encode('latin1')
        r.put(lo + found[0].start(), new)


def goal_words(b):
    """'Win / Lose' of the victory condition box: the Russian words are one byte longer, so the string moves"""
    ref = 0x10CA8 + 2                       # lea $30FA6,a1
    assert bytes(b.rom.orig[ref:ref + 4]) == (0x30FA6).to_bytes(4, 'big')
    at = b.rom.add(ru_font.encode('Цель\r\rКрах').encode('latin1') + b'\xff')
    b.rom.put(ref, at.to_bytes(4, 'big'))


def aura_digits(b):
    """2026-12-26: the last tier's aura bonus is 10 or 11; both windows that show it had room for one digit only
    (the unit window wrote the tile after '9', the soldier list cut the number)"""
    from asm68k import assemble
    for site, off in ((0xC5FA, 0x78), (0xC67C, 0x7A)):      # the unit window: one tile per digit
        code, _ = assemble(f'''
        move.w  ${off:x}(a0),d1
        cmpi.w  #10,d1
        bcs.w   ad_1
        move.w  #$8011,(a2)+
        subi.w  #10,d1
ad_1:   addi.w  #$8010,d1
        move.w  d1,(a2)+
        rts''', 0)
        at = b.rom.add(code)
        b.rom.patch(site, bytes.fromhex('4eb9') + at.to_bytes(4, 'big') + bytes.fromhex('4e714e71'),
                    bytes.fromhex(f'3228{off:04x}0641801034c1'), 'two-digit aura in the unit window')
    code, _ = assemble('''
        moveq   #1,d6
        cmpi.w  #$10,d7         ; d7: the number in BCD
        bcs.w   dg_1
        moveq   #2,d6
dg_1:   jmp     $6156.l''', 0)
    at = b.rom.add(code)
    for site in (0x12A76, 0x12A94):                         # the soldier list's 'А+n ЗЩ+n'
        b.rom.patch(site, bytes.fromhex('4eb9') + at.to_bytes(4, 'big'), bytes.fromhex('4eb900006156'),
                    'two-digit aura in the soldier list')


def hire_stats(b):
    """the soldier list prints 'A20 D14 M 6' letter by letter ($5EFE, d1 = column): D -> ЗЩ, M -> ХД,
    each pair pushes the rest of the line one column right"""
    from asm68k import assemble
    for at, old, pair in ((0x13788, 'D', 'ЗЩ'), (0x137BA, 'M', 'ХД')):
        call = bytes.fromhex('3c3c') + ord(old).to_bytes(2, 'big') + bytes.fromhex('4eb900005efe')
        first, second = (ru_font.CODE.get(c, ord(c)) for c in pair)
        code, _ = assemble(f'move.w #${first:x},d6\n jsr $5efe.l\n addq.w #1,d1\n'
                           f' move.w #${second:x},d6\n jmp $5efe.l', 0)     # no pc-relative code
        hook = b.rom.add(code)
        b.rom.patch(at + 4, bytes.fromhex('4eb9') + hook.to_bytes(4, 'big'), call[4:], 'soldier stats in Russian')
        assert bytes(b.rom.orig[at:at + 4]) == call[:4]
    # the 'Correction' line under it: 'A+2 D+2' -> 'А+2 ЗЩ+2': the A half moves one column left ($5F7C keeps d1)
    at = b.rom.add(ru_font.encode('ЗЩ+').encode('latin1') + b'\xff')
    for where, new, old in ((0x12A00, '5341', '5241'),                        # 'A+' at +6: room for two-digit bonuses
                            (0x12A14, f'{at:08x}', '00031b0c'),               # lea 'D+',a1
                            (0x12A1E, '5f41', '5141'),                        # back by 7, not 8
                            (0x12A5A, '5a41', '5c41'),                        # A bonus one column left
                            (0x12A7C, '5a41', '5841')):                       # D bonus stays
        b.rom.patch(where, bytes.fromhex(new), bytes.fromhex(old), 'correction line in Russian')
