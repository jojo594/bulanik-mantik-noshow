"""Mamdani çıkarımı: min-VE, min-implikasyon, max-agregasyon, 3 durulaştırma.

Bilerek elle yazıldı (skfuzzy.control kullanılmadı): her ara adım (bulanıklaştırma,
kural ateşleme gücü, kırpılmış çıkış, birleşik küme) dışarı verilebilsin; demo ve
rapordaki adım adım örnek bunlara dayanıyor.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import skfuzzy as fuzz

from .rules import KURALLAR, Kural
from .variables import GIRDILER, RISK

DURULASTIRMALAR = ("centroid", "bisector", "mom")

# Çıkış kümelerinin evren üzerindeki üyelik eğrileri (bir kez hesaplanır)
_RISK_MF = {k.ad: k.uyelik(RISK.evren) for k in RISK.kumeler}


@dataclass
class MamdaniSonuc:
    girdi: dict[str, float]
    bulanik: dict[str, dict[str, float]]  # değişken -> küme -> μ
    atesleme: list[tuple[Kural, float]]  # kural, ateşleme gücü
    birlesik: np.ndarray  # agregasyon sonrası çıkış kümesi
    puan: dict[str, float]  # durulaştırma yöntemi -> crisp risk


def bulaniklastir(girdi: dict[str, float]) -> dict[str, dict[str, float]]:
    return {d.ad: d.bulaniklastir(girdi[d.ad]) for d in GIRDILER}


def cikar(oran: float, gun: float, yanit: float, ziyaret: float) -> MamdaniSonuc:
    girdi = {"oran": oran, "gun": gun, "yanit": yanit, "ziyaret": ziyaret}
    mu = bulaniklastir(girdi)
    atesleme = [(k, min(mu[d][c] for d, c in k.kosul.items())) for k in KURALLAR]

    birlesik = np.zeros_like(RISK.evren, dtype=float)
    for k, w in atesleme:
        if w > 0:
            birlesik = np.maximum(birlesik, np.minimum(w, _RISK_MF[k.sonuc]))

    if birlesik.max() == 0:  # kapsama sayesinde olmamalı; yine de güvenli taraf
        puan = {y: 50.0 for y in DURULASTIRMALAR}
    else:
        puan = {y: float(fuzz.defuzz(RISK.evren, birlesik, y)) for y in DURULASTIRMALAR}
    return MamdaniSonuc(girdi, mu, atesleme, birlesik, puan)


def risk(oran: float, gun: float, yanit: float, ziyaret: float, yontem: str = "centroid") -> float:
    return cikar(oran, gun, yanit, ziyaret).puan[yontem]


def toplu(df, yontem: str = "centroid") -> np.ndarray:
    """DataFrame (oran, gun, yanit, ziyaret sütunları) için risk puanları."""
    return np.array(
        [cikar(r.oran, r.gun, r.yanit, r.ziyaret).puan[yontem] for r in df.itertuples()]
    )


def toplu_hepsi(df) -> dict[str, np.ndarray]:
    sonuclar = [cikar(r.oran, r.gun, r.yanit, r.ziyaret).puan for r in df.itertuples()]
    return {y: np.array([s[y] for s in sonuclar]) for y in DURULASTIRMALAR}


if __name__ == "__main__":
    s = cikar(oran=35, gun=20, yanit=20, ziyaret=1)
    print("Bulanık:", s.bulanik)
    for k, w in s.atesleme:
        if w > 0:
            print(f"  R{k.no:02d} w={w:.2f}  {k.metin()}")
    print("Puan:", s.puan)
