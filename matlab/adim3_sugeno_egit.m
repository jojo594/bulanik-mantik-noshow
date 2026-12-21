% ADIM 3 - Birinci derece Sugeno: sonuc katsayilarini en kucuk karelerle ogren
clc; clear; close all;
disp('===== ADIM 3: SUGENO EGITIMI =====');
kok = fileparts(mfilename('fullpath'));

[egitim, test] = veri_oku();
Xtr = [egitim.oran egitim.gun egitim.yanit egitim.ziyaret];
ytr = 100 * egitim.gelmedi;                 % hedef: gelmedi x 100
fprintf('Egitim: %d randevu, test: %d randevu, egitimde gelmeme orani %.3f\n', ...
    height(egitim), height(test), mean(egitim.gelmedi));

m = mamdani_olustur();
W = atesleme_gucleri(m, Xtr);
Wn = W ./ max(sum(W, 2), 1e-12);            % normalize atesleme guclerI
olcek = [100 30 48 20];                     % girdileri 0-1'e ceker
D = [ones(size(Xtr, 1), 1), Xtr ./ olcek];  % [1 oran gun yanit ziyaret]

K = numel(m.Rules);
A = zeros(size(Xtr, 1), 5 * K);
for r = 1:K
    A(:, (r - 1) * 5 + (1:5)) = Wn(:, r) .* D;
end

% Ridge: az veri goren kural sacma katsayi almasin diye baslangica dogru buzulur.
% Baslangic = sifirinci derece Sugeno: her kural kendi cikis kumesinin tepe degeri.
tepe = [10 40 68 90];                       % dusuk, orta, yuksek, cok yuksek
sonuc = arrayfun(@(k) k.Consequent, m.Rules);
theta0 = zeros(5, K);
theta0(1, :) = tepe(sonuc);
theta0 = theta0(:);
lambda = 5;
theta = (A' * A + lambda * eye(5 * K)) \ (A' * ytr + lambda * theta0);
Kat = reshape(theta, 5, K)';                % satir: [a0 a_oran a_gun a_yanit a_ziyaret] (olcekli)

% MATLAB linear MF bicimi: [c_oran c_gun c_yanit c_ziyaret c0], ham girdi biriminde
katsayi = [Kat(:, 2:5) ./ olcek, Kat(:, 1)];
fis = sugeno_olustur(katsayi);
writeFIS(fis, fullfile(kok, 'noshow_sugeno'));

if ~exist(fullfile(kok, 'sonuclar'), 'dir'), mkdir(fullfile(kok, 'sonuclar')); end
T = array2table(round(Kat, 5), 'VariableNames', {'a0', 'a_oran', 'a_gun', 'a_yanit', 'a_ziyaret'}, ...
    'RowNames', compose('R%d', 1:K));
writetable(T, fullfile(kok, 'sonuclar', 'sugeno_katsayilar_matlab.csv'), 'WriteRowNames', true);
disp('Ilk 5 kuralin katsayilari (olcekli girdi):');
disp(T(1:5, :));

ayse = [35 20 20 1];
fprintf('Ayse icin Sugeno riski: %.1f\n', min(max(evalfis(fis, ayse), 0), 100));
disp('noshow_sugeno.fis ve sonuclar/sugeno_katsayilar_matlab.csv yazildi.');
