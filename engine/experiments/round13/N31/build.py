"""N31 data build (Claude). 1) frozen selection; 2) resource gate on 16 pilot payoff tables (screen keys);
3) all key records (payoffs only for screen/confirmation). One npz per key; resumable.
env JUDGEMENT_JOB_DEADLINE. python -B build.py"""
from lib31 import *


def main():
    out = TASK / "results"
    pre = json.loads((out / "preflight.json").read_text())
    assert pre["pass"]
    data = W.corpus(TAG)
    sel = out / "selection.json"
    if not sel.exists():
        chosen, meta = selection(data)
        save(sel, chosen)
        save(out / "selection_meta.json", meta)
        save(out / "selection_freeze.json", {"utc": stamp(), "selection_sha256": sha(sel), "meta": meta})
        log(f"N31 selection frozen: {meta}")
    chosen = json.loads(sel.read_text())
    assert sha(sel) == json.loads((out / "selection_freeze.json").read_text())["selection_sha256"]
    gate = out / "resource_gate.json"
    order = [("screen", r["kid"]) for r in chosen["screen"][:16]]
    if not gate.exists():
        t = []
        (out / "data" / "screen").mkdir(parents=True, exist_ok=True)
        for stage, kid in order:
            check()
            t0 = time.perf_counter()
            rec = build(kid, data, True)
            t.append(time.perf_counter() - t0)
            np.savez_compressed(out / "data" / stage / f"{kid:07d}.npz", **rec)
        t1 = time.perf_counter()
        for r in chosen["train"][:32]:
            build(r["kid"], data, False)
        per_struct = (time.perf_counter() - t1) / 32
        held = len(chosen["screen"]) + len(chosen["confirmation"])
        forecast = held * max(t) + (len(chosen["train"]) + len(chosen["validation"])) * per_struct + 3 * 3600 + 1800
        ok = forecast <= float(os.environ["JUDGEMENT_JOB_DEADLINE"]) - time.time()
        save(gate, {"pilot_payoff_seconds": t, "structure_seconds": per_struct, "forecast_seconds_including_3h_training": forecast,
                    "pass": ok, "timing_only": True, "utc": stamp()})
        log(f"N31 resource gate pass={ok}: forecast {forecast:.0f}s (max table {max(t):.1f}s, structure {per_struct:.2f}s)")
    if not json.loads(gate.read_text())["pass"]:
        save(out / "scope_failure.json", {"reason": "resource gate", "utc": stamp()})
        log("N31 scope failure: resource gate")
        return
    for stage in ("screen", "confirmation", "validation", "train"):
        folder = out / "data" / stage
        folder.mkdir(parents=True, exist_ok=True)
        for i, r in enumerate(chosen[stage]):
            p = folder / f"{r['kid']:07d}.npz"
            if p.exists():
                continue
            check()
            rec = build(r["kid"], data, stage in ("screen", "confirmation"))
            tmp = p.with_suffix(".tmp.npz")
            np.savez_compressed(tmp, **rec)
            tmp.replace(p)
            if (i + 1) % 200 == 0:
                log(f"N31 build {stage} {i + 1}/{len(chosen[stage])}")
        log(f"N31 build {stage} complete {len(chosen[stage])}")
    save(out / "build_complete.json", {"utc": stamp(), "counts": {s: len(v) for s, v in chosen.items()}})


if __name__ == "__main__":
    main()
