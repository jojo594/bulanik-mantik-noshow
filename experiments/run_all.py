"""Ana karşılaştırma: crisp vs Mamdani (3 durulaştırma) vs Sugeno, iki eşik türüyle.

Eşik türleri (ikisi de raporlanır, biri seçilmez):
  - Sabit: onaylı 30/55/75 (elle seçildi)
  - Ayarlı: eğitim kümesinde beklenen kaybı en aza indiren üç eşik (ızgara araması)

Temel çizgiler: herkese tek hatırlatma (referans), herkese çift, herkese telefon,
herkese kapora ve kâhin (gerçek olasılığı bilen, her randevuya en ucuz aksiyon: tavan).

Çıktılar:
  results/karsilastirma.csv    AUC, Brier, kayıp ve tasarruf (sabit + ayarlı eşik)
  results/esikler.json         her yöntemin ayarlı eşikleri (demo ve web görseli okur)
  results/test_puanlari.csv    test kümesindeki her randevu için tüm puanlar
  results/sugeno_katsayilar.csv
  figures/roc.png

Çalıştırma: uv run python experiments/run_all.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import brier_score_loss, roc_auc_score, roc_curve  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402

from src import baseline, hizli  # noqa: E402
from src.data_gen import SEED, uret  # noqa: E402
from src.degerlendirme import (  # noqa: E402
    VARSAYILAN_ESIK, aksiyon_kayip_tablosu, beklenen_kayip, esik_ayarla,
)
from src.rules import KURALLAR  # noqa: E402
from src.sugeno import Sugeno, girdi_matrisi  # noqa: E402

RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"


def kalibre_brier(tr_puan, y_tr, te_puan, y_te) -> float:
    lr = LogisticRegression().fit(tr_puan.reshape(-1, 1), y_tr)
    return brier_score_loss(y_te, lr.predict_proba(te_puan.reshape(-1, 1))[:, 1])


def main():
    df = uret()
    RESULTS.mkdir(exist_ok=True)
    df.to_csv(RESULTS / "randevular.csv", index=False)
    tr, te = train_test_split(df, test_size=0.3, random_state=SEED, stratify=df.gelmedi)
    Xtr, Xte = girdi_matrisi(tr), girdi_matrisi(te)
    y_tr, y_te = tr.gelmedi.to_numpy(), te.gelmedi.to_numpy()
    p_te, u_te = te.gercek_olasilik.to_numpy(), te.ucret.to_numpy()

    sug = Sugeno(ridge=5.0).fit(Xtr, 100.0 * y_tr)
    pd.DataFrame(
        sug.katsayi, columns=["a0", "a_oran", "a_gun", "a_yanit", "a_ziyaret"],
        index=[f"R{k.no}" for k in KURALLAR],
    ).round(5).to_csv(RESULTS / "sugeno_katsayilar.csv")

    def puanlar(d, X):
        m = hizli.puanla(X)
        return {
            "Crisp (oran > %30)": baseline.risk(d.oran),
            "Mamdani · centroid": m["centroid"],
            "Mamdani · bisector": m["bisector"],
            "Mamdani · MOM": m["mom"],
            "Sugeno (1. derece)": sug.predict(X),
        }

    P_tr, P_te = puanlar(tr, Xtr), puanlar(te, Xte)
    ref = beklenen_kayip(np.zeros(len(te)), p_te, u_te)
    tasarruf = lambda k: 100 * (ref - k) / ref  # noqa: E731

    satirlar = []
    for ad, sabit_puan in [("Herkese tek hatırlatma", 0), ("Herkese çift hatırlatma", 40),
                           ("Herkese telefon", 60), ("Herkese kapora", 100)]:
        k = beklenen_kayip(np.full(len(te), float(sabit_puan)), p_te, u_te)
        satirlar.append({"Yöntem": ad, "Tür": "tek tip politika", "Kayıp, sabit eşik (TL)": k,
                         "Tasarruf, sabit eşik (%)": tasarruf(k)})
    kahin = aksiyon_kayip_tablosu(p_te, u_te).min(1).sum()
    satirlar.append({"Yöntem": "Kâhin (gerçek olasılığı bilir)", "Tür": "tavan",
                     "Kayıp, sabit eşik (TL)": kahin, "Tasarruf, sabit eşik (%)": tasarruf(kahin)})

    esikler = {"sabit": list(VARSAYILAN_ESIK)}
    for ad in P_te:
        esik = esik_ayarla(P_tr[ad], y_tr, tr.ucret)
        esikler[ad] = list(esik)
        k_sabit = beklenen_kayip(P_te[ad], p_te, u_te)
        k_ayarli = beklenen_kayip(P_te[ad], p_te, u_te, esik=esik)
        satirlar.append({
            "Yöntem": ad, "Tür": "puanlayıcı",
            "AUC": roc_auc_score(y_te, P_te[ad]),
            "Brier (kalibre)": kalibre_brier(P_tr[ad], y_tr, P_te[ad], y_te),
            "Kayıp, sabit eşik (TL)": k_sabit, "Tasarruf, sabit eşik (%)": tasarruf(k_sabit),
            "Ayarlı eşikler": "/".join(f"{t:g}" for t in esik),
            "Kayıp, ayarlı eşik (TL)": k_ayarli, "Tasarruf, ayarlı eşik (%)": tasarruf(k_ayarli),
        })

    sonuc = pd.DataFrame(satirlar).round({
        "AUC": 3, "Brier (kalibre)": 4, "Kayıp, sabit eşik (TL)": 0, "Tasarruf, sabit eşik (%)": 1,
        "Kayıp, ayarlı eşik (TL)": 0, "Tasarruf, ayarlı eşik (%)": 1})
    sonuc.to_csv(RESULTS / "karsilastirma.csv", index=False)
    (RESULTS / "esikler.json").write_text(json.dumps(esikler, ensure_ascii=False, indent=2))

    out = te[["randevu_id", "hizmet", "ucret", "oran", "gun", "yanit", "ziyaret",
              "gercek_olasilik", "gelmedi"]].copy()
    for ad, s in P_te.items():
        out[ad] = np.round(s, 1)
    out.to_csv(RESULTS / "test_puanlari.csv", index=False)

    fig, ax = plt.subplots(figsize=(6, 5.5))
    for ad, s in P_te.items():
        fpr, tpr, _ = roc_curve(y_te, s)
        ax.plot(fpr, tpr, label=f"{ad} (AUC {roc_auc_score(y_te, s):.3f})",
                linewidth=2 if "centroid" in ad or "Crisp" in ad else 1.2)
    ax.plot([0, 1], [0, 1], color="gray", linestyle=":", linewidth=1)
    ax.set_xlabel("Yanlış alarm oranı")
    ax.set_ylabel("Yakalanan gelmeme oranı")
    ax.set_title("ROC eğrileri, test kümesi (n = %d)" % len(te), loc="left")
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES / "roc.png", dpi=300)
    plt.close(fig)

    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(sonuc.drop(columns=["Tür"]).to_string(index=False))
    print(f"\nTest n={len(te)}, gelmeme={y_te.mean():.3f}, referans kayıp={ref:,.0f} TL")


if __name__ == "__main__":
    main()
