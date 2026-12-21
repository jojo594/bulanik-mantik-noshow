"""Ortak değerlendirme: aksiyon maliyeti, beklenen kayıp, eşik ayarı.

Aksiyon varsayımları (göreli gelmeme azaltımı, randevu başına maliyet TL):
- Telefon: ~3 dk personel zamanı.
- Kapora: istenen müşterinin ~%5'i salonu bırakır × ~3.000 TL müşteri değeri ≈ 150 TL.
Bu sayılar tahmin; experiments/duyarlilik.py bunları değiştirerek sınar.
"""

from __future__ import annotations

import itertools

import numpy as np

from .variables import AKSIYONLAR

ADLAR = [a for _, a in AKSIYONLAR]
VARSAYILAN_ESIK = tuple(e for e, _ in AKSIYONLAR[1:])  # (30, 55, 75)
AZALTIM = np.array([0.00, 0.15, 0.35, 0.60])
MALIYET = np.array([0.0, 0.0, 20.0, 150.0])


def aksiyon_indeksi(puan, esik=VARSAYILAN_ESIK) -> np.ndarray:
    return np.searchsorted(np.asarray(esik), np.asarray(puan), side="right")


def aksiyon_kayip_tablosu(p, ucret, azaltim=AZALTIM, maliyet=MALIYET) -> np.ndarray:
    """(n, 4): her randevu için her aksiyonun beklenen kaybı (TL)."""
    p = np.asarray(p, float)[:, None]
    u = np.asarray(ucret, float)[:, None]
    return p * (1 - azaltim[None, :]) * u + maliyet[None, :]


def beklenen_kayip(puan, p, ucret, esik=VARSAYILAN_ESIK, azaltim=AZALTIM, maliyet=MALIYET) -> float:
    tablo = aksiyon_kayip_tablosu(p, ucret, azaltim, maliyet)
    a = aksiyon_indeksi(puan, esik)
    return float(tablo[np.arange(len(a)), a].sum())


def esik_ayarla(puan, p, ucret, adim=2.5, azaltim=AZALTIM, maliyet=MALIYET) -> tuple[float, float, float]:
    """Eğitim kümesinde kaybı en aza indiren 3 eşik (t1 <= t2 <= t3), ızgara araması.

    Eşit eşiklere izin var: bir aksiyonun hiç kullanılmaması da bir seçenek.
    """
    tablo = aksiyon_kayip_tablosu(p, ucret, azaltim, maliyet)
    puan = np.asarray(puan)
    izgara = np.arange(0, 100 + adim, adim)
    # her eşik için "puan >= t" maskesi bir kez
    maske = {t: puan >= t for t in izgara}
    en_iyi, secim = np.inf, VARSAYILAN_ESIK
    for t1, t2, t3 in itertools.combinations_with_replacement(izgara, 3):
        a = maske[t1].astype(int) + maske[t2] + maske[t3]
        k = tablo[np.arange(len(a)), a].sum()
        if k < en_iyi:
            en_iyi, secim = k, (float(t1), float(t2), float(t3))
    return secim
