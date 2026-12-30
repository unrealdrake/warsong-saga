"""Epilogues shown after the last scenario (hero list at $3B710, text pointers at $3B726)."""
import text as T
from asm68k import assemble

# (character, quote or None, epilogue)
EPILOGUES = [
    (7, "Anzel stands. Always.", "He rebuilt Anzel and trained a new generation of knights who swear to people, not crowns."),
    (1, "My king... it is done.", "He laid his sword on Alfador's tomb and spent his last years guarding it, at peace at last."),
    (6, "The south gate held.", "He went home to Sulras as captain of the guard, and never lost a gate again."),
    (8, "Alfador, rest now.", "He wrote down the true story of the pact, so that no king would ever sell tomorrow again."),
    (5, "The tide brought us home.", "He raised Valk. The first rescue boat he launched bore his brother's name."),
    (4, "Just a scratch... again.", "She left to wander the world, a sword for those who cannot defend themselves."),
    (3, "I can still sing...", "She married Garett and became Queen of Baltia. Her songs never sealed anything again."),
    (9, None, "Vesna buried him in the Dead Wood beside his father. Each spring she brings two cups of wine."),
    (0, "Father... Lance...", "With Empress Vesna he signed the Peace of Ashes. Warsong sleeps in a vault with no lock."),
]
# 2026-12-30: the original shows a card only for the heroes still in the party.  A fallen hero gets his own card
# (portrait, name, quote, text; no class and level, the engine no longer knows them).  Garett and Mina cannot fall.
FALLEN = {
    7: "He did not live to see the peace. At noon the bells of Anzel still ring for their Lion.",
    1: "He fell before the end. Garett laid the old knight's sword on Alfador's tomb.",
    6: "He never came home to Sulras. The south gate now bears his name.",
    8: "He did not finish the true story of the pact. Mina wrote the last page and signed it with his name.",
    5: "The sea took him. The first rescue boats of Valk bear two names: his and his brother's.",
    4: "She did not come back from the war. Garett had her favourite words cut into the stone.",
    9: None,                                                # Lance: his only card (he never lives to the end)
}
CHAOS = ("Listen, little humans. As long as you fight each other, I will return. "
         "But perhaps... not for a very long time...")


MONOLOGUE = ("Father, Lance, Calais... so many songs ended so that ours could go on. "
             "I do not know if we saved the world or only bought it time. But if Chaos ever returns, "
             "it will find no bargains here, only people who remember. Rest now, all of you. ")


def quote(q):
    rows = T.wrap(T.tr(q, 'epilogue'), 21, 2, 'quote')
    return '\r\r'.join(' ' + rows[0] if k == 0 else '  ' + r for k, r in enumerate(rows)) if rows else ''


def card(q, ep):
    body = '\r\r'.join(T.wrap(T.tr(ep, 'epilogue'), 24, 6, 'epilogue'))
    if q: return b'\x01' + T.raw(quote(q)) + b'\x01\r\r' + T.raw(body) + b'\xff'
    return T.raw(body) + b'\xff'


def fallen_cards(r, ptrs):
    """card loop $20C6A: a4 -> character ($3B710 list), a3 -> his party entry (negative: not in the party)"""
    table = r.add(b''.join(p.to_bytes(4, 'big') for p in ptrs))
    code, L = assemble(f'''
FIND:   tst.w   (a3)                ; $20C9A: in the party, or fallen and with a card of his own?
        bpl.w   show
        bsr.w   ENTRY
        tst.l   (a1)
        bne.w   show
        jmp     $20c6a.l
show:   move.w  #$c000,d1           ; the replaced code
        jmp     $20ca2.l
ENTRY:  move.l  a4,d0               ; a1 = his place in the table of the fallen
        subi.l  #$3b710,d0
        add.l   d0,d0
        lea     ${table:x}.l,a1
        adda.l  d0,a1
        rts
BODY:   cmpi.w  #$43,(a4)           ; $20CDE: Chaos and the fallen have no sprite
        beq.w   b_no
        tst.w   (a3)
        bmi.w   b_no
        jmp     $20ce4.l
b_no:   jmp     $20d4c.l
TEXT:   movea.l $fffff50c.l,a1      ; $20D60: the text
        tst.w   (a3)
        bpl.w   t_ok
        bsr.w   ENTRY
        moveq   #0,d0
t_ok:   movea.l (a1),a1
        rts
CLASS:  cmpi.w  #$43,(a4)           ; $20D8E: nor class and level
        beq.w   c_no
        tst.w   (a3)
        bmi.w   c_no
        jmp     $20d94.l
c_no:   jmp     $20dda.l
''', 0)
    a = r.add(code)
    jmp = lambda op, lab: bytes.fromhex(op) + (a + L[lab]).to_bytes(4, 'big')
    nop = bytes.fromhex('4e71')
    r.patch(0x20C9A, jmp('4ef9', 'FIND') + nop, bytes.fromhex('4a536bcc323cc000'), 'epilogue: fallen heroes too')
    r.patch(0x20CDE, jmp('4ef9', 'BODY'), bytes.fromhex('0c5400436768'), 'epilogue: no sprite of a fallen hero')
    r.patch(0x20D60, jmp('4eb9', 'TEXT') + nop, bytes.fromhex('2279fffff50c2251'), 'epilogue: text of a fallen hero')
    r.patch(0x20D8E, jmp('4ef9', 'CLASS'), bytes.fromhex('0c5400436746'), 'epilogue: no class of a fallen hero')


def apply(b):
    r = b.rom
    chars, fallen = [], []
    for k, (ch, q, ep) in enumerate(EPILOGUES):
        a = r.add(card(q, ep))
        r.w32(0x3B726 + 4 * k, a)
        chars.append(ch)
        fallen.append(0 if ch not in FALLEN else r.add(card(q, FALLEN[ch])) if FALLEN[ch] else a)
    fallen_cards(r, fallen + [0])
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
