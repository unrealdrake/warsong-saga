"""python -m sdd.report - run the tests and write sdd/REPORT.md: every requirement and what proves it (NFR-05).

A requirement is `verified` only if at least one test marked with its id ran and all such tests passed, and
`partly` if such a test names a part of the acceptance that nothing checks yet.
"""
import glob, os, re, sys, time, unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def requirements():
    out = []
    for path in sorted(glob.glob(os.path.join(HERE, 'specs', '*.md'))):
        title = ''
        for line in open(path, encoding='utf-8'):
            if line.startswith('# '): title = line[2:].strip()
            m = re.match(r'\| ([A-Z]+-\d+) \| (.*?) \|', line)
            if m: out.append((title, m.group(1), m.group(2)))
    return out


class Collect(unittest.TextTestResult):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.by_req = {}
        self.missing = {}

    def _note(self, test, ok, skipped=False):
        fn = getattr(test, test._testMethodName)
        for rid in getattr(fn, 'covers', ()):
            self.by_req.setdefault(rid, []).append((test.id().split('.', 2)[-1], ok, skipped))
            if rid in fn.missing: self.missing[rid] = fn.missing[rid]

    def addSuccess(self, t): super().addSuccess(t); self._note(t, True)
    def addFailure(self, t, e): super().addFailure(t, e); self._note(t, False)
    def addError(self, t, e): super().addError(t, e); self._note(t, False)
    def addSkip(self, t, r): super().addSkip(t, r); self._note(t, True, True)


def main():
    os.chdir(os.path.dirname(HERE))
    suite = unittest.defaultTestLoader.discover(os.path.join(HERE, 'tests'), top_level_dir=os.path.dirname(HERE))
    res = unittest.TextTestRunner(resultclass=Collect, verbosity=1).run(suite)
    reqs = requirements()
    known = {r for _, r, _ in reqs}
    unknown = sorted(set(res.by_req) - known)
    if unknown: sys.exit(f'tests name unknown requirements: {unknown}')
    rows, count, title = [], {'проверено': 0, 'частично': 0, 'провал': 0, 'не сделано': 0}, None
    for spec, rid, text in reqs:
        ran = [t for t in res.by_req.get(rid, []) if not t[2]]
        state = 'не сделано' if not ran else 'проверено' if all(t[1] for t in ran) else 'провал'
        if state == 'проверено' and rid in res.missing: state = 'частично'
        count[state] += 1
        if spec != title:
            title = spec
            rows += ['', f'## {spec}', '', '| ID | Статус | Требование | Тесты |', '|---|---|---|---|']
        mark = {'проверено': '✅', 'частично': '◐', 'провал': '❌', 'не сделано': '—'}[state]
        if state == 'частично': state += f': {res.missing[rid]}'
        rows.append(f'| {rid} | {mark} {state} | {text} | {", ".join(sorted({t[0] for t in ran}))} |')
    head = ['# Прослеживаемость требований', '',
            f'Сгенерировано `python -m sdd.report` {time.strftime("%Y-%m-%d")}. Всего требований: {len(reqs)}. '
            + ', '.join(f'{k}: {v}' for k, v in count.items()) + '.', '',
            '«Проверено» — тесты требования прошли и закрывают всю приёмку; «частично» — прошли, но названная часть приёмки не проверена.']
    notes = open(os.path.join(HERE, 'notes.md'), encoding='utf-8').read().rstrip().split('\n')
    open(os.path.join(HERE, 'REPORT.md'), 'w', encoding='utf-8').write('\n'.join(head + rows + [''] + notes) + '\n')
    print(count)
    sys.exit(0 if res.wasSuccessful() else 1)


if __name__ == '__main__':
    main()
