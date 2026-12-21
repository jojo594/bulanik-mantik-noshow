% ADIM 4 - Test kumesinde karsilastirma: crisp vs Mamdani (3 durulastirma) vs Sugeno
% Iki kulvar: sabit esik (30/55/75) ve egitimde ayarlanan esik.
clc; clear; close all;
disp('===== ADIM 4: KARSILASTIRMA =====');
kok = fileparts(mfilename('fullpath'));
ekran = fullfile(kok, '..', 'rapor', 'ekran');
if ~exist(ekran, 'dir'), mkdir(ekran); end
if ~exist(fullfile(kok, 'sonuclar'), 'dir'), mkdir(fullfile(kok, 'sonuclar')); end

[egitim, test] = veri_oku();
Xtr = [egitim.oran egitim.gun egitim.yanit egitim.ziyaret];
Xte = [test.oran test.gun test.yanit test.ziyaret];
sug = readfis(fullfile(kok, 'noshow_sugeno.fis'));   % adim 3'te egitildi

tic;
Ptr = puanla_hepsi(Xtr, egitim.oran, sug);
Pte = puanla_hepsi(Xte, test.oran, sug);
fprintf('Puanlama suresi: %.1f sn (%d randevu)\n', toc, height(egitim) + height(test));

yontemler = {'Crisp (oran > %30)', 'Mamdani centroid', 'Mamdani bisector', 'Mamdani MOM', 'Sugeno (1. derece)'};
p = test.gercek_olasilik;  u = test.ucret;  y = test.gelmedi;
sabit = [30 55 75];
ref = beklenen_kayip(zeros(height(test), 1), p, u, sabit);   % herkese tek hatirlatma
tasarruf = @(k) 100 * (ref - k) / ref;

fprintf('\nTest n = %d, gelmeme orani %.3f, referans kayip %.0f TL\n\n', height(test), mean(y), ref);
fprintf('%-28s %10s\n', 'Tek tip politika', 'Tasarruf');
politika = {'Herkese tek hatirlatma', 0; 'Herkese cift hatirlatma', 40; 'Herkese telefon', 60; 'Herkese kapora', 100};
for i = 1:size(politika, 1)
    k = beklenen_kayip(repmat(politika{i, 2}, height(test), 1), p, u, sabit);
    fprintf('%-28s %9.1f%%\n', politika{i, 1}, tasarruf(k));
end
L = kayip_tablosu(p, u);
fprintf('%-28s %9.1f%%\n', 'Kahin (tavan)', tasarruf(sum(min(L, [], 2))));

fprintf('\n%-20s %6s %8s %10s %14s %10s\n', 'Yontem', 'AUC', 'Brier', 'Sabit esik', 'Ayarli esikler', 'Ayarli');
sonuc = table('Size', [5 7], 'VariableTypes', {'string', 'double', 'double', 'double', 'string', 'double', 'double'}, ...
    'VariableNames', {'Yontem', 'AUC', 'Brier', 'TasarrufSabit', 'AyarliEsikler', 'TasarrufAyarli', 'KayipAyarli'});
for i = 1:5
    a = auc_hesapla(y, Pte(:, i));
    b = kalibre_brier(Ptr(:, i), egitim.gelmedi, Pte(:, i), y);
    ks = beklenen_kayip(Pte(:, i), p, u, sabit);
    esik = esik_ayarla(Ptr(:, i), egitim.gelmedi, egitim.ucret);   % egitimde gerceklesen etiketle
    ka = beklenen_kayip(Pte(:, i), p, u, esik);
    sonuc(i, :) = {string(yontemler{i}), a, b, tasarruf(ks), strjoin(string(esik), '/'), tasarruf(ka), ka};
    fprintf('%-20s %6.3f %8.4f %9.1f%% %14s %9.1f%%\n', yontemler{i}, a, b, tasarruf(ks), ...
        strjoin(string(esik), '/'), tasarruf(ka));
end
writetable(sonuc, fullfile(kok, 'sonuclar', 'karsilastirma_matlab.csv'));

puanTablo = array2table(Pte, 'VariableNames', {'crisp', 'centroid', 'bisector', 'mom', 'sugeno'});
puanTablo = [table(test.randevu_id, 'VariableNames', {'randevu_id'}), puanTablo];
writetable(puanTablo, fullfile(kok, 'sonuclar', 'test_puanlari_matlab.csv'));
disp(' ');
disp('sonuclar/karsilastirma_matlab.csv ve sonuclar/test_puanlari_matlab.csv yazildi.');

% ROC egrileri
f = figure('Position', [100 100 620 560]);
hold on;
for i = 1:5
    [fa, ya] = roc_egrisi(y, Pte(:, i));
    kalin = 1.2 + 0.8 * (i == 1 || i == 2);
    plot(fa, ya, 'LineWidth', kalin, 'DisplayName', sprintf('%s (AUC %.3f)', yontemler{i}, sonuc.AUC(i)));
end
plot([0 1], [0 1], ':', 'Color', [0.5 0.5 0.5], 'HandleVisibility', 'off');
hold off;
xlabel('Yanlis alarm orani'); ylabel('Yakalanan gelmeme orani');
title(sprintf('ROC egrileri, test kumesi (n = %d)', height(test)));
legend('Location', 'southeast'); grid on; box on;
exportgraphics(f, fullfile(ekran, '10_roc.png'), 'Resolution', 200);
disp('Ekran: rapor/ekran/10_roc.png kaydedildi.');
