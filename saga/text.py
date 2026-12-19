"""Text encoders for Warsong's dialogue scripts, narration, titles and objectives."""
import re
import os
import ru_font

DLG_W, DLG_H = 22, 4          # dialogue box: chars per line, lines
NAR_W, NAR_H = 32, 5          # narration between scenarios


# ---- Russian layer: the story modules keep their English texts (they are the keys), saga/ru_text.py holds the translations.
# A text without a translation is shown in English (Latin glyphs are still in the font).
try:
    import ru_text
    TR = ru_text.TR
except ImportError:
    TR = {}
SEEN = {}            # english text -> kind, for the translation worksheets and the progress report (SAGA_DUMP_TEXT)
SPK = {}             # english dialogue text -> speaker codes that say it
MISSING = set()


def tr(s, kind='text', spk=None):
    """the Russian text for an English one (or the text itself if it is already Russian / has no translation)"""
    if s not in SEEN: SEEN[s] = kind
    if spk is not None: SPK.setdefault(s, [])
    if spk is not None and spk not in SPK[s]: SPK[s].append(spk)
    r = TR.get((spk, s)) if spk is not None else None
    if r is None: r = TR.get(s)
    if r is None:
        if not ru_font.is_ru(s) and any(c.isalpha() for c in s): MISSING.add(s)
        return s
    return r


def clean(s):
    s = s.replace("'", '`').replace('’', '`').replace('—', '-').replace('–', '-').replace('…', '...')
    s = s.replace('«', '"').replace('»', '"').replace('“', '"').replace('”', '"').replace('„', '"')
    s = ru_font.encode(s)
    for ch in s:
        if not (0x20 <= ord(ch) < 0x7f or ch == '\n' or ord(ch) in ru_font.CODES):
            raise ValueError('bad char %r in %r' % (ch, s))
    return s


def raw(s):
    """clean() text -> bytes for the ROM"""
    return s.encode('latin1')


def wrap(s, width, maxlines, what):
    """Word-wrap; explicit '/' or newline forces a break."""
    s = clean(s)
    out = []
    for para in s.replace('/', '\n').split('\n'):
        line = ''
        for word in para.split():
            if len(word) > width:
                raise ValueError(f'{what}: word too long {word!r}')
            if not line:
                line = word
            elif len(line) + 1 + len(word) <= width:
                line += ' ' + word
            else:
                out.append(line); line = word
        out.append(line)
    if len(out) > maxlines:
        raise ValueError(f'{what}: {len(out)} lines > {maxlines}: {s!r}')
    return out


def boxes(text):
    """the 22x4 boxes a dialogue text is shown in. A text of 5-8 lines is split at the sentence end nearest
    its middle (both halves must fit one box); otherwise, and for longer texts, every 4 lines"""
    text = tr(text, 'dialog')
    rows = wrap(text, DLG_W, 99, 'dialog')
    if len(rows) <= DLG_H:
        return [rows]
    if len(rows) <= 2 * DLG_H:
        s = clean(tr(text, 'dialog'))
        best = None
        for m in re.finditer(r'[.!?]["`]?\s+', s):
            a, b = s[:m.end()].strip(), s[m.end():].strip()
            if not a or not b: continue
            ra, rb = wrap(a, DLG_W, 99, 'dialog'), wrap(b, DLG_W, 99, 'dialog')
            if len(ra) <= DLG_H and len(rb) <= DLG_H:
                d = abs(len(a) - len(b))
                if best is None or d < best[0]: best = (d, ra, rb)
        if best:
            return [best[1], best[2]]
    return [rows[k:k + DLG_H] for k in range(0, len(rows), DLG_H)]


def hanging(text):
    """lint: the last box holds a single line that does not start a new sentence (a 'hanging' 1-2 word box)"""
    bx = boxes(text)
    return len(bx) > 1 and len(bx[-1]) == 1 and bx[-2][-1][-1:] not in '.!?'


def dialog_script(lines):
    """lines: list of (speaker_code, text). Speaker codes:
         0x00-0x0F  unit group (0 = Garett); camera moves to the unit, line skipped if it is dead
         0x50+char  portrait/name of character `char`, no unit needed
         0xA0+n     n-th player group counted from the last one (guests/allies)
         0x100+char portrait, skipped if `char` is dead / not present; 0x150+char Garett, same condition
       A text box holds 4 lines of 22 chars; longer texts are split into several boxes (see boxes())."""
    out = bytearray()
    for spk, text in lines:
        text = tr(text, 'dialog', spk)
        for box in boxes(text):
            chunk = '\r\r'.join(box).encode('latin1')
            if len(chunk) < 2:      # the engine's line skip ($15578) reads 'X',$FF as the next speaker: garbage
                raise ValueError(f'dialog: text shorter than 2 characters: {text!r}')
            if len(out) & 1:
                out.append(0xFF)
            out += spk.to_bytes(2, 'big')
            out += chunk + b'\xff' + chunk + b'\xff'   # male / female variants: same text
    if len(out) & 1:
        out.append(0xFF)
    out += b'\xff\xff'
    return bytes(out)


def narration(text):
    rows = wrap(tr(text, 'narration'), NAR_W, NAR_H, 'narration')
    return '\r\r'.join(rows).encode('latin1') + b'\xff'


def title(n, name):
    s = clean(f'{n}. {tr(name, "title").upper()}')
    if len(s) > 34:
        raise ValueError('title too long: ' + s)
    pad = (34 - len(s)) // 2
    return (' ' * pad + s).encode('latin1') + b'\xff'


def objective(win1, win2, lose):
    win1, win2, lose = (tr(t, 'objective') for t in (win1, win2, lose))
    for t in (win1, win2, lose):
        if len(clean(t)) > 28:
            raise ValueError('objective line too long: ' + t)
    return '\r'.join(clean(t) for t in (win1, win2, lose)).encode('latin1') + b'\xff'
