# Randevu No-Show Risk Motoru (Bulanık Mantık)

Kuaför ve güzellik salonu randevularının gelmeme (no-show) riskini 0-100 arası puanlayan bulanık çıkarım sistemi.
Puan dört aksiyondan birine çevrilir: tek hatırlatma, çift hatırlatma, telefonla teyit, kapora.

[![Open in MATLAB Online](https://www.mathworks.com/images/responsive/global/open-in-matlab-online.svg)](https://matlab.mathworks.com/open/github/v1?repo=jojo594/bulanik-mantik-noshow&file=matlab/calistir_hepsi.m)

- 4 girdi (geçmiş gelmeme oranı, kaç gün önceden alındı, hatırlatma yanıt süresi, önceki ziyaret), her biri 3 küme
- 25 kural, Mamdani (centroid / bisector / MOM) ve birinci derece Sugeno
- 5.000 randevuluk sentetik veride crisp kural (oran > %30) ile karşılaştırma

## MATLAB

Fuzzy Logic Toolbox gerekir. `matlab/` klasöründe:

```matlab
calistir_hepsi
```

Adımlar, ekran görüntüleri ve beklenen sonuçlar: [matlab/README_MATLAB.md](matlab/README_MATLAB.md)

Kısa deneme:

```matlab
fis = mamdani_olustur();
evalfis(fis, [35 20 20 1], evalfisOptions('NumSamplePoints', 201))   % 59,2 -> telefonla teyit
```

## Python (referans sürüm)

```bash
uv run python experiments/run_all.py            # karşılaştırma
uv run python experiments/matlab_referans.py    # MATLAB doğrulama referansı
uv run streamlit run demo/app.py                # interaktif demo
```

## Sonuçlar (test kümesi, n = 1.500)

| Yöntem | AUC | Tasarruf, sabit eşik | Tasarruf, ayarlı eşik |
|---|---|---|---|
| Crisp (oran > %30) | 0,563 | %1,7 | %14,5 |
| Mamdani centroid | 0,761 | %14,5 | %23,5 |
| Sugeno | 0,772 | %11,6 | %24,0 |

Gazi Üniversitesi, BMT 412 Bulanık Mantık, 2026-2027 Güz dönem projesi.
