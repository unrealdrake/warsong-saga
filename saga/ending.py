"""Epilogues shown after the last scenario (hero list at $3B710, text pointers at $3B726)."""
import text as T

# (character, quote or None, epilogue)
EPILOGUES = [
    (7, "Anzel stands. Always.", "He rebuilt Anzel and trained a new generation of knights who swear to people, not crowns."),
    (1, "My king... it is done.", "He laid his sword on Alfador's tomb and spent his last years guarding it, at peace at last."),
    (6, "The south gate held.", "He went home to Sulras as captain of the guard, and never lost a gate again."),
    (8, "Alfador, rest now.", "He wrote down the true story of the pact, so that no king would ever sell tomorrow again."),
    (5, "The tide brought us home.", "He raised Valk from the lake and became admiral of the joint fleet of Baltia and Dalsis."),
    (4, "Just a scratch... again.", "She left to wander the world, a sword for those who cannot defend themselves."),
    (3, "I can still sing...", "She married Garett and became Queen of Baltia. Her songs never sealed anything again."),
    (9, None, "Vesna buried him in the Dead Wood beside his father. Each spring she brings two cups of wine."),
    (0, "Father... Lance...", "With Empress Vesna he signed the Peace of Ashes. Warsong sleeps in a vault with no lock."),
]
CHAOS = ("Listen, little humans. As long as you fight each other, I will return. "
         "But perhaps... not for a very long time...")


MONOLOGUE = ("Father, Lance, Calais... so many songs ended so that ours could go on. "
             "I do not know if we saved the world or only bought it time. But if Chaos ever returns, "
             "it will find no bargains here, only people who remember. Rest now, all of you. ")


def quote(q):
    rows = T.wrap(T.tr(q, 'epilogue'), 21, 2, 'quote')
    return '\r\r'.join(' ' + rows[0] if k == 0 else '  ' + r for k, r in enumerate(rows)) if rows else ''


def apply(b):
    r = b.rom
    chars = []
    for k, (ch, q, ep) in enumerate(EPILOGUES):
        body = '\r\r'.join(T.wrap(T.tr(ep, 'epilogue'), 24, 6, 'epilogue'))
        if q:
            data = b'\x01' + T.raw(quote(q)) + b'\x01\r\r' + T.raw(body) + b'\xff'
        else:
            data = T.raw(body) + b'\xff'
        r.w32(0x3B726 + 4 * k, r.add(data))
        chars.append(ch)
    rows = T.wrap(T.tr(CHAOS, 'epilogue'), 20, 8, 'chaos')
    data = b'\x01' + T.raw('\r\r'.join(' ' + rows[0] if k == 0 else '  ' + x for k, x in enumerate(rows))) + b'\x01\xff'
    r.w32(0x3B726 + 4 * 9, r.add(data))
    for k, ch in enumerate(chars):
        r.w16(0x3B710 + 2 * k, ch)
    # scrolling monologue: 17 chunks of 16 characters at $20A24 (+18 each)
    m = T.clean(T.tr(MONOLOGUE, 'epilogue')).ljust(17 * 16)
    assert len(m) == 17 * 16, len(m)
    for k in range(17):
        a = r.o32(0x209CC + 4 * k)
        r.put(a, T.raw(m[16 * k:16 * k + 16]))
