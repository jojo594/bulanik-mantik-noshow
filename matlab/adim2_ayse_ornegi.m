% ADIM 2 - Adim adim ornek (Ayse), uc durulastirma ve kontrol yuzeyleri
clc; clear; close all;
disp('===== ADIM 2: AYSE ORNEGI =====');
kok = fileparts(mfilename('fullpath'));
ekran = fullfile(kok, '..', 'rapor', 'ekran');
if ~exist(ekran, 'dir'), mkdir(ekran); end

fis = mamdani_olustur('centroid');
opt = evalfisOptions('NumSamplePoints', 201);   % cikis evreni 0:0.5:100

% Ayse: oran %35, 20 gun once, hatirlatmaya 20 saatte yanit, 1 onceki ziyaret
ayse = [35 20 20 1];
[puan, bulanik, ~, birlesik, atesleme] = evalfis(fis, ayse, opt);

disp('Bulaniklastirma (her girdinin kumelerine uyelik):');
adlar = {'oran', 'gun', 'yanit', 'ziyaret'};
for j = 1:4
    mfs = fis.Inputs(j).MembershipFunctions;
    satir = sprintf('  %-8s', adlar{j});
    for k = 1:numel(mfs)
        satir = [satir sprintf('  %s = %.2f', mfs(k).Name, evalmf(mfs(k), ayse(j)))]; %#ok<AGROW>
    end
    disp(satir);
end

disp(' ');
disp('Atesleyen kurallar:');
kurallar = showrule(fis);
for r = find(atesleme(:)' > 0)
    fprintf('  w = %.2f   %s\n', atesleme(r), strtrim(kurallar(r, :)));
end

yontem = {'centroid', 'bisector', 'mom'};
z = linspace(0, 100, 201)';
deger = zeros(1, 3);
for i = 1:3
    fis.DefuzzificationMethod = yontem{i};
    deger(i) = evalfis(fis, ayse, opt);
end
fprintf('\nRisk: centroid %.1f, bisector %.1f, MOM %.1f\n', deger);
esik = [30 55 75];
aks = {'Tek hatirlatma', 'Cift hatirlatma', 'Telefonla teyit', 'Kapora veya yedek randevu'};
fprintf('Sabit esiklerle aksiyon (centroid): %s\n', aks{aksiyon_sec(deger(1), esik)});

% Birlesik cikis kumesi ve uc durulastirma noktasi
f = figure('Position', [100 100 820 380]);
area(z, birlesik, 'FaceColor', [0.85 0.45 0.2], 'FaceAlpha', 0.35, 'EdgeColor', [0.7 0.3 0.1]);
hold on;
renk = {'b', 'm', 'k'};
for i = 1:3
    xline(deger(i), '-', sprintf('%s %.1f', yontem{i}, deger(i)), 'Color', renk{i}, 'LineWidth', 1.5);
end
for t = esik
    xline(t, ':', 'Color', [0.5 0.5 0.5]);
end
hold off;
xlim([0 100]); ylim([0 1.1]);
xlabel('Risk puani'); ylabel('\mu');
title('Ayse: birlesik cikis kumesi ve uc durulastirma');
grid on;
exportgraphics(f, fullfile(ekran, '05_ayse_cikis_kumesi.png'), 'Resolution', 200);

% Kontrol yuzeyleri: diger iki girdi verinin medyaninda (gun = 3, ziyaret = 4 veya oran = 0, yanit = 3)
fis.DefuzzificationMethod = 'centroid';
f = figure('Position', [100 100 700 520]);
gopt = gensurfOptions('InputIndex', [1 3], 'ReferenceInputs', [NaN 3 NaN 4], 'NumGridPoints', 41);
gensurf(fis, gopt);
title('Mamdani (centroid): oran ve yanit suresi (gun = 3, ziyaret = 4)');
exportgraphics(f, fullfile(ekran, '06_yuzey_oran_yanit.png'), 'Resolution', 200);

f = figure('Position', [100 100 700 520]);
gopt = gensurfOptions('InputIndex', [2 4], 'ReferenceInputs', [0 NaN 3 NaN], 'NumGridPoints', 41);
gensurf(fis, gopt);
title('Mamdani (centroid): gun ve ziyaret (oran = 0, yanit = 3 saat)');
exportgraphics(f, fullfile(ekran, '07_yuzey_gun_ziyaret.png'), 'Resolution', 200);
disp('Ekran: 05_ayse_cikis_kumesi.png, 06_yuzey_oran_yanit.png, 07_yuzey_gun_ziyaret.png kaydedildi.');
