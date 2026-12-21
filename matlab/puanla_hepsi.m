function P = puanla_hepsi(X, oran, sugenoFis)
% PUANLA_HEPSI  Bir randevu kumesi icin bes yontemin risk puanlari (n x 5).
%   Sutunlar: crisp, Mamdani centroid, Mamdani bisector, Mamdani MOM, Sugeno
opt = evalfisOptions('NumSamplePoints', 201);
P = zeros(size(X, 1), 5);
P(:, 1) = 100 * (oran(:) > 30);                       % crisp: oran > %30 ise riskli
yontem = {'centroid', 'bisector', 'mom'};
for i = 1:3
    fis = mamdani_olustur(yontem{i});
    P(:, i + 1) = evalfis(fis, X, opt);
end
P(:, 5) = min(max(evalfis(sugenoFis, X), 0), 100);   % Sugeno 0-100 araligina kirpilir
end
