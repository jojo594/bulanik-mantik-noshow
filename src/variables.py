"""Girdi/çıkış değişkenleri ve üyelik fonksiyonları.

Parametreler onaylı tasarım planından gelir. Tek kaynak burasıdır:
Mamdani, Sugeno ve demo aynı tanımları kullanır.

Çalıştırma: uv run python -m src.variables  -> figures/uyelik_fonksiyonlari.png
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import skfuzzy as fuzz

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"


@dataclass(frozen=True)
class Kume:
    ad: str  # kod içi anahtar (ascii)
    etiket: str  # grafikte görünen Türkçe ad
    tip: str  # "tri" | "trap"
    parametre: tuple[float, ...]

    def uyelik(self, evren: np.ndarray) -> np.ndarray:
        if self.tip == "tri":
            return fuzz.trimf(evren, list(self.parametre))
        return fuzz.trapmf(evren, list(self.parametre))


@dataclass(frozen=True)
class Degisken:
    ad: str
    etiket: str
    birim: str
    evren: np.ndarray
    kumeler: tuple[Kume, ...]

    def kume(self, ad: str) -> Kume:
        return next(k for k in self.kumeler if k.ad == ad)

    def bulaniklastir(self, x: float) -> dict[str, float]:
        """Crisp bir değerin her kümeye üyelik derecesi."""
        x = float(np.clip(x, self.evren[0], self.evren[-1]))
        return {
            k.ad: float(fuzz.interp_membership(self.evren, k.uyelik(self.evren), x))
            for k in self.kumeler
        }


ORAN = Degisken(
    "oran", "Geçmiş gelmeme oranı", "%", np.arange(0, 100.5, 0.5),
    (
        Kume("dusuk", "düşük", "trap", (0, 0, 10, 25)),
        Kume("orta", "orta", "tri", (15, 35, 55)),
        Kume("yuksek", "yüksek", "trap", (45, 65, 100, 100)),
    ),
)

GUN = Degisken(
    "gun", "Kaç gün önceden alındı", "gün", np.arange(0, 30.1, 0.1),
    (
        Kume("kisa", "kısa", "trap", (0, 0, 2, 5)),
        Kume("orta", "orta", "tri", (3, 8, 14)),
        Kume("uzun", "uzun", "trap", (10, 18, 30, 30)),
    ),
)

YANIT = Degisken(
    "yanit", "Hatırlatma yanıt süresi", "saat, 48 = yanıt yok", np.arange(0, 48.1, 0.1),
    (
        Kume("hizli", "hızlı", "trap", (0, 0, 2, 6)),
        Kume("gec", "geç", "tri", (4, 12, 24)),
        Kume("yok", "yok", "trap", (18, 36, 48, 48)),
    ),
)

ZIYARET = Degisken(
    "ziyaret", "Önceki ziyaret sayısı", "ziyaret", np.arange(0, 20.05, 0.05),
    (
        Kume("yeni", "yeni", "trap", (0, 0, 1, 3)),
        Kume("duzenli", "düzenli", "tri", (2, 6, 10)),
        Kume("sadik", "sadık", "trap", (8, 12, 20, 20)),
    ),
)

RISK = Degisken(
    "risk", "No-show riski", "puan", np.arange(0, 100.5, 0.5),
    (
        Kume("dusuk", "düşük", "trap", (0, 0, 15, 30)),
        Kume("orta", "orta", "tri", (20, 40, 60)),
        Kume("yuksek", "yüksek", "tri", (50, 68, 85)),
        Kume("cok_yuksek", "çok yüksek", "trap", (75, 90, 100, 100)),
    ),
)

GIRDILER: tuple[Degisken, ...] = (ORAN, GUN, YANIT, ZIYARET)


def ruspini(d: Degisken) -> Degisken:
    """Aynı çekirdekler, eğimler komşu çekirdekler arasında: her noktada üyelikler toplamı 1,
    komşu kümeler 0,5'te kesişir (Ruspini bölüntüsü). Duyarlılık analizi için alternatif."""
    cekirdek = [(k.parametre[1], k.parametre[1]) if k.tip == "tri" else (k.parametre[1], k.parametre[2])
                for k in d.kumeler]
    yeni = []
    for i, k in enumerate(d.kumeler):
        sol = cekirdek[i - 1][1] if i > 0 else cekirdek[i][0]
        sag = cekirdek[i + 1][0] if i < len(d.kumeler) - 1 else cekirdek[i][1]
        a, b = cekirdek[i]
        p = (sol, a, sag) if k.tip == "tri" else (sol if i > 0 else a, a, b, sag if i < len(d.kumeler) - 1 else b)
        yeni.append(Kume(k.ad, k.etiket, k.tip, p))
    return Degisken(d.ad, d.etiket, d.birim, d.evren, tuple(yeni))


RUSPINI_GIRDILER: tuple[Degisken, ...] = tuple(ruspini(d) for d in GIRDILER)

# Aksiyon eşikleri (alt sınır dahil)
AKSIYONLAR: tuple[tuple[float, str], ...] = (
    (0, "Tek hatırlatma"),
    (30, "Çift hatırlatma"),
    (55, "Telefonla teyit"),
    (75, "Kapora veya yedek randevu"),
)


def aksiyon(risk: float) -> str:
    secilen = AKSIYONLAR[0][1]
    for esik, ad in AKSIYONLAR:
        if risk >= esik:
            secilen = ad
    return secilen


def kapsama_kontrolu(degisken: Degisken) -> float:
    """Evrendeki en düşük toplam üyelik. 0 ise o noktada hiçbir küme yok demektir."""
    toplam = np.max([k.uyelik(degisken.evren) for k in degisken.kumeler], axis=0)
    return float(toplam.min())


def ciz(cikti: Path | None = None) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cikti = cikti or FIGURES / "uyelik_fonksiyonlari.png"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    degiskenler = (*GIRDILER, RISK)
    fig, eksenler = plt.subplots(len(degiskenler), 1, figsize=(8, 2.3 * len(degiskenler)))
    for ax, d in zip(eksenler, degiskenler):
        for k in d.kumeler:
            ax.plot(d.evren, k.uyelik(d.evren), linewidth=2, label=k.etiket)
        ax.set_title(f"{d.etiket} ({d.birim})", fontsize=11, loc="left")
        ax.set_ylim(-0.05, 1.35)
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.set_ylabel("μ")
        ax.grid(alpha=0.25)
        ax.legend(loc="upper right", fontsize=9, frameon=False, ncol=len(d.kumeler))
    for esik, _ in AKSIYONLAR[1:]:
        eksenler[-1].axvline(esik, color="gray", linestyle="--", linewidth=1)
    fig.tight_layout()
    fig.savefig(cikti, dpi=300)
    plt.close(fig)
    return cikti


if __name__ == "__main__":
    for d in (*GIRDILER, RISK):
        print(f"{d.ad:8s} kapsama min μ = {kapsama_kontrolu(d):.2f}")
    print("oran=35 ->", ORAN.bulaniklastir(35))
    print("yanit=20 ->", YANIT.bulaniklastir(20))
    print("risk 62 ->", aksiyon(62))
    print("Grafik:", ciz())
