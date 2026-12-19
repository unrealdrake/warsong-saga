"""Dump the built campaign (class records, spells, enemies of every scenario) for tools/stats_chart.py.

    python tools/stats_dump.py        -> out/stats/dump.pkl
"""
import os, sys, pickle
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
os.chdir(ROOT)
sys.path.insert(0, 'saga'); sys.path.insert(0, 'tools')
import build
b = build.Builder('rom/Warsong (USA).gen')
b.patch_code()
import campaign
campaign.apply(b)
out = dict(cls=[bytes(c) for c in b.CLASS_REC], names=b.CLASS_NAMES,
           spells=(b.SPELL_MP, b.SPELL_REC, b.SPELL_CAT, b.SPELL_NAMES),
           scen=[dict(n=i['n'], en=[list(u) for u in i['enemies']], al=[list(u) for u in i['allies']],
                      groups={k: [list(u) for u in b.REINF_LISTS[g]] for k, g in i['groups'].items()},
                      maxdep=i['maxdep'], join=b.tm['join'][i['n'] - 1]) for i in b.SCEN_INFO], balance=b.BALANCE)
os.makedirs('out/stats', exist_ok=True)
pickle.dump(out, open('out/stats/dump.pkl', 'wb'))
