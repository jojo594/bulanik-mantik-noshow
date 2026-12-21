"""Duyarlılık analizi.

A. Tohum: veri 10 farklı tohumla üretilir; sonuç tek bir rastlantıya mı bağlı?
B. Kapora maliyeti 50-300 TL: sıralama varsayıma ne kadar bağlı?
C. Üyelik fonksiyonları: onaylı parametreler vs Ruspini bölüntüsü (0,5 kesişim).
D. Eşik ayarı: her yöntem için eşikler eğitim kümesinde ayarlanırsa ne olur?
   (Sugeno'nun ölçek sorunu bulgusunu sınar.)

Eşik ayarı yalnızca eğitim kümesinde, gerçekleşen etiketlerle yapılır; test kaybı
gizli olasılıkla hesaplanır (gerçek hayatta salonun elindeki bilgi = etiketler).

Çalıştırma: uv run python experiments/duyarlilik.py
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
import pandas as pd  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402

from src import baseline, hizli  # noqa: E402
from src.data_gen import SEED, uret  # noqa: E402
from src.degerlendirme import MALIYET, beklenen_kayip, esik_ayarla  # noqa: E402
from src.sugeno import Sugeno, girdi_matrisi  # noqa: E402
from src.variables import GIRDILER, RUSPINI_GIRDILER  # noqa: E402

RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
YONTEMLER = ["Crisp (oran > %30)", "Mamdani · centroid", "Mamdani · bisector", "Mamdani · MOM", "Sugeno (1. derece)"]


def bol(seed):
    df = uret(seed=seed)
    return train_test_split(df, test_size=0.3, random_state=seed, stratify=df.gelmedi)


def puanlar(tr, te, girdiler=GIRDILER):
    Xtr, Xte = girdi_matrisi(tr), girdi_matrisi(te)
    sug = Sugeno(ridge=5.0, girdiler=girdiler).fit(Xtr, 100.0 * tr.gelmedi.to_numpy())
    out = {}
    for ad, X, d in (("tr", Xtr, tr), ("te", Xte, te)):
        m = hizli.puanla(X, girdiler)
        out[ad] = {
            YONTEMLER[0]: baseline.risk(d.oran),
            YONTEMLER[1]: m["centroid"], YONTEMLER[2]: m["bisector"], YONTEMLER[3]: m["mom"],
            YONTEMLER[4]: sug.predict(X),
        }
    return out


def degerlendir(tr, te, P, maliyet=MALIYET, ayarla=True):
    ref = beklenen_kayip(np.zeros(len(te)), te.gercek_olasilik, te.ucret, maliyet=maliyet)
    satirlar = []
    for y in YONTEMLER:
        s_tr, s_te = P["tr"][y], P["te"][y]
        k = beklenen_kayip(s_te, te.gercek_olasilik, te.ucret, maliyet=maliyet)
        satir = {"Yöntem": y, "AUC": roc_auc_score(te.gelmedi, s_te),
                 "Tasarruf (%)": 100 * (ref - k) / ref}
        if ayarla:
            esik = esik_ayarla(s_tr, tr.gelmedi, tr.ucret, maliyet=maliyet)
            ka = beklenen_kayip(s_te, te.gercek_olasilik, te.ucret, esik=esik, maliyet=maliyet)
            satir["Tasarruf, ayarlı eşik (%)"] = 100 * (ref - ka) / ref
            satir["Ayarlı eşikler"] = "/".join(f"{t:g}" for t in esik)
        satirlar.append(satir)
    return pd.DataFrame(satirlar)


def a_tohum():
    tablolar = []
    for s in range(10):
        tr, te = bol(s)
        t = degerlendir(tr, te, puanlar(tr, te))
        t["tohum"] = s
        tablolar.append(t)
        print(f"  tohum {s} bitti")
    hepsi = pd.concat(tablolar)
    hepsi.to_csv(RESULTS / "duyarlilik_tohum_ham.csv", index=False)
    ozet = hepsi.groupby("Yöntem", sort=False)[["AUC", "Tasarruf (%)", "Tasarruf, ayarlı eşik (%)"]].agg(["mean", "std"])
    ozet.columns = [f"{a} {'ort' if b == 'mean' else 'ss'}" for a, b in ozet.columns]
    ozet = ozet.round(3)
    ozet.to_csv(RESULTS / "duyarlilik_tohum.csv")
    return ozet


def b_kapora(tr, te, P):
    satirlar = []
    for kap in range(50, 301, 25):
        m = MALIYET.copy()
        m[3] = kap
        t = degerlendir(tr, te, P, maliyet=m, ayarla=False)
        for r in t.itertuples():
            satirlar.append({"Kapora maliyeti (TL)": kap, "Yöntem": r.Yöntem, "Tasarruf (%)": r._3})
        ref = beklenen_kayip(np.zeros(len(te)), te.gercek_olasilik, te.ucret, maliyet=m)
        hk = beklenen_kayip(np.full(len(te), 100.0), te.gercek_olasilik, te.ucret, maliyet=m)
        satirlar.append({"Kapora maliyeti (TL)": kap, "Yöntem": "Herkese kapora", "Tasarruf (%)": 100 * (ref - hk) / ref})
    df = pd.DataFrame(satirlar).round(2)
    df.to_csv(RESULTS / "duyarlilik_kapora.csv", index=False)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    for y in [*YONTEMLER, "Herkese kapora"]:
        d = df[df.Yöntem == y]
        stil = dict(linewidth=2.2) if y in ("Mamdani · centroid", YONTEMLER[0]) else dict(linewidth=1.2)
        if y == "Herkese kapora":
            stil = dict(linewidth=1.2, linestyle="--", color="gray")
        ax.plot(d["Kapora maliyeti (TL)"], d["Tasarruf (%)"], marker="o", markersize=3, label=y, **stil)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(150, color="gray", linestyle=":", linewidth=1)
    ax.text(152, ax.get_ylim()[1] * 0.92, "varsayılan 150 TL", fontsize=8, color="gray")
    ax.set_ylim(max(ax.get_ylim()[0], -30), ax.get_ylim()[1])
    ax.set_xlabel("Kaporanın randevu başına maliyeti (TL)")
    ax.set_ylabel("Kayıptaki azalma (%)")
    ax.set_title("Kapora maliyeti değişince yöntemlerin tasarrufu", loc="left")
    ax.legend(fontsize=8, frameon=False)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIGURES / "duyarlilik_kapora.png", dpi=300)
    plt.close(fig)
    return df


def c_mf(tr, te, P):
    t1 = degerlendir(tr, te, P)
    t1.insert(0, "Üyelik", "Onaylı (kesişim 0,17-0,33)")
    t2 = degerlendir(tr, te, puanlar(tr, te, RUSPINI_GIRDILER))
    t2.insert(0, "Üyelik", "Ruspini (kesişim 0,5)")
    df = pd.concat([t1, t2]).round(3)
    df.to_csv(RESULTS / "duyarlilik_uyelik.csv", index=False)
    return df


def d_esik_grafik(t):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    y = np.arange(len(t))
    ax.barh(y - 0.18, t["Tasarruf (%)"], height=0.34, label="Sabit eşik (30/55/75)", color="#9aa5b1")
    ax.barh(y + 0.18, t["Tasarruf, ayarlı eşik (%)"], height=0.34, label="Eğitimde ayarlı eşik", color="#2f4fd8")
    ax.set_yticks(y, t["Yöntem"])
    ax.invert_yaxis()
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlabel("Kayıptaki azalma (%), test kümesi")
    ax.set_title("Eşikler yönteme göre ayarlanınca", loc="left")
    ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    ax.grid(alpha=0.25, axis="x")
    fig.tight_layout()
    fig.savefig(FIGURES / "esik_ayari.png", dpi=300)
    plt.close(fig)


def main():
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    tr, te = bol(SEED)
    P = puanlar(tr, te)

    print("D. Eşik ayarı (tohum 42)")
    d = degerlendir(tr, te, P).round(3)
    d.to_csv(RESULTS / "esik_ayari.csv", index=False)
    d_esik_grafik(d)
    print(d.to_string(index=False))

    print("\nB. Kapora maliyeti")
    b = b_kapora(tr, te, P)
    print(b.pivot(index="Kapora maliyeti (TL)", columns="Yöntem", values="Tasarruf (%)").round(1).to_string())

    print("\nC. Üyelik fonksiyonları")
    print(c_mf(tr, te, P).to_string(index=False))

    print("\nA. 10 tohum")
    print(a_tohum().to_string())


if __name__ == "__main__":
    main()
