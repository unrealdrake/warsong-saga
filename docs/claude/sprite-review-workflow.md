---
name: sprite-review-workflow
description: For Warsong Saga art iterations, show the user draft sheets and wait for their verdict before building ROMs or running tests
metadata:
  type: feedback
---

When iterating sprites/portraits for Warsong Saga, first render a review sheet (PNG, scale x4, original next to new) and look at it together with the user; only after the user approves run the build, `test_all.py` or emulator captures.

**Why:** the user said (2026-12-09) running tests after every art iteration wastes tokens; most art rounds were rejected visually anyway.

**How to apply:** per round: draft -> sheet (out/review/rev/sheet.py renders orig ancestor vs current for all 34 new classes) -> send to user -> wait. No build/test/emulator until "ок". See [[sprites-no-recolor]] for the art rules.
