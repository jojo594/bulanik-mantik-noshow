function [yanlisAlarm, yakalanan] = roc_egrisi(y, s)
% ROC_EGRISI  Her farkli puan esigi icin (yanlis alarm orani, yakalanan gelmeme orani).
y = y(:) == 1;
s = s(:);
esikler = sort(unique(s), 'descend');
yanlisAlarm = zeros(numel(esikler) + 1, 1);
yakalanan = zeros(numel(esikler) + 1, 1);
for k = 1:numel(esikler)
    tahmin = s >= esikler(k);
    yakalanan(k + 1) = sum(tahmin & y) / sum(y);
    yanlisAlarm(k + 1) = sum(tahmin & ~y) / sum(~y);
end
end
