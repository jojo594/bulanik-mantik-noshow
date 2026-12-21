function L = kayip_tablosu(p, ucret)
% KAYIP_TABLOSU  n x 4: her randevu icin her aksiyonun beklenen kaybi (TL).
%   Kayip = p * (1 - r) * ucret + c
%   Aksiyonlar: 1 tek hatirlatma, 2 cift hatirlatma, 3 telefonla teyit, 4 kapora
%   r (gelmemeyi goreli azaltma) ve c (randevu basina maliyet) varsayimdir.
r = [0.00 0.15 0.35 0.60];
c = [0 0 20 150];
L = p(:) .* (1 - r) .* ucret(:) + c;
end
