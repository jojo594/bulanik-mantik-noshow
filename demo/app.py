"""İnteraktif demo: projenin Python motorunu doğrudan çalıştırır.

Çalıştırma: uv run streamlit run demo/app.py
Önce bir kez: uv run python experiments/run_all.py  (esikler.json, test puanları)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402

from src import baseline, hizli, mamdani  # noqa: E402
from src.data_gen import SEED, uret  # noqa: E402
from src.degerlendirme import VARSAYILAN_ESIK, aksiyon_indeksi, aksiyon_kayip_tablosu  # noqa: E402
from src.sugeno import Sugeno, girdi_matrisi  # noqa: E402
from src.variables import AKSIYONLAR, GIRDILER, RISK  # noqa: E402

RESULTS = ROOT / "results"
YONTEM = {"centroid": "Mamdani · centroid", "bisector": "Mamdani · bisector",
          "mom": "Mamdani · MOM", "sugeno": "Sugeno (1. derece)"}
RENK = {"dusuk": "#2B9466", "orta": "#C99312", "yuksek": "#DD6A26", "cok_yuksek": "#C6353A"}
AKSIYON_RENK = ["#2B9466", "#C99312", "#DD6A26", "#C6353A"]

st.set_page_config(page_title="No-Show Risk Motoru", layout="wide")


@st.cache_resource
def model():
    df = uret()
    tr, te = train_test_split(df, test_size=0.3, random_state=SEED, stratify=df.gelmedi)
    sug = Sugeno(ridge=5.0).fit(girdi_matrisi(tr), 100.0 * tr.gelmedi.to_numpy())
    yol = RESULTS / "esikler.json"
    esik = json.loads(yol.read_text()) if yol.exists() else None
    return sug, te.reset_index(drop=True), esik


sug, test, ESIK = model()
if ESIK is None:
    st.error("results/esikler.json yok. Önce şunu çalıştır: uv run python experiments/run_all.py")
    st.stop()


def esik(tur, yontem_anahtari):
    return tuple(VARSAYILAN_ESIK) if tur == "sabit" else tuple(ESIK[YONTEM.get(yontem_anahtari, yontem_anahtari)])


def aksiyon(puan, tur, y):
    return AKSIYONLAR[int(aksiyon_indeksi([puan], esik(tur, y))[0])][1]


def fmt(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


# ---------------- kenar çubuğu ----------------
st.sidebar.title("Randevu")
kaynak = st.sidebar.radio("Girdi", ["Elle gir", "Test kümesinden seç"], horizontal=True)
if kaynak == "Test kümesinden seç":
    i = st.sidebar.number_input("Test randevusu (0-1499)", 0, len(test) - 1, 7)
    satir = test.iloc[int(i)]
    girdi = {d.ad: float(satir[d.ad]) for d in GIRDILER}
    st.sidebar.caption(f"{satir.hizmet}, {int(satir.ucret)} TL")
    for d in GIRDILER:
        st.sidebar.metric(d.etiket, fmt(girdi[d.ad], 1))
else:
    satir = None
    girdi = {
        "oran": st.sidebar.slider("Geçmiş gelmeme oranı (%)", 0, 100, 35),
        "gun": st.sidebar.slider("Kaç gün önceden alındı", 0, 30, 20),
        "yanit": st.sidebar.slider("Hatırlatma yanıt süresi (saat, 48 = yok)", 0.0, 48.0, 20.0, 0.5),
        "ziyaret": st.sidebar.slider("Önceki ziyaret sayısı", 0, 20, 1),
    }
yontem = st.sidebar.selectbox("Yöntem", list(YONTEM), format_func=YONTEM.get)

# ---------------- hesap ----------------
s = mamdani.cikar(**girdi)
puan = dict(s.puan)
puan["sugeno"] = float(sug.predict(np.array([[girdi[d.ad] for d in GIRDILER]]))[0])
crisp = float(baseline.risk([girdi["oran"]])[0])

st.title("No-Show Risk Motoru")
st.caption("Bulanık Mantık dönem projesi · Mamdani + Sugeno · sabit ve ayarlı eşik yan yana")

c1, c2, c3, c4 = st.columns([1, 1.3, 1.3, 1.3])
KISA = {"centroid": "centroid", "bisector": "bisector", "mom": "MOM", "sugeno": "Sugeno"}
c1.metric(f"Risk puanı · {KISA[yontem]}", fmt(puan[yontem], 0))
c2.metric("Sabit eşik (30/55/75)", aksiyon(puan[yontem], "sabit", yontem))
ta = esik("ayarli", yontem)
c3.metric(f"Ayarlı eşik ({'/'.join(f'{t:g}'.replace('.', ',') for t in ta)})", aksiyon(puan[yontem], "ayarli", yontem))
c4.metric("Crisp kural (oran > %30)",
          f"{'Riskli' if crisp else 'Güvenli'}",
          f"sabit: {aksiyon(crisp, 'sabit', 'Crisp (oran > %30)')} · ayarlı: {aksiyon(crisp, 'ayarli', 'Crisp (oran > %30)')}",
          delta_color="off")

if satir is not None:
    p = float(satir.gercek_olasilik)
    tablo = aksiyon_kayip_tablosu([p], [satir.ucret])[0]
    en_iyi = AKSIYONLAR[int(tablo.argmin())][1]
    st.info(
        f"**Gerçekte:** gizli modele göre gelmeme olasılığı %{fmt(100 * p, 0)}; "
        f"randevu {'**gelinmedi**' if satir.gelmedi else '**gelindi**'}. "
        f"Kâhinin seçeceği aksiyon: **{en_iyi}**. "
        f"Beklenen kayıp (TL): " + " · ".join(f"{a} {fmt(k, 0)}" for (_, a), k in zip(AKSIYONLAR, tablo))
    )

sekme = st.tabs(["1 · Bulanıklaştırma", "2 · Kurallar", "3 · Çıkış ve durulaştırma",
                 "4 · Kontrol yüzeyi", "5 · Sonuçlar"])

# 1 Bulanıklaştırma
with sekme[0]:
    fig, eks = plt.subplots(1, 4, figsize=(15, 2.8))
    for ax, d in zip(eks, GIRDILER):
        for k in d.kumeler:
            m = s.bulanik[d.ad][k.ad]
            ax.plot(d.evren, k.uyelik(d.evren), linewidth=2.2 if m > 0 else 1, alpha=1 if m > 0 else 0.45,
                    label=f"{k.etiket} {fmt(m, 2)}")
            if m > 0:
                ax.plot([girdi[d.ad]], [m], "o", color="black", markersize=4)
        ax.axvline(girdi[d.ad], color="black", linewidth=1.2)
        ax.set_title(d.etiket, fontsize=10, loc="left")
        ax.set_ylim(0, 1.15)
        ax.legend(fontsize=8, frameon=False, loc="upper right")
        ax.grid(alpha=0.2)
    fig.tight_layout()
    st.pyplot(fig)
    st.caption("Dikey çizgi girdinin değeri. Her kümeye üyelik derecesi efsanede.")

# 2 Kurallar
with sekme[1]:
    kur = pd.DataFrame([{"Kural": f"R{k.no}", "Eğer → ise": k.metin(), "Güç": w, "Açıklama": k.aciklama}
                        for k, w in s.atesleme])
    sadece = st.toggle("Yalnız ateşlenenler", value=True)
    if sadece:
        kur = kur[kur.Güç > 0].sort_values("Güç", ascending=False)
    st.dataframe(kur, hide_index=True, width="stretch",
                 column_config={"Güç": st.column_config.ProgressColumn("Güç", min_value=0, max_value=1, format="%.2f")})
    st.caption(f"{sum(w > 0 for _, w in s.atesleme)} / 25 kural ateşlendi. Güç = koşullardaki üyeliklerin en küçüğü (VE = min).")

# 3 Çıkış
with sekme[2]:
    fig, ax = plt.subplots(figsize=(11, 3.6))
    kirpik = {}
    for k, w in s.atesleme:
        kirpik[k.sonuc] = max(kirpik.get(k.sonuc, 0), w)
    for k in RISK.kumeler:
        mf = k.uyelik(RISK.evren)
        ax.plot(RISK.evren, mf, "--", color=RENK[k.ad], linewidth=1, alpha=0.7)
        h = kirpik.get(k.ad, 0)
        if h > 0:
            ax.fill_between(RISK.evren, np.minimum(mf, h), color=RENK[k.ad], alpha=0.28, label=f"{k.etiket} (kırpma {fmt(h, 2)})")
    ax.plot(RISK.evren, s.birlesik, color="black", linewidth=2.2, label="birleşik küme")
    for ad, stil in [("centroid", "-"), ("bisector", "--"), ("mom", ":")]:
        ax.axvline(s.puan[ad], color="#2F4FD8" if ad == yontem else "gray", linestyle=stil, linewidth=1.6)
        ax.text(s.puan[ad] + 0.8, 1.02, f"{ad} {fmt(s.puan[ad])}", fontsize=8, rotation=90, va="bottom")
    for i, (a, b) in enumerate(zip([0, *esik('sabit', yontem)], [*esik('sabit', yontem), 100])):
        ax.axvspan(a, b, ymin=0, ymax=0.04, color=AKSIYON_RENK[i], alpha=0.6)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.3)
    ax.set_xlabel("Risk puanı (alt şerit: sabit eşik bantları)")
    ax.legend(fontsize=8, frameon=False, loc="upper left", ncol=3)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    st.pyplot(fig)
    st.dataframe(pd.DataFrame([{
        "Yöntem": YONTEM[y], "Puan": round(puan[y], 1),
        "Sabit eşik": aksiyon(puan[y], "sabit", y), "Ayarlı eşik": aksiyon(puan[y], "ayarli", y),
    } for y in YONTEM]), hide_index=True, width="stretch")

# 4 Kontrol yüzeyi
with sekme[3]:
    ad = {d.ad: d for d in GIRDILER}
    sec = st.selectbox("Dikey eksen", ["yanit", "gun", "ziyaret"], format_func=lambda k: ad[k].etiket)
    N = 41
    xs = np.linspace(0, 100, N)
    ys = np.linspace(ad[sec].evren[0], ad[sec].evren[-1], N)
    XX, YY = np.meshgrid(xs, ys)
    g = {k: np.full(XX.size, girdi[k]) for k in ad}
    g["oran"], g[sec] = XX.ravel(), YY.ravel()
    X = np.column_stack([g[d.ad] for d in GIRDILER])
    zf = (sug.predict(X) if yontem == "sugeno" else hizli.puanla(X)[yontem]).reshape(XX.shape)
    zc = baseline.risk(XX)
    fig = plt.figure(figsize=(12, 4.8))
    for j, (Z, bas) in enumerate([(zc, "Crisp (oran > %30)"), (zf, YONTEM[yontem])]):
        a = fig.add_subplot(1, 2, j + 1, projection="3d")
        a.plot_surface(XX, YY, Z, cmap="RdYlGn_r", vmin=0, vmax=100, linewidth=0)
        a.scatter([girdi["oran"]], [girdi[sec]], [crisp if j == 0 else puan[yontem]], color="black", s=30)
        a.set_zlim(0, 100)
        a.set_xlabel("Gelmeme oranı (%)", fontsize=8)
        a.set_ylabel(ad[sec].etiket, fontsize=8)
        a.set_title(bas, fontsize=10)
        a.view_init(elev=28, azim=-135)
    fig.tight_layout()
    st.pyplot(fig)
    st.caption("Diğer iki girdi şu anki değerlerde sabit. Siyah nokta bu randevu.")

# 5 Sonuçlar
with sekme[4]:
    yol = RESULTS / "karsilastirma.csv"
    if yol.exists():
        st.subheader("Test kümesi, 1.500 randevu")
        st.dataframe(pd.read_csv(yol).drop(columns=["Tür"]), hide_index=True, width="stretch")
    yol = RESULTS / "duyarlilik_tohum.csv"
    if yol.exists():
        st.subheader("10 tohum: ortalama ve standart sapma")
        st.dataframe(pd.read_csv(yol), hide_index=True, width="stretch")
    for f, bas in [("esik_ayari.png", "Sabit ve ayarlı eşik"), ("duyarlilik_kapora.png", "Kapora maliyeti duyarlılığı")]:
        p = ROOT / "figures" / f
        if p.exists():
            st.image(str(p), caption=bas)
