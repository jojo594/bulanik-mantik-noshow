"""Rapordaki adım adım örnek (Ayşe) için çıkış kümesi şekli.

Ayşe: oran %35, randevu 20 gün önceden, hatırlatmaya 20 saatte yanıt, 1 önceki ziyaret.
Çıktı: figures/ornek_ayse.png
Çalıştırma: uv run python experiments/ornek_sekil.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from src.mamdani import cikar  # noqa: E402
from src.variables import AKSIYONLAR, RISK  # noqa: E402

RENK = {"dusuk": "#2B9466", "orta": "#C99312", "yuksek": "#DD6A26", "cok_yuksek": "#C6353A"}


def main():
    s = cikar(oran=35, gun=20, yanit=20, ziyaret=1)
    kirpik = {}
    for k, w in s.atesleme:
        kirpik[k.sonuc] = max(kirpik.get(k.sonuc, 0), w)

    fig, ax = plt.subplots(figsize=(8, 3.6))
    for k in RISK.kumeler:
        mf = k.uyelik(RISK.evren)
        ax.plot(RISK.evren, mf, "--", color=RENK[k.ad], linewidth=1, alpha=0.8)
        h = kirpik.get(k.ad, 0)
        etiket = f"{k.etiket} (kırpma {h:.2f})".replace(".", ",") if h > 0 else f"{k.etiket} (ateşlenmedi)"
        ax.fill_between(RISK.evren, np.minimum(mf, h), color=RENK[k.ad], alpha=0.3, label=etiket)
    ax.plot(RISK.evren, s.birlesik, color="black", linewidth=2, label="birleşik küme")
    for ad, stil, dy in [("centroid", "-", 0), ("bisector", "--", 0.1), ("mom", ":", 0.2)]:
        x = s.puan[ad]
        ax.axvline(x, color="#2F4FD8", linestyle=stil, linewidth=1.4)
        ax.text(x + 0.8, 1.2 - dy, f"{ad} = {x:.1f}".replace(".", ","), fontsize=8, color="#2F4FD8",
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
    for e, _ in AKSIYONLAR[1:]:
        ax.axvline(e, ymax=0.06, color="gray", linewidth=2)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.32)
    ax.set_xlabel("Risk puanı (alttaki gri işaretler: sabit eşikler 30, 55, 75)")
    ax.set_ylabel("μ")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "ornek_ayse.png", dpi=300)
    plt.close(fig)
    print(s.puan)


if __name__ == "__main__":
    main()
