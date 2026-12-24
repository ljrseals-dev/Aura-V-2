"""
True-peak look-ahead limiter. Peaks are measured at 4x oversampling.
Offline: the gain sees ahead, so the output is not delayed.
"""

import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly


class TruePeakLimiter:
    def __init__(self, sample_rate: float = 44100.0, ceiling_dbtp: float = -1.0,
                 release_ms: float = 50.0, lookahead_ms: float = 5.0):
        self.sample_rate = sample_rate
        # 0.15 dB margin for dither and estimator error
        self.ceiling = 10.0 ** ((ceiling_dbtp - 0.15) / 20.0)
        self.release = np.exp(-1.0 / (sample_rate * release_ms * 1e-3))
        self.lookahead = max(1, int(sample_rate * lookahead_ms * 1e-3))
        self.latency_samples = 0

    def reset(self):
        pass

    def process(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x, dtype=np.float64)
        if not len(x):
            return x.astype(np.float32)
        over = np.abs(resample_poly(x, 4, 1)).reshape(-1, 4).max(axis=1)
        need = np.minimum(1.0, self.ceiling / np.maximum(np.maximum(over, np.abs(x)), 1e-12))
        held = minimum_filter1d(need, 2 * self.lookahead + 1, mode="nearest")
        gain, g = np.empty_like(held), 1.0
        for i, target in enumerate(held.tolist()):
            g = target if target < g else self.release * g + (1.0 - self.release) * target
            gain[i] = g
        gain = uniform_filter1d(gain, self.lookahead, mode="nearest")
        return (x * gain).astype(np.float32)
