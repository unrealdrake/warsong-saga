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
    (0x31af0, 'MV', 'ХД'), (0x31af4, 'LV', 'УР'), (0x31b08, 'A+', 'А+'), (0x31b0c, 'D+', 'З+'),
    (0x31b16, 'Pts', 'Оч.'), (0x316a6, 'END', 'КОН'), (0x30e9b, 'END', 'КОН'),
    (0x23cd6, 'Data saved.\r\rContinue playing?\r\r        Yes?\r\r        No?\r\r',
     'Игра сохранена.\r\rПродолжить?\r\r        Да?\r\r        Нет?\r\r'),
    (0x33084, '           can move\r\r  up to next level.\r\r', '           может\r\r  сменить класс.\r\r'),
    (0x330c2, '         moved up to', '         теперь'),
    (0x330f0, '        was\r\rupgraded.\r\r', '        был\r\rулучшен.\r\r'),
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
