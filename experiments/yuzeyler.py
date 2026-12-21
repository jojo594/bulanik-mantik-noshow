"""3B kontrol yüzeyleri: crisp vs Mamdani (centroid) vs Sugeno.

Her yüzeyde iki girdi taranır, diğer ikisi verideki medyan değerde sabit tutulur
(tipik müşteri). Sugeno katsayıları tohum 42 eğitim kümesinden.

Çıktı: figures/kontrol_yuzeyleri.png (3 girdi çifti × 3 yöntem),
       figures/yuzey_oran_yanit.png (raporun ana şekli: crisp vs Mamdani)
Çalıştırma: uv run python experiments/yuzeyler.py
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
from sklearn.model_selection import train_test_split  # noqa: E402

from src import baseline, hizli  # noqa: E402
from src.data_gen import SEED, uret  # noqa: E402
from src.sugeno import Sugeno, girdi_matrisi  # noqa: E402
from src.variables import GIRDILER  # noqa: E402

FIGURES = ROOT / "figures"
AD = {d.ad: d for d in GIRDILER}
SIRA = ["oran", "gun", "yanit", "ziyaret"]
CIFTLER = [("oran", "yanit"), ("gun", "ziyaret"), ("oran", "gun")]
N = 41


def izgara(xa, ya, sabit):
    dx, dy = AD[xa], AD[ya]
    xs = np.linspace(dx.evren[0], dx.evren[-1], N)
    ys = np.linspace(dy.evren[0], dy.evren[-1], N)
    XX, YY = np.meshgrid(xs, ys)
    girdi = {k: np.full(XX.size, v, float) for k, v in sabit.items()}
    girdi[xa], girdi[ya] = XX.ravel(), YY.ravel()
    return XX, YY, np.column_stack([girdi[k] for k in SIRA])


def eksen_adi(d):
    return f"{d.etiket} ({d.birim.split(',')[0]})"


def ciz(ax, XX, YY, Z, xa, ya, baslik):
    ax.plot_surface(XX, YY, Z, cmap="RdYlGn_r", vmin=0, vmax=100, linewidth=0, antialiased=True, alpha=0.95)
    ax.set_zlim(0, 100)
    ax.set_xlabel(eksen_adi(AD[xa]), fontsize=7, labelpad=2)
    ax.set_ylabel(eksen_adi(AD[ya]), fontsize=7, labelpad=2)
    ax.set_zlabel("Risk", fontsize=7, labelpad=0)
    ax.tick_params(labelsize=6, pad=0)
    ax.set_title(baslik, fontsize=9)
    ax.view_init(elev=28, azim=-135)


def main():
    df = uret()
    tr, _ = train_test_split(df, test_size=0.3, random_state=SEED, stratify=df.gelmedi)
    sug = Sugeno(ridge=5.0).fit(girdi_matrisi(tr), 100.0 * tr.gelmedi.to_numpy())
    sabit = {k: float(df[k].median()) for k in SIRA}
    print("Sabit (medyan):", sabit)

    yontemler = [
        ("Crisp (oran > %30)", lambda X: baseline.risk(X[:, 0])),
        ("Mamdani · centroid", lambda X: hizli.puanla(X)["centroid"]),
        ("Sugeno (1. derece)", lambda X: sug.predict(X)),
    ]

    fig = plt.figure(figsize=(11, 12.5))
    for i, (xa, ya) in enumerate(CIFTLER):
        XX, YY, X = izgara(xa, ya, sabit)
        for j, (ad, f) in enumerate(yontemler):
            ax = fig.add_subplot(3, 3, i * 3 + j + 1, projection="3d")
            ciz(ax, XX, YY, f(X).reshape(XX.shape), xa, ya, ad)
    diger = ", ".join(f"{k} = {str(round(v, 1)).replace('.', ',')}" for k, v in sabit.items())
    fig.suptitle(f"Kontrol yüzeyleri\nTaranmayan girdiler verinin medyanında: {diger}", fontsize=10)
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.04, top=0.92, wspace=0.12, hspace=0.32)
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES / "kontrol_yuzeyleri.png", dpi=300)
    plt.close(fig)

    # Raporun ana şekli
    XX, YY, X = izgara("oran", "yanit", sabit)
    fig = plt.figure(figsize=(10, 4.6))
    for j, (ad, f) in enumerate(yontemler[:2]):
        ax = fig.add_subplot(1, 2, j + 1, projection="3d")
        ciz(ax, XX, YY, f(X).reshape(XX.shape), "oran", "yanit", ad)
    fig.tight_layout()
    fig.savefig(FIGURES / "yuzey_oran_yanit.png", dpi=300)
    plt.close(fig)
    print("Yazıldı: figures/kontrol_yuzeyleri.png, figures/yuzey_oran_yanit.png")


if __name__ == "__main__":
    main()
