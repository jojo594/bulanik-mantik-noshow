function enIyi = esik_ayarla(puan, p, ucret)
% ESIK_AYARLA  Egitim kumesinde toplam kaybi en aza indiren esik uclusu (t1 <= t2 <= t3).
%   0-100 arasi 2,5 adimli izgara, 12.341 uclu denenir. Esit esikler serbest:
%   bir aksiyonun hic kullanilmamasi da bir secenek.
L = kayip_tablosu(p, ucret);
puan = puan(:);
izgara = 0:2.5:100;
m = numel(izgara);
maske = false(numel(puan), m);
for i = 1:m
    maske(:, i) = puan >= izgara(i);
end
satir = (1:numel(puan))';
enAz = inf;
enIyi = [30 55 75];
for i1 = 1:m
    for i2 = i1:m
        a12 = 1 + maske(:, i1) + maske(:, i2);
        for i3 = i2:m
            a = a12 + maske(:, i3);
            k = sum(L(satir + (a - 1) * numel(puan)));
            if k < enAz
                enAz = k;
                enIyi = izgara([i1 i2 i3]);
            end
        end
    end
end
end
