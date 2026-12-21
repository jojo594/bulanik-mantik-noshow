% ADIM 5 - MATLAB sonuclarini Python referansiyla karsilastir
clc; clear; close all;
disp('===== ADIM 5: PYTHON ILE DOGRULAMA =====');
kok = fileparts(mfilename('fullpath'));

ref = readtable(fullfile(kok, 'py_referans.csv'));
ml = readtable(fullfile(kok, 'sonuclar', 'test_puanlari_matlab.csv'));
[~, ia, ib] = intersect(ref.randevu_id, ml.randevu_id);
fprintf('Karsilastirilan randevu: %d\n\n', numel(ia));

fprintf('%-10s %24s %24s\n', 'Yontem', 'Python (scikit-fuzzy)', 'Python (MATLAB kurali)');
fprintf('%-10s %24s %24s\n', '', 'en buyuk fark', 'en buyuk fark');
ad = {'crisp', 'centroid', 'bisector', 'mom', 'sugeno'};
for i = 1:numel(ad)
    m = ml.(ad{i})(ib);
    f1 = max(abs(m - ref.(['py_' ad{i}])(ia)));
    f2 = max(abs(m - ref.(['mk_' ad{i}])(ia)));
    fprintf('%-10s %24.4f %24.6f\n', ad{i}, f1, f2);
end

kp = readtable(fullfile(kok, 'py_sugeno_katsayilar.csv'), 'ReadRowNames', true);
km = readtable(fullfile(kok, 'sonuclar', 'sugeno_katsayilar_matlab.csv'), 'ReadRowNames', true);
fprintf('\nSugeno katsayilari, en buyuk fark: %.2e\n', max(abs(table2array(kp) - table2array(km)), [], 'all'));
disp(' ');
disp('"MATLAB kurali" sutunu, MATLAB''in durulastirmayi 201 noktada ayrik yapmasini taklit eden');
disp('Python hesabi. Oradaki fark ~0 olmali. scikit-fuzzy surekli integral aldigi icin');
disp('ilk sutunda kucuk (1 puanin altinda) farklar normal.');
