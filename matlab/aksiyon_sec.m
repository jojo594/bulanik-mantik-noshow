function a = aksiyon_sec(puan, esik)
% AKSIYON_SEC  Puani aksiyon numarasina (1-4) cevirir.
%   esik = [t1 t2 t3]: puan < t1 -> 1, t1 <= puan < t2 -> 2, t2 <= puan < t3 -> 3, puan >= t3 -> 4
a = 1 + sum(puan(:) >= esik(:)', 2);
end
