import os, re
from pathlib import Path

P = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\CLAUDE_AUDIT_2026-11-28.md")
s = P.read_text(encoding="utf-8")

old = """| stored tables | tables | integer entries re-derived | mismatches |
|---|---|---|---|
| N22 — the 64 multi-step contexts behind N22/N24/N25/N29 | 64 | **113,060** | **0** |
| N27 — the broader selected population | PENDING | PENDING | PENDING |
| N12 — the two-action tables behind N19/N20/N21 | PENDING | PENDING | PENDING |
| N31 — held learner-evaluation tables (sampled) | PENDING | PENDING | PENDING |

For N22 the full stored world-hand array (1,680 × 4 × 3 per context) also
matched my own enumeration exactly, as did every owner matrix, unseen list and
action list."""

new = """| stored tables | tables | integer entries re-derived | mismatches |
|---|---|---|---|
| N22 — the 64 multi-step contexts behind N22/N24/N25/N29 | 64 (all) | **113,060** | **0** |
| N27 — the broader selected population | 256 (all) | **463,102** | **0** |
| N12 — the one-step tables behind N17/N19/N20/N21 | 1,375 (all) | **49,126** | **0** |
| N31 — held learner-evaluation tables | 256 sampled of 2,048 | **153,356** | **0** |
| **total** | **1,951** | **778,644** | **0** |

Coverage is complete for N22, N27 and N12 — every stored `.npz` in those result
trees — and a 128-per-stage random sample for N31, which draws its tables from
the same corpus and code path as N27.

Alongside the entries, my own enumeration reproduced exactly: the stored
world-hand arrays where they exist (N22, N27, N12 — 1,680 × 4 × 3 per 12-card
context), every owner matrix, every unseen-card list and every legal-action
list. Four negative controls confirm the reader is not vacuous (`negative_controls.json`):
it reports a mismatch when a single payoff entry is bumped by 1, when the action
list is reversed, when one world hands two cards to the wrong opponents, and when
one world row is dropped. The unperturbed control passes with 0 problems.

The 778,644 entries carry **no sampling interval**: this is exhaustive integer
recomputation over fixed finite sets."""

assert old in s
s = s.replace(old, new)

old2 = """## Tests

PENDING"""
new2 = """## Tests

`python -m pytest -q -p no:cacheprovider` in `engine/`, this session:
**283 passed, 1 skipped in 36.57s**. The baseline is 283 passed, 1 skipped, so
the suite is unchanged. NumPy stays at 2.5.4 and torch at 2.15.0+cpu; no package
was installed or upgraded for this audit.

A LaTeX toolchain *was* added, outside the repository and outside the Python
environment: Tectonic 0.15.0 and Springer's `llncs.cls`, both unpacked in the
session scratchpad only, used to compile the paper. Nothing in `engine/` or in
`pip` changed."""
assert old2 in s
s = s.replace(old2, new2)

tmp = str(P) + ".newtmp"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
os.replace(tmp, str(P))
print("audit file completed")
