function k = beklenen_kayip(puan, p, ucret, esik)
% BEKLENEN_KAYIP  Puanlari esiklerle aksiyona cevirip toplam beklenen kaybi (TL) hesaplar.
L = kayip_tablosu(p, ucret);
a = aksiyon_sec(puan, esik);
k = sum(L(sub2ind(size(L), (1:numel(a))', a)));
end
