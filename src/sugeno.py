"""Birinci derece Sugeno (TSK).

Öncül kısım Mamdani ile aynı: aynı kurallar, aynı üyelik fonksiyonları, min-VE.
Fark sonuç kısmında: her kural bir küme değil, girdilerin doğrusal fonksiyonunu üretir
  z_i = a0 + a1*oran + a2*gun + a3*yanit + a4*ziyaret
Çıkış ağırlıklı ortalamadır: risk = Σ w_i z_i / Σ w_i  (durulaştırma gerekmez).

Sonuç katsayıları eğitim verisinden en küçük karelerle öğrenilir (ANFIS'in LSE adımı).
Hedef = gelmedi × 100. Öğrenilmezse başlangıç: her kural sabit, kendi çıkış kümesinin
tepe noktası (sıfırıncı derece Sugeno), yani Mamdani'ye yakın bir yaklaşım.
"""

from __future__ import annotations

import numpy as np

from .rules import KURALLAR
from .variables import GIRDILER

TEPE = {"dusuk": 10.0, "orta": 40.0, "yuksek": 68.0, "cok_yuksek": 90.0}
_GIRDI_ADLARI = [d.ad for d in GIRDILER]
_OLCEK = np.array([100.0, 30.0, 48.0, 20.0])  # girdileri 0-1'e çeker, katsayılar okunur kalır


def atesleme(X: np.ndarray, girdiler=GIRDILER) -> np.ndarray:
    """X: (n, 4) [oran, gun, yanit, ziyaret] -> (n, kural sayısı) normalize edilmemiş güçler."""
    mu = {}
    for j, d in enumerate(girdiler):
        for k in d.kumeler:
            mu[(d.ad, k.ad)] = np.interp(X[:, j], d.evren, k.uyelik(d.evren))
    W = np.empty((len(X), len(KURALLAR)))
    for i, kural in enumerate(KURALLAR):
        W[:, i] = np.min([mu[(d, c)] for d, c in kural.kosul.items()], axis=0)
    return W


class Sugeno:
    def __init__(self, ridge: float = 1.0, girdiler=GIRDILER):
        self.ridge = ridge
        self.girdiler = girdiler
        # (kural, 5) katsayılar; başlangıç = sıfırıncı derece, tepe değerleri
        self.katsayi = np.zeros((len(KURALLAR), 5))
        self.katsayi[:, 0] = [TEPE[k.sonuc] for k in KURALLAR]

    @staticmethod
    def _tasarim(X):
        Xs = X / _OLCEK
        return np.hstack([np.ones((len(X), 1)), Xs])  # (n, 5)

    def fit(self, X: np.ndarray, y: np.ndarray) -> "Sugeno":
        W = atesleme(X, self.girdiler)
        Wn = W / np.maximum(W.sum(1, keepdims=True), 1e-12)
        A = (Wn[:, :, None] * self._tasarim(X)[:, None, :]).reshape(len(X), -1)
        # Ridge: başlangıç değerlerine doğru büzer (az veri gören kural saçmalamasın)
        theta0 = self.katsayi.ravel()
        lam = self.ridge * np.eye(A.shape[1])
        theta = np.linalg.solve(A.T @ A + lam, A.T @ y + lam @ theta0)
        self.katsayi = theta.reshape(len(KURALLAR), 5)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        W = atesleme(X, self.girdiler)
        Wn = W / np.maximum(W.sum(1, keepdims=True), 1e-12)
        z = self._tasarim(X) @ self.katsayi.T  # (n, kural)
        return np.clip((Wn * z).sum(1), 0, 100)


def girdi_matrisi(df) -> np.ndarray:
    return df[_GIRDI_ADLARI].to_numpy(dtype=float)
