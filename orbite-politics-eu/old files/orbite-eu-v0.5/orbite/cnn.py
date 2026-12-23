"""Small 1-D convolutional network that reads the shape of a surge. Runs on NumPy: no PyTorch in the app.

Weights come from experiments/train_models.py (PyTorch). `explain` blanks out one stretch of hours at a
time and reports how much the score moves, so an analyst can see which hours drove it.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .surges import HOURS, scale

WEIGHTS = Path(__file__).with_name("cnn_weights.npz")


def _conv(x, w, b):
    k = w.shape[2]
    x = np.pad(x, ((0, 0), (0, 0), (k // 2, k // 2)))
    v = np.lib.stride_tricks.sliding_window_view(x, k, axis=2)          # n, in, t, k
    return np.einsum("nitk,oik->not", v, w, optimize=True) + b[None, :, None]


class SurgeCNN:
    def __init__(self, path: Path = WEIGHTS) -> None:
        self.w = dict(np.load(path))

    def score(self, X: np.ndarray) -> np.ndarray:
        return self._forward(scale(X))

    def _forward(self, h: np.ndarray) -> np.ndarray:
        w = self.w
        for i in (0, 1):
            h = np.maximum(_conv(h, w[f"c{i}w"], w[f"c{i}b"]), 0)
            n, c, t = h.shape
            h = h[:, :, :t // 2 * 2].reshape(n, c, t // 2, 2).max(3)
        h = np.concatenate([h.mean(2), h.max(2)], 1)
        h = np.maximum(h @ w["f0w"].T + w["f0b"], 0)
        z = (h @ w["f1w"].T + w["f1b"])[:, 0]
        return 1 / (1 + np.exp(-(w["cal"][0] * z + w["cal"][1])))

    def explain(self, x: np.ndarray, width: int = 6) -> np.ndarray:
        """Per hour of the platform curve: score change when that stretch is flattened (+ = looked bought)."""
        base = scale(x[None])
        full = self._forward(base)[0]
        starts = range(0, HOURS - width + 1, 2)
        m = np.repeat(base, len(starts), 0)
        for i, s in enumerate(starts):
            m[i, 0, s:s + width] = 0
        d = full - self._forward(m)
        out, n = np.zeros(HOURS), np.zeros(HOURS)
        for i, s in enumerate(starts):
            out[s:s + width] += d[i]
            n[s:s + width] += 1
        return out / np.maximum(n, 1)
