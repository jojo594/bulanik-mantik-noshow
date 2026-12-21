"""Sentetik randevu verisi.

Salon CRM şemasına benzer: müşteri, hizmet, ücret, randevunun kaç gün önceden
alındığı, hatırlatmaya yanıt süresi, müşterinin geçmişi.

Gelme/gelmeme etiketi GİZLİ bir olasılık modelinden çekilir. Bu model kural
tabanından bağımsız yazıldı (kuralları kopyalamıyor): her müşterinin gözlenmeyen
bir "güvenilmezlik" eğilimi (z) var; z hem geçmişi, hem yanıt davranışını, hem de
bu randevuya gelmeme ihtimalini etkiler. Bulanık sistem z'yi göremez, yalnızca
gözlenen 4 girdiyi görür. Bu, gerçek hayattaki durumun aynısı.

Çalıştırma: uv run python -m src.data_gen  -> results/randevular.csv
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

HIZMETLER = (  # ad, ücret TL, olasılık
    ("Fön", 300, 0.22),
    ("Saç kesimi", 450, 0.25),
    ("Manikür", 400, 0.15),
    ("Kaş-kirpik", 350, 0.12),
    ("Cilt bakımı", 900, 0.10),
    ("Boya", 1500, 0.10),
    ("Keratin", 2500, 0.06),
)


def _sigmoid(x):
    return 1 / (1 + np.exp(-x))


def gizli_olasilik(z, gun, yanit, gecmis_randevu, ziyaret):
    """Gerçek gelmeme olasılığı. Modelin 'doğası'; sistemler bunu görmez."""
    yanitsiz = (yanit >= 48).astype(float)
    gec_yanit = ((yanit > 8) & (yanit < 48)).astype(float)
    logit = (
        -2.4
        + 0.95 * z
        + 0.9 * (1 - np.exp(-gun / 7))  # uzak tarih: etki doyuma ulaşır
        + 1.3 * yanitsiz
        + 0.45 * gec_yanit
        + 0.35 * (gecmis_randevu == 0)  # tanınmayan müşteri
        - 0.5 * (ziyaret >= 10)  # alışkanlık
        + 0.6 * yanitsiz * (gun > 10)  # etkileşim: uzak + sessiz
    )
    return _sigmoid(logit)


def uret(n: int = 5000, seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    z = rng.normal(0, 1, n)

    # Geçmiş: %22 yeni müşteri, diğerleri negatif binom
    yeni = rng.random(n) < 0.22
    gecmis_randevu = np.where(yeni, 0, 1 + rng.negative_binomial(2, 0.25, n))
    gecmis_randevu = np.minimum(gecmis_randevu, 30)
    p_gecmis = _sigmoid(-1.9 + 1.0 * z)
    gelmedigi = rng.binomial(gecmis_randevu, p_gecmis)
    ziyaret = np.minimum(gecmis_randevu - gelmedigi, 20)
    oran = np.where(gecmis_randevu > 0, 100 * gelmedigi / np.maximum(gecmis_randevu, 1), 0.0)

    # Randevu kaç gün önceden: %40 son dakika (0-3), kalanı üstel
    kisa = rng.random(n) < 0.40
    gun = np.where(kisa, rng.integers(0, 4, n), np.round(rng.exponential(9, n)))
    gun = np.clip(gun, 0, 30)

    # Hatırlatma yanıtı: eğilimli müşteri daha sık sessiz, daha geç
    sessiz = rng.random(n) < _sigmoid(-1.6 + 0.8 * z + 0.04 * gun)
    sure = rng.exponential(3.0 * np.exp(0.45 * z), n)
    yanit = np.where(sessiz, 48.0, np.clip(np.round(sure, 1), 0, 47.9))

    adlar, ucretler, olas = zip(*HIZMETLER)
    idx = rng.choice(len(HIZMETLER), n, p=np.array(olas) / sum(olas))

    p = gizli_olasilik(z, gun, yanit, gecmis_randevu, ziyaret)
    gelmedi = (rng.random(n) < p).astype(int)

    return pd.DataFrame(
        {
            "randevu_id": np.arange(1, n + 1),
            "hizmet": np.array(adlar)[idx],
            "ucret": np.array(ucretler)[idx],
            "oran": np.round(oran, 1),
            "gun": gun.astype(int),
            "yanit": yanit,
            "ziyaret": ziyaret.astype(int),
            "gecmis_randevu": gecmis_randevu.astype(int),
            "gercek_olasilik": np.round(p, 4),
            "gelmedi": gelmedi,
        }
    )


if __name__ == "__main__":
    df = uret()
    RESULTS.mkdir(exist_ok=True)
    df.to_csv(RESULTS / "randevular.csv", index=False)
    print(df.describe().round(2).T)
    print("Gelmeme oranı:", df.gelmedi.mean().round(3))
