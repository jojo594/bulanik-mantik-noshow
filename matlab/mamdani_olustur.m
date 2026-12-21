function fis = mamdani_olustur(durulastirma)
% MAMDANI_OLUSTUR  Randevu no-show risk motorunu (Mamdani FIS) kurar.
%   fis = mamdani_olustur()            -> centroid durulastirma
%   fis = mamdani_olustur('bisector')  -> 'centroid' | 'bisector' | 'mom'
%
% 4 girdi x 3 kume, 1 cikis x 4 kume, 25 kural.
% VE = min, implikasyon = min, agregasyon = max.
% Parametreler Python surumuyle (src/variables.py, src/rules.py) birebir ayni.

if nargin < 1
    durulastirma = 'centroid';
end

fis = mamfis('Name', 'noshow_mamdani', ...
    'AndMethod', 'min', 'OrMethod', 'max', ...
    'ImplicationMethod', 'min', 'AggregationMethod', 'max', ...
    'DefuzzificationMethod', durulastirma);

% ---------------- Girdi 1: gecmis gelmeme orani (%)
fis = addInput(fis, [0 100], 'Name', 'oran');
fis = addMF(fis, 'oran', 'trapmf', [0 0 10 25],    'Name', 'dusuk');
fis = addMF(fis, 'oran', 'trimf',  [15 35 55],     'Name', 'orta');
fis = addMF(fis, 'oran', 'trapmf', [45 65 100 100], 'Name', 'yuksek');

% ---------------- Girdi 2: randevu kac gun once alindi (gun)
fis = addInput(fis, [0 30], 'Name', 'gun');
fis = addMF(fis, 'gun', 'trapmf', [0 0 2 5],      'Name', 'kisa');
fis = addMF(fis, 'gun', 'trimf',  [3 8 14],       'Name', 'orta');
fis = addMF(fis, 'gun', 'trapmf', [10 18 30 30],  'Name', 'uzun');

% ---------------- Girdi 3: hatirlatmaya yanit suresi (saat, 48 = yanit yok)
fis = addInput(fis, [0 48], 'Name', 'yanit');
fis = addMF(fis, 'yanit', 'trapmf', [0 0 2 6],      'Name', 'hizli');
fis = addMF(fis, 'yanit', 'trimf',  [4 12 24],      'Name', 'gec');
fis = addMF(fis, 'yanit', 'trapmf', [18 36 48 48],  'Name', 'yok');

% ---------------- Girdi 4: onceki ziyaret sayisi
fis = addInput(fis, [0 20], 'Name', 'ziyaret');
fis = addMF(fis, 'ziyaret', 'trapmf', [0 0 1 3],     'Name', 'yeni');
fis = addMF(fis, 'ziyaret', 'trimf',  [2 6 10],      'Name', 'duzenli');
fis = addMF(fis, 'ziyaret', 'trapmf', [8 12 20 20],  'Name', 'sadik');

% ---------------- Cikis: no-show riski (0-100 puan)
fis = addOutput(fis, [0 100], 'Name', 'risk');
fis = addMF(fis, 'risk', 'trapmf', [0 0 15 30],     'Name', 'dusuk');
fis = addMF(fis, 'risk', 'trimf',  [20 40 60],      'Name', 'orta');
fis = addMF(fis, 'risk', 'trimf',  [50 68 85],      'Name', 'yuksek');
fis = addMF(fis, 'risk', 'trapmf', [75 90 100 100], 'Name', 'cok_yuksek');

% ---------------- Kural tabani
% Sutunlar: [oran gun yanit ziyaret | risk | agirlik | baglac(1 = VE)]
% Kume no:  oran 1 dusuk 2 orta 3 yuksek | gun 1 kisa 2 orta 3 uzun
%           yanit 1 hizli 2 gec 3 yok    | ziyaret 1 yeni 2 duzenli 3 sadik
%           risk 1 dusuk 2 orta 3 yuksek 4 cok_yuksek | 0 = kosul yok
kurallar = [
    % R1-R9: oran x yanit iskeleti (her girdide en az bir kural atesler)
    3 0 3 0   4  1 1   % R1  oran yuksek, yanit yok      -> cok yuksek
    3 0 2 0   3  1 1   % R2  oran yuksek, yanit gec      -> yuksek
    3 0 1 0   2  1 1   % R3  oran yuksek, yanit hizli    -> orta
    2 0 3 0   3  1 1   % R4  oran orta, yanit yok        -> yuksek
    2 0 2 0   2  1 1   % R5  oran orta, yanit gec        -> orta
    2 0 1 0   1  1 1   % R6  oran orta, yanit hizli      -> dusuk
    1 0 3 0   2  1 1   % R7  oran dusuk, yanit yok       -> orta
    1 0 2 0   1  1 1   % R8  oran dusuk, yanit gec       -> dusuk
    1 0 1 0   1  1 1   % R9  oran dusuk, yanit hizli     -> dusuk
    % R10-R15: ziyaret gecmisi
    0 0 3 1   4  1 1   % R10 yeni musteri, yanit yok     -> cok yuksek
    0 3 0 1   3  1 1   % R11 yeni musteri, gun uzun      -> yuksek
    0 0 2 1   2  1 1   % R12 yeni musteri, yanit gec     -> orta
    0 1 1 1   1  1 1   % R13 yeni, gun kisa, yanit hizli -> dusuk
    3 0 0 3   3  1 1   % R14 sadik ama oran yuksek       -> yuksek
    0 0 3 3   2  1 1   % R15 sadik, yanit yok            -> orta
    % R16-R22: randevu kac gun once alindi
    0 3 3 0   4  1 1   % R16 gun uzun, yanit yok         -> cok yuksek
    0 3 2 0   2  1 1   % R17 gun uzun, yanit gec         -> orta
    3 3 0 0   4  1 1   % R18 gun uzun, oran yuksek       -> cok yuksek
    3 1 0 0   3  1 1   % R19 gun kisa, oran yuksek       -> yuksek
    0 1 1 0   1  1 1   % R20 gun kisa, yanit hizli       -> dusuk
    2 2 0 0   2  1 1   % R21 gun orta, oran orta         -> orta
    1 3 0 0   2  1 1   % R22 gun uzun, oran dusuk        -> orta
    % R23-R25: koruyucu birlesimler
    1 0 0 3   1  1 1   % R23 sadik, oran dusuk           -> dusuk
    0 0 1 2   1  1 1   % R24 duzenli, yanit hizli        -> dusuk
    2 0 0 2   2  1 1   % R25 duzenli, oran orta          -> orta
];
fis = addRule(fis, kurallar);
end
