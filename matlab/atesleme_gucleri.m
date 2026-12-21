function W = atesleme_gucleri(fis, X)
% ATESLEME_GUCLERI  Her randevu icin her kuralin atesleme gucu (min-VE).
%   W = atesleme_gucleri(fis, X)
%   X: n x 4 [oran gun yanit ziyaret],  W: n x (kural sayisi)
% Sugeno egitiminde (en kucuk kareler) kullaniliyor.

n = size(X, 1);
girdiSayisi = numel(fis.Inputs);
% mu{j}(:, k): j. girdinin k. kumesine uyelik
mu = cell(1, girdiSayisi);
for j = 1:girdiSayisi
    mfs = fis.Inputs(j).MembershipFunctions;
    mu{j} = zeros(n, numel(mfs));
    for k = 1:numel(mfs)
        mu{j}(:, k) = reshape(evalmf(mfs(k), X(:, j)), [], 1);
    end
end

kuralSayisi = numel(fis.Rules);
W = ones(n, kuralSayisi);
for r = 1:kuralSayisi
    oncul = fis.Rules(r).Antecedent;
    for j = 1:girdiSayisi
        if oncul(j) > 0
            W(:, r) = min(W(:, r), mu{j}(:, oncul(j)));
        end
    end
end
end
