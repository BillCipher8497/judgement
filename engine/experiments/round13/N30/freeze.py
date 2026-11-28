"""Hash every N30 source and the read-only dependencies it imports, before any draw."""
from lib30 import *

paths = [*TASK.glob("*.py"), TASK / "PROTOCOL.md", TASK / "results" / "preflight.json",
         R13 / "N23" / "lib23.py", *[L.N4 / f for f in ("policy.py", "product.py", "public_belief.py")],
         *(L.ENGINE / "judgement").rglob("*.py"), L.ENGINE / "experiments" / "play" / "common.py",
         L.ENGINE / "experiments" / "phase1" / "results" / "model_ta_final.json"]
belief = L.FrozenBelief()
paths += [L.ROOT / p for p in belief.artifacts] + [L.N4.parent / "N1" / "belief.py"]
d = {str(p): sha(p) for p in paths if "__pycache__" not in str(p)}
out = TASK / "results" / "sources.json"
if out.exists():
    assert json.loads(out.read_text()) == d, "sources changed since freeze"
else:
    save(out, d)
print(len(d), "sources frozen")
