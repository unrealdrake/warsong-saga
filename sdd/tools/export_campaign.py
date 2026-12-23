"""One-off export of the approved campaign content from the previous build (the input assets of CAM-* and MAP-*).

    python sdd/tools/export_campaign.py        -> sdd/assets/campaign.json, tilesets.json, hp_digits.json

What is exported is content the user approved: scenario placements after difficulty tuning, events as data,
dialogue and other texts with their translations, maps, the new tilesets and their palettes.  The code that puts
them into the ROM is written anew in sdd/build/campaign.py.
"""
import base64, json, os, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'sdd', 'assets')
sys.path.insert(0, os.path.join(ROOT, 'saga'))
os.chdir(ROOT)

import build as old
import text as T

b64 = lambda data: base64.b64encode(bytes(data)).decode()


class Marked(bytes):
    """a dialogue script that remembers its English lines"""


def main():
    builder = old.Builder(os.path.join(ROOT, 'rom', 'Warsong (USA).gen'))
    r = builder.rom
    builder.patch_code()

    texts = []                                            # [speaker or None, kind, english]
    said = {}                                             # rom address of a script -> lines
    encode = T.dialog_script

    def dialog(lines):
        out = Marked(encode(lines))
        out.lines = [[spk, text] for spk, text in lines]
        return out
    T.dialog_script = dialog
    add = r.add

    def rom_add(data, align=2):
        a = add(data, align)
        if isinstance(data, Marked): said[a] = data.lines
        return a
    r.add = rom_add

    def remember(kind, fn):
        def wrapped(*a):
            strings = [x for x in a if isinstance(x, str)]
            texts.append([kind] + list(a))
            return fn(*a)
        return wrapped
    titles, narrs, objs = {}, {}, {}
    orig_title, orig_narr, orig_obj = T.title, T.narration, T.objective
    order = []
    T.title = lambda n, name: (titles.__setitem__(n, name), order.append(n), orig_title(n, name))[2]
    T.narration = lambda s: (narrs.__setitem__(order[-1], s), orig_narr(s))[1]
    T.objective = lambda a, c, d: (objs.__setitem__(order[-1], [a, c, d]), orig_obj(a, c, d))[1]

    tokens = {}
    cond, action = builder.ev.cond, builder.ev.action

    def new_cond(ctype, bit, *p):
        a = cond(ctype, bit, *p)
        tokens[a] = [ctype, bit] + list(p)
        return a

    def new_action(ops):
        a = action(ops)
        tokens[a] = [[op[0]] + ([said[op[1]]] if op[0] == 'dialog' else
                                [sorted(op[1])] if op[0] == 'losein' else list(op[1:])) for op in ops]
        return a
    builder.ev.cond, builder.ev.action = new_cond, new_action

    repoint = r.repoint
    scripts = {}                                          # original dialogue address -> lines

    def rom_repoint(sites, a, new, why=''):
        if why == 'dialogue': scripts[a] = said[new]
        return repoint(sites, a, new, why)
    r.repoint = rom_repoint

    import campaign
    campaign.apply(builder)

    def stream(p):
        """the bytes of an encoded map at p"""
        o, W, H = struct.unpack('>3H', r.b[p:p + 6])
        q, n = p + 6, 0
        while n < W * H:
            v = r.b[q]; q += 1
            if v == 0xFE:
                n += r.b[q]; q += 2
            else:
                n += 1
        return bytes(r.b[p:q + (q & 1)])

    t = builder.t
    infos = {i['n']: i for i in builder.SCEN_INFO}
    scen = []
    ptr = lambda name, i: int.from_bytes(t[name][i], 'big')
    for i in range(40):
        n = i + 1
        info = infos[n]
        spec = info['spec']
        evs, p = [], ptr('events', i)
        while r.u32(p) != 0xFFFFFFFF:
            evs.append([tokens[r.u32(p)], tokens[r.u32(p + 4)]])
            p += 8
        allies_n = len(info['allies'])
        aimode = list(r.b[ptr('aimode', i):ptr('aimode', i) + allies_n + len(info['enemies'])])
        way = ptr('waypts', i)
        roles = []
        for u in ((u, 0) for u in info['allies']), ((u, 1) for u in info['enemies']):
            for rec, side in u:
                if rec[0] in spec.get('roles', {}): roles.append([rec[0], side])
        for _, grp, raw in info['rgroups']:
            for rec in grp:
                side = 1 if rec[0] >= 15 else 0
                if rec[0] in spec.get('roles', {}): roles.append([rec[0], side])
        import tactics
        role_list = []
        for char, side in sorted(set(map(tuple, roles))):
            role, radius, goal = tactics.parse_role(spec['roles'][char])
            rec = next(u for u in (info['enemies'] if side else info['allies']) +
                       [x for _, g, _ in info['rgroups'] for x in g] if u[0] == char)
            x, y = goal or (rec[4], rec[5])
            name = ['attack', 'defend', 'escort', 'follow', 'goto', 'hold'][role]
            role_list.append([char, side, name, radius & 0xFF, x, y, (radius >> 8) - 1 if radius >> 8 else None])
        for _, grp, raw in info['rgroups']:            # reinforcements ordered to hold (a flag of the unit)
            for rec, u in zip(grp, raw):
                if len(u) > 7 and u[7] == 1 and rec[0] not in spec.get('roles', {}):
                    role_list.append([rec[0], 1 if rec[0] >= 15 else 0, 'hold', 0, rec[4], rec[5], None])
        scen.append(dict(
            n=n, title=titles[n], narration=narrs[n], objective=objs[n],
            map=b64(stream(ptr('map', i))), tileset=int.from_bytes(t['tileset'][i], 'big'),
            cfg=int.from_bytes(t['cfg288'][i], 'big'), music=list(struct.unpack('>2H', t['music'][i])),
            deploy=[list(map(int, d)) for d in info['dep']], maxdep=info['maxdep'],
            allies=[list(map(int, u)) for u in info['allies']], enemies=[list(map(int, u)) for u in info['enemies']],
            aimode=aimode, ai16=list(t['ai16'][i]), waypoints=way if way < 0x80000 else None,
            pos2p=ptr('pos2p', i) if ptr('pos2p', i) != ptr('deployP', i) else None,
            money=int.from_bytes(builder.tm['money'][i], 'big'), events=evs, roles=role_list))

    join = [list(struct.unpack('>2H', (builder.tm['join'][i] + bytes(4))[:4])) for i in range(40)]
    glob, p = [], 0x335B8
    while r.u32(p) != 0xFFFFFFFF:
        glob.append([tokens.get(r.u32(p)), tokens.get(r.u32(p + 4), r.u32(p + 4))])
        p += 8

    import ending, mappal, ru_text
    out = dict(
        scenarios=scen, reinforcements=[[list(map(int, u)) for u in g] for g in builder.REINF_LISTS], join=join,
        hero_death=glob, scripts={f'{a:X}': lines for a, lines in sorted(scripts.items())},
        epilogues=[list(e) for e in ending.EPILOGUES], chaos=ending.CHAOS, monologue=ending.MONOLOGUE)

    # the translations of everything said above
    tr = []
    keys = set()

    def want(kind, spk, s):
        if (spk, s) in keys: return
        keys.add((spk, s))
        ru = ru_text.TR.get((spk, s)) if spk is not None else None
        ru = ru or ru_text.TR.get(s)
        if ru: tr.append([spk, s, ru])
    for s in scen:
        want('title', None, s['title']); want('narration', None, s['narration'])
        for line in s['objective']: want('objective', None, line)
        for _, ops in s['events']:
            for op in ops:
                if op[0] == 'dialog':
                    for spk, text in op[1]: want('dialog', spk, text)
    for lines in list(out['scripts'].values()) + [op[1] for _, ops in glob if isinstance(ops, list) for op in ops if op[0] == 'dialog']:
        for spk, text in lines: want('dialog', spk, text)
    for _, q, ep in ending.EPILOGUES:
        if q: want('epilogue', None, q)
        want('epilogue', None, ep)
    want('epilogue', None, ending.CHAOS); want('epilogue', None, ending.MONOLOGUE)
    out['translations'] = tr
    import battle_hp, map_hp
    with open(os.path.join(OUT, 'hp_digits.json'), 'w') as f:       # the numerals for HP above 10 (BAL-07)
        json.dump(dict(battle=b64(battle_hp.gold_digits()), map=b64(map_hp.map_digits())), f, separators=(',', ':'))

    with open(os.path.join(OUT, 'campaign.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))

    # ---- tilesets 10+ and the map palettes ----
    a = r.u32(0x8C6C)
    entries = []
    res_ptr = builder.RES.ptr
    k = 0
    while True:
        e = bytes(r.b[a + 18 * k:a + 18 * k + 18])
        tid = struct.unpack('>H', e[:2])[0]
        if k >= len(builder_orig_tilesets()) + len(__import__('terrain_art').THEMES): break
        if k >= len(builder_orig_tilesets()):
            ids = struct.unpack('>4H', e[2:10])
            data = [b64(resource_bytes(r, res_ptr[i])) for i in ids]
            entries.append(dict(tid=tid, tiles=data, tail=b64(e[10:18])))
        k += 1
    palettes = {str(tid): b64(mappal.lines(cols)) for tid, cols in sorted(mappal.PALETTES.items())}
    with open(os.path.join(OUT, 'tilesets.json'), 'w') as f:
        json.dump(dict(tilesets=entries, palettes=palettes), f, separators=(',', ':'))
    print('exported', len(scen), 'scenarios,', len(tr), 'translations,', len(entries), 'tilesets')


def builder_orig_tilesets():
    import terrain_art
    return range(terrain_art.ORIG_N)


def resource_bytes(r, p):
    """the encoded graphics resource at p (decoded size is known from its header)"""
    from gfxenc import decode2_bytes
    import gfx
    saved, gfx.R = gfx.R, bytes(r.b)
    try:
        data = bytes(gfx.decode1(p + 2) if struct.unpack('>H', r.b[p:p + 2])[0] == 1 else gfx.decode2(p + 2))
    finally:
        gfx.R = saved
    return data


if __name__ == '__main__':
    main()
