function a = auc_hesapla(y, s)
% AUC_HESAPLA  ROC egrisi altindaki alan (Mann-Whitney, esit puanlar ortalama sira alir).
%   y: 0/1 etiket (1 = gelmedi), s: risk puani
y = y(:) == 1;
s = s(:);
n = numel(s);
[ss, idx] = sort(s);
sira = zeros(n, 1);
i = 1;
while i <= n
    j = i;
    while j < n && ss(j + 1) == ss(i)
        j = j + 1;
    end
    sira(idx(i:j)) = (i + j) / 2;
    i = j + 1;
end
n1 = sum(y);
n0 = n - n1;
a = (sum(sira(y)) - n1 * (n1 + 1) / 2) / (n1 * n0);
end
