"""Vektörel Mamdani: binlerce randevuyu tek seferde puanlar.

src/mamdani.py ile aynı matematik (min-VE, min-implikasyon, max-agregasyon,
skfuzzy'nin centroid/bisector/MOM formülleri). Fark yalnızca hız: deneylerde
(duyarlılık, çoklu tohum) on binlerce satır puanlanıyor.
Doğrulama: uv run python -m src.hizli  (mamdani.py ile farkı yazar)
"""

from __future__ import annotations

import numpy as np

from .rules import KURALLAR
from .sugeno import atesleme
from .variables import GIRDILER, RISK

_CIKIS = [k.ad for k in RISK.kumeler]
_X = RISK.evren
_MF = np.stack([k.uyelik(_X) for k in RISK.kumeler])  # (4, m)
# kural -> çıkış kümesi indeksi
_HEDEF = np.array([_CIKIS.index(k.sonuc) for k in KURALLAR])


def birlesik(X: np.ndarray, girdiler=GIRDILER) -> np.ndarray:
    """(n, 4) girdi -> (n, m) birleşik çıkış kümesi."""
    W = atesleme(X, girdiler)  # (n, 25)
    H = np.zeros((len(X), len(_CIKIS)))
    for j in range(len(_CIKIS)):
        sec = _HEDEF == j
        if sec.any():
            H[:, j] = W[:, sec].max(1)
    # max_j min(h_j, mf_j)
    return np.minimum(H[:, :, None], _MF[None, :, :]).max(1)


def _alanlar(Y):
    x1, x2 = _X[:-1], _X[1:]
    y1, y2 = Y[:, :-1], Y[:, 1:]
    dx = x2 - x1
    alan = 0.5 * dx * (y1 + y2)  # dört durumun hepsi bu formüle iner
    # skfuzzy'nin moment formülleri
    with np.errstate(invalid="ignore", divide="ignore"):
        moment = np.where(
            y1 == y2, 0.5 * (x1 + x2),
            np.where(y1 == 0, 2 / 3 * dx + x1,
                     np.where(y2 == 0, 1 / 3 * dx + x1,
                              (2 / 3 * dx * (y2 + 0.5 * y1)) / (y1 + y2) + x1)))
    moment = np.nan_to_num(moment)
    return alan, moment


def durulastir(Y: np.ndarray) -> dict[str, np.ndarray]:
    alan, moment = _alanlar(Y)
    toplam = alan.sum(1)
    bos = toplam == 0
    t = np.where(bos, 1, toplam)
    centroid = (alan * moment).sum(1) / t

    # bisector: kümülatif alanın yarıyı geçtiği aralıkta skfuzzy'nin kapalı formu
    kum = np.cumsum(alan, 1)
    idx = (kum >= (toplam / 2)[:, None]).argmax(1)
    r = np.arange(len(Y))
    once = np.where(idx == 0, 0, kum[r, np.maximum(idx - 1, 0)])
    sub = toplam / 2 - once
    x1, x2 = _X[idx], _X[idx + 1]
    y1, y2 = Y[r, idx], Y[r, idx + 1]
    dx = x2 - x1
    with np.errstate(invalid="ignore", divide="ignore"):
        kok = np.sqrt(np.maximum(2 * sub * (y2 - y1) / dx + y1**2, 0))
        egik = x1 + (kok - y1) * dx / (y2 - y1)
        duz = sub / y1 + x1
    bisector = np.where(y1 == y2, duz, egik)

    mx = Y.max(1, keepdims=True)
    tepe = Y == mx
    mom = (tepe * _X).sum(1) / tepe.sum(1)

    out = {"centroid": centroid, "bisector": bisector, "mom": mom}
    return {k: np.where(bos, 50.0, v) for k, v in out.items()}


def puanla(X: np.ndarray, girdiler=GIRDILER) -> dict[str, np.ndarray]:
    return durulastir(birlesik(np.asarray(X, dtype=float), girdiler))


if __name__ == "__main__":
    from . import mamdani
    from .data_gen import uret
    from .sugeno import girdi_matrisi

    df = uret(n=800)
    yavas = mamdani.toplu_hepsi(df)
    hizli = puanla(girdi_matrisi(df))
    for k in yavas:
        print(k, "en büyük fark:", float(np.abs(yavas[k] - hizli[k]).max()))
