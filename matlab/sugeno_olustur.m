function fis = sugeno_olustur(katsayi)
% SUGENO_OLUSTUR  Birinci derece Sugeno FIS.
%   fis = sugeno_olustur(katsayi)
%   katsayi: 25 x 5, her satir bir kuralin dogrusal cikisi
%            [c_oran c_gun c_yanit c_ziyaret c0]  ->  z = c_oran*oran + ... + c0
% Oncul kisim (girdiler, uyelik fonksiyonlari, kurallar) Mamdani ile ayni.
% Cikis = sum(w_i * z_i) / sum(w_i)  (wtaver), durulastirma yok.

m = mamdani_olustur();
fis = sugfis('Name', 'noshow_sugeno', 'AndMethod', 'min', 'OrMethod', 'max', ...
    'DefuzzificationMethod', 'wtaver');

for j = 1:numel(m.Inputs)
    g = m.Inputs(j);
    fis = addInput(fis, g.Range, 'Name', g.Name);
    for k = 1:numel(g.MembershipFunctions)
        mf = g.MembershipFunctions(k);
        fis = addMF(fis, g.Name, mf.Type, mf.Parameters, 'Name', mf.Name);
    end
end

fis = addOutput(fis, [0 100], 'Name', 'risk');
kuralSayisi = numel(m.Rules);
for r = 1:kuralSayisi
    fis = addMF(fis, 'risk', 'linear', katsayi(r, :), 'Name', sprintf('R%d', r));
end

oncul = vertcat(m.Rules.Antecedent);          % 25 x 4
kurallar = [oncul, (1:kuralSayisi)', ones(kuralSayisi, 2)];
fis = addRule(fis, kurallar);
end
