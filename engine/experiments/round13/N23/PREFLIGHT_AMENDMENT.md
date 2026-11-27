# Pre-data textual collision-check clarification

23 November 2026, after the first preflight and BEFORE ANY N23 game/proposal draw.
The original receipt preflight.json stays unchanged with pass=false. It found
zero collisions against491930recorded addresses/2951580recorded states but a
literal substring2420000000 in an old round11 E3 context_seconds float,
0.009242000000085682. This is not an integer seed address.

preflight_v2.py reuses that completed audit, checks its raw-hit files with
whole-integer numeric-token boundaries (?<![0-9.])BASE(?![0-9.]), and requires
no actual integer-base token, no recorded address/state collision, plus the
additional non-journal state audit. It stores the original receipt/hash and
all rejected substring contexts. Fresh v2 receipt is separate; original failure
is not overwritten. No candidate base was changed. This is a pre-data technical
scan correction, not post-outcome retuning of any statistical gate/grid/count.

All scientific protocol, seed bases, contrasts, counts, snapshots, methods,
model bytes, timing gates and primary CI rules remain exactly as predeclared.
