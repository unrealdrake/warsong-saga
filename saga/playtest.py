"""Start a new game, jump to scenario N at the first hiring screen, deploy and play the intro.
python saga/playtest.py ROM N OUTPREFIX [extra tokens]
Saves OUTPREFIX.st (battle, after intro) and OUTPREFIX_*.png screenshots."""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
rom, n, pre = sys.argv[1], int(sys.argv[2]), sys.argv[3]
extra = sys.argv[4] if len(sys.argv) > 4 else ''
BOOT = ("C w300 C w200 C w200 C w200 C w30 C w30 C w30 C w30 C w30 B w30 B w30 C w20 C w20 C w20 C w20 "
        "DOWN w20 C w120 RIGHT w30 C w20 C w20 C w20 START w200")
HIRE_DEPLOY = ("C w40 C w40 C w40 DOWN w20 DOWN w20 DOWN w20 C w120 START w60 hUP:10 w30 C w400 "
               "C w120 C w60 C w60 C w60 C w300 hRIGHT:8 w40 C w60 C w60 hRIGHT:8 w40 C w600")
shots = ' '.join(f's{pre}_{k}.png C w100' for k in range(int(os.environ.get('SHOTS', '8'))))
tok = f"{BOOT} pAEAC={n - 1:04x} {HIRE_DEPLOY} {shots} x20:C w200 {extra}"
subprocess.run([sys.executable, os.path.join(HERE, 'emutest.py'), rom, '-', pre + '.st', pre + '.png', tok],
               stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
