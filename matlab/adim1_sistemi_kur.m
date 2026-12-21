% ADIM 1 - Mamdani FIS'i kur, .fis dosyasina yaz, uyelik fonksiyonlarini ve kurallari goster
clc; clear; close all;
disp('===== ADIM 1: SISTEMI KUR =====');
kok = fileparts(mfilename('fullpath'));
ekran = fullfile(kok, '..', 'rapor', 'ekran');
if ~exist(ekran, 'dir'), mkdir(ekran); end

fis = mamdani_olustur('centroid');
writeFIS(fis, fullfile(kok, 'noshow_mamdani'));
fprintf('Girdi sayisi: %d, cikis sayisi: %d, kural sayisi: %d\n', ...
    numel(fis.Inputs), numel(fis.Outputs), numel(fis.Rules));
disp('noshow_mamdani.fis yazildi.');

% Kurallar (dilsel bicimde)
disp(' ');
disp('Kural tabani:');
disp(showrule(fis));

% Kapsama kontrolu: 81 kose kombinasyonunun (her girdinin 3 kumesinin tepe noktasi)
% hepsinde en az bir kural atesleniyor mu?
tepe = {[0 35 100], [0 8 30], [0 12 48], [0 6 20]};
[a, b, c, d] = ndgrid(tepe{:});
kose = [a(:) b(:) c(:) d(:)];
W = atesleme_gucleri(fis, kose);
fprintf('\nKose kombinasyonu: %d, hic kural atesmeyen: %d\n', size(kose, 1), sum(max(W, [], 2) == 0));

% Uyelik fonksiyonlari
basliklar = {'Gecmis gelmeme orani (%)', 'Kac gun once alindi (gun)', ...
    'Hatirlatma yanit suresi (saat, 48 = yanit yok)', 'Onceki ziyaret sayisi'};
f = figure('Position', [100 100 760 980]);
for j = 1:4
    subplot(5, 1, j);
    plotmf(fis, 'input', j);
    title(basliklar{j});
    grid on;
end
subplot(5, 1, 5);
plotmf(fis, 'output', 1);
hold on;
for t = [30 55 75]
    xline(t, '--', 'Color', [0.5 0.5 0.5]);
end
hold off;
title('No-show riski (puan) ve aksiyon esikleri 30 / 55 / 75');
grid on;
exportgraphics(f, fullfile(ekran, '02_uyelik_fonksiyonlari.png'), 'Resolution', 200);
disp('Ekran: rapor/ekran/02_uyelik_fonksiyonlari.png kaydedildi.');

% Fuzzy Logic Designer'da ac (01 ve 03 ekran goruntuleri buradan elle alinir)
try
    fuzzyLogicDesigner(fis);
catch
    disp('Designer acilamadi; noshow_mamdani.fis dosyasini Apps > Fuzzy Logic Designer ile ac.');
end
