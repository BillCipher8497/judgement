import os, re
from pathlib import Path

P = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\EXECUTIVE_SUMMARY.md")
s = P.read_text(encoding="utf-8")
ok = True


def sub(a, b):
    global s, ok
    pat = re.compile(r"\s+".join(map(re.escape, a.split())), re.S)
    m = pat.search(s)
    if not m:
        print("NOT FOUND:", " ".join(a.split())[:70])
        ok = False
        return
    s = s[:m.start()] + b + s[m.end():]


# Part 10: the exact learner numbers from the external recomputation
sub("""The learners' decision regret is about **0.09 to 0.12**. The ideal belief within
the simple product family, on the same positions, scores **0.01 to 0.02**.""",
"""The learners' decision regret is **0.086 to 0.119**. The ideal belief within the
simple product family, on the same positions, scores **0.011 and 0.018**.""")

sub("""The same gap shows in the belief itself: the learners reach a joint error of
0.85–1.1 nats where a direct per-position fit reaches 0.03. And every single fit
selected the last epoch in its grid, meaning they were still improving when
training stopped and were never extended.""",
"""The same gap shows in the belief itself. The learners reach a joint error of
0.85–1.11 nats. A direct per-position fit of the *richer* family reaches 0.014,
so that family can represent these positions almost exactly. A direct per-position
fit of the *simple* family reaches 0.378 — so the simple-family learners are about
three times worse than the best their own family allows, and the mixture learners
are about sixty times worse than theirs. The gap is mostly fitting error, not a
shortage of expressive power. And every single fit selected the last epoch in its
grid, meaning they were still improving when training stopped and were never
extended.""")

# Part 11: status
sub("""## Done, awaiting external review

The equal-compute games and the matched learner controls. Both are self-checked
only, and both are held local until a second party verifies them.""",
"""## Externally validated on 28 November 2026

The equal-compute games and the matched learner controls both passed an
independent audit. The games were re-read game by game and decision by decision
— all 13,690 of them — and the learners were re-run from their saved weights on
all 2,048 held positions, with every regret recomputed in exact fractions. Zero
discrepancies in either. Three wording corrections came out of it and were
applied: the games number 1,806, not the 5,400 first written; the confirmation
interval's sign is decided by six ten-thousandths of a point and should not be
leaned on; and "a direct fit reaches 0.03" is a statement about the richer
family only.

Still waiting on a second party: four older machine-learning tasks from the
previous round.""")

sub("""Still to do: compile and check the page count, add the author block and standard
citations, and complete a literature audit before any novelty is implied.""",
"""It now compiles, for the first time, and the result is honest news: **14 pages
against a 12-page limit.** The body ends on page 12; the conclusion and 18
references run to 14. Getting under the limit means cutting about two pages of
material that has already been audited, which is a scope decision rather than a
copy-edit. The author block is filled in and the standard citations are added
and verified. A literature audit is still outstanding, and the paper claims no
novelty until it is done.""")

# Part 11: the weakness, now closed
sub("""## The one weakness we have not closed

No independent path has ever re-derived the integer payoff tables straight from
the game engine. Everything rests on them, and they have only been checked by
structural invariants. If one of those tables is wrong, a lot of exact results
move together. It is the first thing a hostile reviewer should attack, and the
next thing worth doing.""",
"""## The one weakness we had not closed — now closed

Everything exact in this project rests on tables of integer scores: for each
hidden arrangement of the cards and each legal play, what the player ends up
scoring. Until now nobody had ever rebuilt those tables by a separate route.
They had only been checked for internal consistency, which catches a corrupted
table but not a subtly wrong rule. One wrong table would move many results at
once, and it is the first thing a hostile reviewer should attack.

So the rules were written out again from scratch — the deck, who may play what,
which card takes the trick, the dealer's hook, the scoring — along with the
position decoder, the enumeration of hidden arrangements and the fixed
continuation policy, sharing no code with the engine or with any experiment.
Then every stored table was recomputed and compared.

**778,644 integer entries across 1,951 tables. Zero mismatches.** Complete
coverage of the three sets the exact results depend on, plus a sample of the
fourth. The hidden-arrangement lists, the ownership matrices and the legal-play
lists matched too, and four deliberately corrupted inputs were each caught. The
weakness is retired.""")

if not ok:
    raise SystemExit(1)
tmp = str(P) + ".newtmp"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
os.replace(tmp, str(P))
print("executive summary updated")
