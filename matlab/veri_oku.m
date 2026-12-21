function [egitim, test] = veri_oku()
% VERI_OKU  Sentetik randevu verisini okur ve Python'daki egitim/test ayrimini aynen kurar.
%   Veri: ../results/randevular.csv (5.000 randevu, tohum 42)
%   Test kumesi: ../results/test_puanlari.csv icindeki randevu_id'ler (1.500)
kok = fileparts(mfilename('fullpath'));
res = fullfile(kok, '..', 'results');
veri = readtable(fullfile(res, 'randevular.csv'), 'TextType', 'string', 'Encoding', 'UTF-8');
tp = readtable(fullfile(res, 'test_puanlari.csv'), 'VariableNamingRule', 'preserve', ...
    'TextType', 'string', 'Encoding', 'UTF-8');
testMi = ismember(veri.randevu_id, tp.randevu_id);
egitim = veri(~testMi, :);
test = veri(testMi, :);
end
