function b = kalibre_brier(puanEgitim, yEgitim, puanTest, yTest)
% KALIBRE_BRIER  Puani olasiliga ceviren lojistik regresyonu egitimde kurar,
% testte Brier skorunu verir. Bulanik puanlar olasilik olmadigi icin bu adim gerekli.
% L2 cezali (C = 1, sabit terim cezasiz) Newton yontemi: scikit-learn varsayilaniyla ayni.
X = [ones(numel(puanEgitim), 1), puanEgitim(:)];
y = yEgitim(:);
beta = zeros(2, 1);
for it = 1:100
    p = 1 ./ (1 + exp(-X * beta));
    g = X' * (p - y) + [0; beta(2)];
    H = X' * (X .* (p .* (1 - p))) + diag([0 1]);
    adim = H \ g;
    beta = beta - adim;
    if norm(adim) < 1e-10
        break
    end
end
pTest = 1 ./ (1 + exp(-[ones(numel(puanTest), 1), puanTest(:)] * beta));
b = mean((pTest - yTest(:)) .^ 2);
end
