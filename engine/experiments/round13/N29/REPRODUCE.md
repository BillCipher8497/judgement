# Reproduction and preserved failure

The frozen producer saved all candidates then exited1 in its final hash guard:
a string path was passed to p.read_bytes(). Original source, values and failure
are preserved. completion_repair.json records metadata repair; the producer
adapter receipt records the full deterministic replay with every scientific
candidate/progress file required byte-identical. No method/parameter/grid/input
change, no new scientific replicate. Use the additive adapter, not an edit to
the frozen producer. Set a fresh absolute JUDGEMENT_JOB_DEADLINE, then from root:

```
python engine/experiments/round12/bounded_job.py engine/experiments/round13/session20261123d/reproduce_n29.py
python engine/experiments/round12/bounded_job.py engine/experiments/round13/N29/verify.py
```

The adapter normalizes only the hash helper's str/Path input. Hash/source
mismatch halts. All scientific interpretations remain pending external audit.
The adapter is an archived-output replay check: it expects the recorded case files supplied in this packet so it can require byte identity. It is not a clean public-export installation gate.
