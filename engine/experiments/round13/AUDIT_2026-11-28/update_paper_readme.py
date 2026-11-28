import os, re
from pathlib import Path

P = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\paper\acg2027\README.md")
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


sub("""Body length is about 5,350 words (abstract through conclusion, tables
excluded), plus three tables and 15 references.""",
"""**Compiled 2026-11-28 with Tectonic 0.15.0 and Springer `llncs.cls`: 14 pages,
against a 12-page limit.** The body ends on page 12; the conclusion plus 18
references run to 14. Two 3.6 pt overfull boxes remain (within tolerance); the
21 pt one is fixed. Body length is about 5,750 words plus two tables and 18
references. Each page costs roughly 365 words at the margin, so reaching 12
means removing about two pages of audited content -- a scope decision, with
ranked options in `REPORT_2026-11-28.md` (the recommendation is to move Sect. 7's
supporting catalogue to a companion technical report).

`PAPER.md` is synced on numbers and labels but is **no longer a word-for-word
mirror of `main.tex`**, which carries further trims. One sync pass is owed
before submission.""")

sub("""## What remains before submission

1. **Author block.** `main.tex` and `PAPER.md` use `[Author]` / `[Affiliation]`
placeholders. ACG is single-blind, so fill in real names, affiliation and
e-mail (`\\institute{...\\email{...}}`).""",
"""## What remains before submission

1. **Author block -- filled, needs confirming.** `main.tex` now carries
"Arvin Karve", Independent Researcher, and the project e-mail, derived from the
repository's git identity because it holds no institutional marker. ACG is
single-blind, so confirm the spelling, the affiliation line and the contact
address.""")

sub("""2. **Compile check with `llncs.cls`.** No LaTeX toolchain was available when this
was written, so `main.tex` has **not** been compiled. Download the Springer
LNCS author kit (`llncs.cls`, `splncs04.bst` not needed since the bibliography
is inline), compile, and check:
   - page count is at most 12 including references (at ~5,350 body words plus
     three tables it may run slightly long; first trim candidates are the
     "Learned beliefs at full size" paragraph in Sect. 7, the "Why marginals can
     stop sufficing" paragraph in Sect. 5, and the Limitations list);
   - Table 1 (10 columns, `\\footnotesize`) fits the LNCS text width;
   - no overfull boxes from long `\\textsf{...}` key names.""",
"""2. **Length -- the one open blocker.** It compiles clean but runs to 14 pages.
Table 1 (10 columns, `\\footnotesize`) does fit the LNCS text width, and the
compute-matching table has already been folded into prose. The remaining
options, ranked, are in `REPORT_2026-11-28.md`. To reproduce the compile: fetch
`llncs.zip` from CTAN, put `llncs.cls` beside `main.tex`, and run
`tectonic -k --keep-logs --outfmt pdf main.tex`.""")

sub("""3. **N30 slot.** Filled on 2026-11-27 with the self-checked N30 result: no
replicated C−B difference; P−C a weak secondary. Its text still says "pending
external review". When N30 has its own external review, update that label
and recheck the placeholder-era instructions below. Original instruction:
replace the placeholder with the C−B screen and confirmation
intervals (n=300 paired games each), the game-level CPU-matching label, and
the secondary contrasts as labelled secondary. Apply the protocol's decision
rule exactly; a non-replicated result is "no replicated difference", not
equivalence. Update the abstract, conclusion, Limitations ("equal-CPU games
are pending") and the ledger section 7.""",
"""3. **N30 and N31 -- done.** Both were externally validated on 2026-11-28
(`CLAUDE_AUDIT_2026-11-28.md`), their "pending external review" labels are
gone, and the audit's required changes are applied: the game count is 1,806
(1,800 scientific), not 5,400; the primary's confirmation sign is flagged as
boundary-decided; and N31's capacity claim is split into the mixture family
(per-key 0.014) and the product family (per-key 0.378 on held keys), with
amortisation named as the dominant term. N31's scale finding now appears in the
abstract and the conclusion, not only in Sect. 7, and boundary-epoch selection
is in Limitations.""")

sub("""5. **References.**
   - Bibliographic details (page numbers, author lists, venues) were written
     from the bounded source maps and from memory; verify each entry against
     the publisher record. In particular check Frank et al. 1998 page numbers,
     the Walsman et al. 2023 author list (the latest bounded pass could not
     re-open its primary URL), and whether Elmachtoub and Grigas should cite the
     Management Science version.
   - Standard mathematical results used without citation, because they are not
     in the bounded literature map: LP duality, Pinsker's inequality, and the
     I-projection / maximum-entropy Pythagorean identity (Csiszár). Add standard
     references after checking them.""",
"""5. **References -- partly closed.**
   - **Done:** Elmachtoub and Grigas now cites Manage. Sci. 68(1):9--26 (2022),
     confirmed against the publisher listing; the Walsman et al. author list is
     confirmed; and the three standard results are cited where used --
     Schrijver (1986) for LP duality, Csisz\\'ar--K\\"orner (2011) for Pinsker,
     and Csisz\\'ar (1975), Ann. Probab. 3(1):146--158, for the I-projection
     Pythagorean identity.
   - **Open:** Frank et al. 1998's page range 500--507 rests on **one**
     bibliographic source; check it against the AAAI proceedings. The remaining
     entries' page numbers and venues still need a pass against publisher
     records.""")

sub("""- Payoff tables are described as checked by invariants, not re-derived from the
  engine, as `CLAUDE_AUDIT_2026-11-27.md` records.""",
"""- Payoff tables are described as independently re-derived: a separate
  implementation of the rules, decoder, world enumeration and fixed continuation
  reproduced 778,644 integer entries over 1,951 tables with zero mismatches
  (`CLAUDE_AUDIT_2026-11-28.md`). The earlier "invariants only" wording is
  retired and must not come back.""")

if not ok:
    raise SystemExit(1)
tmp = str(P) + ".newtmp"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
os.replace(tmp, str(P))
print("paper README updated")
