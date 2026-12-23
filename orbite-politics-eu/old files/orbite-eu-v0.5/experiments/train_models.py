"""Train and compare, on simulated surges only. Run from the repo root (needs torch, scikit-learn).

1. Logistic regression, gradient boosting, CNN on the same data.
2. Leave-one-attack-out: train without one attack family, test on it.
3. Price of deception: how strong a fake echo does an attacker need to slip past?
Thresholds are set on a separate validation set, never on the test set.
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from orbite.surges import ATTACKS, batch, features, scale  # noqa: E402

torch.set_num_threads(2)
N, EPOCHS = 12000, 14


def net():
    n = torch.nn
    return n.Sequential(n.Conv1d(4, 24, 5, padding=2), n.ReLU(), n.MaxPool1d(2), n.Conv1d(24, 48, 5, padding=2), n.ReLU(), n.MaxPool1d(2))


class CNN(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.body, self.drop = net(), torch.nn.Dropout(0.2)
        self.f0, self.f1 = torch.nn.Linear(96, 32), torch.nn.Linear(32, 1)

    def forward(self, x):
        h = self.body(x)
        h = self.drop(torch.cat([h.mean(2), h.amax(2)], 1))
        return self.f1(torch.relu(self.f0(h)))[:, 0]


def fit_cnn(X, y, seed=0):
    torch.manual_seed(seed)
    m = CNN()
    xt, yt = torch.from_numpy(scale(X)), torch.tensor(y, dtype=torch.float32)
    opt = torch.optim.AdamW(m.parameters(), 3e-3, weight_decay=1e-3)
    steps = EPOCHS * (len(y) // 128 + 1)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, 6e-3, total_steps=steps)
    for _ in range(EPOCHS):
        for i in torch.randperm(len(y)).split(128):
            opt.zero_grad()
            torch.nn.functional.binary_cross_entropy_with_logits(m(xt[i]), yt[i]).backward()
            opt.step()
            sch.step()
    m.eval()

    def f(Z):
        with torch.no_grad():
            return m(torch.from_numpy(scale(Z))).numpy()
    f.model = m
    return f


def models(X, y):
    F = features(X)
    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(F, y)
    gb = HistGradientBoostingClassifier(random_state=0).fit(F, y)
    return {"Logistic regression": lambda Z: lr.decision_function(features(Z)),
            "Gradient boosting": lambda Z: gb.decision_function(features(Z)), "CNN": fit_cnn(X, y)}


def thr_at_precision(s, y, target=0.8):
    """Lowest cut-off reaching the target precision on validation data."""
    o = np.argsort(-s)
    prec = np.cumsum(y[o]) / np.arange(1, len(y) + 1)
    ok = np.nonzero(prec >= target)[0]
    ok = ok[ok >= 30]
    return s[o][ok[-1]] if len(ok) else np.inf


def main():
    out = {}
    Xtr, ytr, _ = batch(1, N)
    Xva, yva, _ = batch(2, 4000)
    Xte, yte, kte = batch(3, 8000)
    M = models(Xtr, ytr)
    T = {}
    out["standard"] = []
    for n, f in M.items():
        T[n] = thr_at_precision(f(Xva), yva)
        s = f(Xte)
        hit = s >= T[n]
        r = {"model": n, "auc": roc_auc_score(yte, s), "ap": average_precision_score(yte, s),
             "false_alarm": float(hit[yte == 0].mean()), "precision": float(yte[hit].mean()) if hit.any() else None, "recall": float(hit[yte == 1].mean())}
        r |= {f"recall_{k}": float(hit[kte == k].mean()) for k in ATTACKS}
        out["standard"].append(r)
        print(r, flush=True)
    out["unseen"] = []
    for k in ATTACKS:
        rest = [a for a in ATTACKS if a != k]
        A, b, _ = batch(10, N, rest)
        V, v, _ = batch(11, 4000, rest)
        Z, z, _ = batch(12, 4000, [k])
        r = {"attack": k}
        for n, f in models(A, b).items():
            t, s = thr_at_precision(f(V), v), f(Z)
            r[n] = float((s[z == 1] >= t).mean())
        out["unseen"].append(r)
        print(r, flush=True)
    out["spoof"] = []
    for sp in (0.0, 0.25, 0.5, 0.75, 1.0):
        r = {"spoof": sp}
        Z = {k: batch(20, 2000, [k], (sp, sp), organic=0.0)[0] for k in ATTACKS}
        for n, f in M.items():
            r[n] = {k: float((f(Z[k]) >= T[n]).mean()) for k in ATTACKS}
        out["spoof"].append(r)
        print(r, flush=True)
    # Platt calibration on validation data, then export the CNN for the NumPy app
    f = M["CNN"]
    cal = LogisticRegression().fit(f(Xva)[:, None], yva)
    sd = {k: v.numpy() for k, v in f.model.state_dict().items()}
    np.savez(ROOT / "orbite" / "cnn_weights.npz", c0w=sd["body.0.weight"], c0b=sd["body.0.bias"], c1w=sd["body.3.weight"], c1b=sd["body.3.bias"],
             f0w=sd["f0.weight"], f0b=sd["f0.bias"], f1w=sd["f1.weight"], f1b=sd["f1.bias"], cal=np.array([cal.coef_[0, 0], cal.intercept_[0]]))
    from orbite.cnn import SurgeCNN
    p = SurgeCNN().score(Xte)
    ref = cal.predict_proba(f(Xte)[:, None])[:, 1]
    out["export_max_diff"] = float(np.abs(p - ref).max())
    out["brier"] = float(((p - yte) ** 2).mean())
    out["threshold"] = float(1 / (1 + np.exp(-(cal.coef_[0, 0] * T["CNN"] + cal.intercept_[0]))))
    print(out["export_max_diff"], out["brier"], out["threshold"])
    (ROOT / "orbite" / "model_card.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
