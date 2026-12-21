"""MATLAB portunun doğrulaması (MATLAB olmadan).

1. matlab/mamdani_olustur.m dosyasını ayrıştırır: üyelik parametreleri ve 25 kuralın matrisi
   src/variables.py ve src/rules.py ile birebir aynı mı?
2. MATLAB'ın evalfis hesabını taklit eder (201 noktada ayrık centroid / bisector / MOM)
   ve scikit-fuzzy sonucuyla farkı ölçer.
3. matlab/py_referans.csv (test kümesi puanları: py_* = scikit-fuzzy, mk_* = MATLAB kuralı)
   ve matlab/py_sugeno_katsayilar.csv yazar; MATLAB'daki adim5_dogrulama.m bunları okur.
4. matlab/noshow_mamdani.fis ve noshow_sugeno.fis dosyalarını yazar (Designer'da açmak için).

Çalıştırma: uv run python experiments/matlab_referans.py
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import hizli  # noqa: E402
from src.rules import KURALLAR  # noqa: E402
from src.sugeno import TEPE, _OLCEK, atesleme  # noqa: E402
from src.variables import GIRDILER, RISK  # noqa: E402

M = ROOT / "matlab"
RES = ROOT / "results"
Z = np.linspace(0, 100, 201)


def m_ayristir():
    s = (M / "mamdani_olustur.m").read_text()
    mf = re.findall(r"addMF\(fis, '(\w+)', '(\w+)',\s*\[([\d\s.]+)\],\s*'Name', '(\w+)'\)", s)
    blok = s.split("kurallar = [")[1].split("];")[0]
    satirlar = [list(map(int, l.split("%")[0].split())) for l in blok.splitlines()
                if l.strip() and not l.strip().startswith("%")]
    return mf, np.array(satirlar)


def kontrol_et(mf, R):
    hata = 0
    beklenen = [(d.ad, k.tip + "mf", tuple(float(v) for v in k.parametre), k.ad)
                for d in (*GIRDILER, RISK) for k in d.kumeler]
    bulunan = [(a, t, tuple(float(v) for v in p.split()), n) for a, t, p, n in mf]
    if beklenen != bulunan:
        hata += 1
        print("ÜYELİK UYUŞMAZLIĞI", set(beklenen) ^ set(bulunan))
    girdi_sira = [d.ad for d in GIRDILER]
    kume_no = {d.ad: {k.ad: i + 1 for i, k in enumerate(d.kumeler)} for d in GIRDILER}
    risk_no = {k.ad: i + 1 for i, k in enumerate(RISK.kumeler)}
    for kr, satir in zip(KURALLAR, R):
        bek = [kume_no[g][kr.kosul[g]] if g in kr.kosul else 0 for g in girdi_sira] + [risk_no[kr.sonuc], 1, 1]
        if list(satir) != bek:
            hata += 1
            print(f"R{kr.no} uyuşmuyor: .m {list(satir)} beklenen {bek}")
    print(f"mamdani_olustur.m: {len(bulunan)} üyelik fonksiyonu, {len(R)} kural, uyuşmazlık {hata}")
    return hata


def matlab_durulastir(Y):
    """MATLAB defuzz: ayrık örnekler üzerinde."""
    toplam = Y.sum(1)
    centroid = (Y * Z).sum(1) / toplam
    kum = np.cumsum(Y, 1)
    bisector = Z[(kum >= (toplam / 2)[:, None]).argmax(1)]
    tepe = np.isclose(Y, Y.max(1, keepdims=True), rtol=0, atol=1e-12)
    mom = (tepe * Z).sum(1) / tepe.sum(1)
    return {"centroid": centroid, "bisector": bisector, "mom": mom}


def matlab_birlesik(X):
    W = atesleme(X)
    mf = np.stack([k.uyelik(Z) for k in RISK.kumeler])
    hedef = [[k.ad for k in RISK.kumeler].index(kr.sonuc) for kr in KURALLAR]
    Y = np.zeros((len(X), len(Z)))
    for i, h in enumerate(hedef):
        Y = np.maximum(Y, np.minimum(W[:, i:i + 1], mf[h]))
    return Y


def sugeno_puan(X, K):
    W = atesleme(X)
    Wn = W / np.maximum(W.sum(1, keepdims=True), 1e-12)
    D = np.hstack([np.ones((len(X), 1)), X / _OLCEK])
    return np.clip((Wn * (D @ K.T)).sum(1), 0, 100)


def fis_yaz(dosya, sugeno, K=None):
    tip = "sugeno" if sugeno else "mamdani"
    L = [ "[System]", f"Name='noshow_{tip}'", f"Type='{tip}'", "Version=2.0", "NumInputs=4", "NumOutputs=1",
          f"NumRules={len(KURALLAR)}", "AndMethod='min'", "OrMethod='max'",
          f"ImpMethod='{'prod' if sugeno else 'min'}'", f"AggMethod='{'sum' if sugeno else 'max'}'",
          f"DefuzzMethod='{'wtaver' if sugeno else 'centroid'}'", ""]
    for i, d in enumerate(GIRDILER, 1):
        L += [f"[Input{i}]", f"Name='{d.ad}'", f"Range=[0 {d.evren[-1]:g}]", f"NumMFs={len(d.kumeler)}"]
        L += [f"MF{j}='{k.ad}':'{k.tip}mf',[{' '.join(f'{v:g}' for v in k.parametre)}]"
              for j, k in enumerate(d.kumeler, 1)]
        L.append("")
    L += ["[Output1]", "Name='risk'", "Range=[0 100]"]
    if sugeno:
        ham = np.column_stack([K[:, 1:] / _OLCEK, K[:, 0]])
        L.append(f"NumMFs={len(KURALLAR)}")
        L += [f"MF{r}='R{r}':'linear',[{' '.join(f'{v:.10g}' for v in ham[r - 1])}]" for r in range(1, len(KURALLAR) + 1)]
    else:
        L.append(f"NumMFs={len(RISK.kumeler)}")
        L += [f"MF{j}='{k.ad}':'{k.tip}mf',[{' '.join(f'{v:g}' for v in k.parametre)}]"
              for j, k in enumerate(RISK.kumeler, 1)]
    L += ["", "[Rules]"]
    _, R = m_ayristir()
    for r, satir in enumerate(R, 1):
        cikis = r if sugeno else satir[4]
        L.append(f"{' '.join(map(str, satir[:4]))}, {cikis} (1) : 1")
    (M / dosya).write_text("\n".join(L) + "\n")


def main():
    mf, R = m_ayristir()
    hata = kontrol_et(mf, R)

    te = pd.read_csv(RES / "test_puanlari.csv")
    X = te[["oran", "gun", "yanit", "ziyaret"]].to_numpy(float)
    K = pd.read_csv(RES / "sugeno_katsayilar.csv", index_col=0).to_numpy()
    py = hizli.puanla(X)
    mk = matlab_durulastir(matlab_birlesik(X))
    sug = sugeno_puan(X, K)
    out = pd.DataFrame({"randevu_id": te.randevu_id})
    out["py_crisp"] = out["mk_crisp"] = np.where(te.oran > 30, 100.0, 0.0)
    for y in ("centroid", "bisector", "mom"):
        out[f"py_{y}"], out[f"mk_{y}"] = py[y], mk[y]
        print(f"{y:9s} scikit-fuzzy vs MATLAB kuralı: en büyük fark {np.abs(py[y] - mk[y]).max():.3f}, "
              f"ortalama {np.abs(py[y] - mk[y]).mean():.3f}")
    out["py_sugeno"] = out["mk_sugeno"] = sug
    out.round(8).to_csv(M / "py_referans.csv", index=False)
    shutil.copy(RES / "sugeno_katsayilar.csv", M / "py_sugeno_katsayilar.csv")

    a = np.array([[35, 20, 20, 1]], float)
    ay = matlab_durulastir(matlab_birlesik(a))
    print("Ayşe (MATLAB kuralı):", {k: round(float(v[0]), 1) for k, v in ay.items()},
          "Sugeno", round(float(sugeno_puan(a, K)[0]), 1))

    # Python sonuçlarının ayrık (MATLAB) durulaştırmayla değişip değişmediği: AUC
    from sklearn.metrics import roc_auc_score
    for y in ("centroid", "bisector", "mom"):
        print(f"AUC {y}: scikit-fuzzy {roc_auc_score(te.gelmedi, py[y]):.4f}  MATLAB kuralı {roc_auc_score(te.gelmedi, mk[y]):.4f}")

    fis_yaz("noshow_mamdani.fis", sugeno=False)
    fis_yaz("noshow_sugeno.fis", sugeno=True, K=K)
    print("Yazıldı: py_referans.csv, py_sugeno_katsayilar.csv, noshow_mamdani.fis, noshow_sugeno.fis")
    return hata


if __name__ == "__main__":
    raise SystemExit(main())
