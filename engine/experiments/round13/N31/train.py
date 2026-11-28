"""N31 matched learners (Claude). Arms A (product, marginal CE), B (product, joint NLL), C (4-mixture, joint NLL).
CPU torch, float64, 1 thread. 5 seeds per arm; epoch in {10,20,40} by validation loss in the arm's objective.
Writes results/models/<arm>_s<seed>.pt + .json. env JUDGEMENT_JOB_DEADLINE. python -B train.py"""
from lib31 import *
import torch

torch.set_num_threads(1)
torch.set_default_dtype(torch.float64)
ARMS = {"A": (1, "marginal_ce"), "B": (1, "joint_nll"), "C": (4, "joint_nll")}
EPOCHS, CHECK, BATCH, LR, SEEDS = 40, (10, 20, 40), 64, 1e-3, 5


def load_split(split):
    chosen = json.loads((TASK / "results/selection.json").read_text())[split]
    recs = []
    for r in chosen:
        z = np.load(TASK / "results/data" / split / f"{r['kid']:07d}.npz")
        own = z["owners"].astype(np.int64)
        W, U = own.shape                      # U = 9 - (first-trick cards already seen) in 6..9
        oh = np.zeros((W, 27))
        for u in range(U):
            oh[np.arange(W), 3 * u + own[:, u]] = 1
        post = z["posterior"]
        marg = oh[post].mean(0).reshape(9, 3)  # padded rows u >= U are all zero
        allowed = np.zeros((9, 3), bool)
        for u in range(U):
            allowed[u, np.unique(own[:, u])] = True
        unseen = np.zeros(9, np.int64)
        unseen[:U] = z["unseen"].astype(np.int64)
        rec = {"kid": r["kid"], "hand": tuple(r["hand"]), "x": z["x"], "oh": oh, "post": post, "unseen": unseen, "U": U,
               "marg": marg, "allowed": allowed}
        if "Q" in z.files:
            rec["Q"] = z["Q"].astype(np.int64)
        recs.append(rec)
    return recs


class Net(torch.nn.Module):
    def __init__(self, K):
        super().__init__()
        self.K = K
        self.body = torch.nn.Sequential(torch.nn.Linear(NF, 128), torch.nn.ReLU(), torch.nn.Linear(128, 128), torch.nn.ReLU())
        self.theta = torch.nn.Linear(128, K * 36)
        self.mix = torch.nn.Linear(128, K)

    def forward(self, x):
        h = self.body(x)
        return self.theta(h).view(-1, self.K, 12, 3), torch.log_softmax(self.mix(h), -1)


def batch_tensors(recs):
    B = len(recs)
    Wm = max(r["oh"].shape[0] for r in recs)
    oh = torch.zeros(B, Wm, 27)
    pad = torch.ones(B, Wm, dtype=torch.bool)
    pw = torch.zeros(B, Wm)
    for i, r in enumerate(recs):
        W = r["oh"].shape[0]
        oh[i, :W] = torch.from_numpy(r["oh"])
        pad[i, :W] = False
        pw[i, torch.from_numpy(r["post"])] = 1.0 / len(r["post"])
    x = torch.from_numpy(np.stack([r["x"] for r in recs]))
    un = torch.from_numpy(np.stack([r["unseen"] for r in recs]))
    marg = torch.from_numpy(np.stack([r["marg"] for r in recs]))
    allowed = torch.from_numpy(np.stack([r["allowed"] for r in recs]))
    return x, oh, pad, pw, un, marg, allowed


def log_q(net, x, oh, pad, un):
    th, lpi = net(x)                                              # (B,K,12,3), (B,K)
    idx = un[:, None, :, None].expand(-1, net.K, -1, 3)
    tu = torch.gather(th, 2, idx).reshape(th.shape[0], net.K, 27)  # (B,K,27)
    E = torch.einsum("bwj,bkj->bkw", oh, tu)                       # (B,K,W)
    E = E.masked_fill(pad[:, None, :], -1e300)
    lq_k = E - torch.logsumexp(E, -1, keepdim=True)
    return torch.logsumexp(lpi[:, :, None] + lq_k, 1), tu        # (B,W)


def loss(net, kind, T):
    x, oh, pad, pw, un, marg, allowed = T
    if kind == "joint_nll":
        lq, _ = log_q(net, x, oh, pad, un)
        return -(pw * lq.masked_fill(pad, 0.0)).sum(1).mean()
    th, _ = net(x)
    tu = torch.gather(th[:, 0], 1, un[:, :, None].expand(-1, -1, 3))  # (B,9,3)
    lp = torch.log_softmax(tu.masked_fill(~allowed, -1e300), -1).masked_fill(~allowed, 0.0)
    return -(marg * lp).sum((1, 2)).mean()


def evaluate_loss(net, kind, recs):
    with torch.no_grad():
        tot = 0.0
        for i in range(0, len(recs), 256):
            ch = recs[i:i + 256]
            tot += float(loss(net, kind, batch_tensors(ch))) * len(ch)
    return tot / len(recs)


def main():
    out = TASK / "results/models"
    out.mkdir(parents=True, exist_ok=True)
    train, val = load_split("train"), load_split("validation")
    log(f"N31 training start: {len(train)} train / {len(val)} validation keys")
    for arm, (K, kind) in ARMS.items():
        for seed in range(SEEDS):
            if (out / f"{arm}_s{seed}.json").exists():
                continue
            ss = np.random.SeedSequence([OPT_BASE, DOMAIN, ord(arm), seed])
            torch.manual_seed(int(ss.generate_state(1)[0]))
            order_rng = np.random.default_rng(ss.spawn(1)[0])
            net = Net(K)
            opt = torch.optim.Adam(net.parameters(), lr=LR)
            best, trace = None, []
            for ep in range(1, EPOCHS + 1):
                check()
                perm = order_rng.permutation(len(train))
                for i in range(0, len(perm), BATCH):
                    opt.zero_grad()
                    l = loss(net, kind, batch_tensors([train[j] for j in perm[i:i + BATCH]]))
                    l.backward()
                    opt.step()
                if ep in CHECK:
                    v = evaluate_loss(net, kind, val)
                    trace.append({"epoch": ep, "val_loss": v})
                    if best is None or v < best[1]:
                        best = (ep, v)
                        torch.save(net.state_dict(), out / f"{arm}_s{seed}.pt")
            save(out / f"{arm}_s{seed}.json", {"arm": arm, "K": K, "objective": kind, "seed": seed, "selected_epoch": best[0],
                                              "val_loss": best[1], "trace": trace, "model_sha256": sha(out / f"{arm}_s{seed}.pt"),
                                              "torch": torch.__version__, "numpy": np.__version__, "utc": stamp()})
            log(f"N31 fit {arm} s{seed}: epoch {best[0]} val {best[1]:.6f}")
    save(TASK / "results/training_complete.json", {"utc": stamp()})


if __name__ == "__main__":
    main()
