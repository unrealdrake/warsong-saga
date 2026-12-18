"""Russian translations: TR[english] = russian (or TR[(speaker_code, english)] for lines whose form depends on the speaker's gender).
Sources: saga/rutr/en_index.json (the English texts in a fixed order: [text, kind]) + saga/rutr/ru_*.txt
(lines 'id<TAB>russian', or 'id@speaker<TAB>russian' for one speaker only; '#' starts a comment) + saga/rutr/*.py (a dict T
keyed by the English text, for names). An English text without an entry is shown in English."""
import glob, importlib.util, json, os

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rutr')
TR = {}
EN = []
if os.path.exists(os.path.join(HERE, 'en_index.json')):
    EN = [k for k, _ in json.load(open(os.path.join(HERE, 'en_index.json'), encoding='utf-8'))]
for _p in sorted(glob.glob(os.path.join(HERE, 'ru_*.txt'))):
    for _n, _ln in enumerate(open(_p, encoding='utf-8'), 1):
        _ln = _ln.rstrip('\n')
        if not _ln.strip() or _ln.lstrip().startswith('#'): continue
        _id, _, _ru = _ln.partition('\t')
        _spk = None
        if '@' in _id: _id, _spk = _id.split('@'); _spk = int(_spk, 0)
        _en = EN[int(_id)]
        TR[(_spk, _en) if _spk is not None else _en] = _ru.strip()
for _p in sorted(glob.glob(os.path.join(HERE, '*.py'))):
    _spec = importlib.util.spec_from_file_location('rutr_' + os.path.basename(_p)[:-3], _p)
    _m = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_m)
    TR.update(_m.T)
