/* No-show bulanık motoru — src/variables.py, src/rules.py, src/mamdani.py, src/sugeno.py ile birebir aynı. */
(function (g) {
  const VARS = [
    { ad: 'oran', etiket: 'Geçmiş gelmeme oranı', birim: '%', min: 0, max: 100, adim: 1, kumeler: [
      { ad: 'dusuk', etiket: 'düşük', p: [0, 0, 10, 25] },
      { ad: 'orta', etiket: 'orta', p: [15, 35, 55] },
      { ad: 'yuksek', etiket: 'yüksek', p: [45, 65, 100, 100] } ] },
    { ad: 'gun', etiket: 'Kaç gün önceden alındı', birim: 'gün', min: 0, max: 30, adim: 1, kumeler: [
      { ad: 'kisa', etiket: 'kısa', p: [0, 0, 2, 5] },
      { ad: 'orta', etiket: 'orta', p: [3, 8, 14] },
      { ad: 'uzun', etiket: 'uzun', p: [10, 18, 30, 30] } ] },
    { ad: 'yanit', etiket: 'Hatırlatmaya yanıt süresi', birim: 'saat', min: 0, max: 48, adim: 0.5, kumeler: [
      { ad: 'hizli', etiket: 'hızlı', p: [0, 0, 2, 6] },
      { ad: 'gec', etiket: 'geç', p: [4, 12, 24] },
      { ad: 'yok', etiket: 'yok', p: [18, 36, 48, 48] } ] },
    { ad: 'ziyaret', etiket: 'Önceki ziyaret sayısı', birim: 'ziyaret', min: 0, max: 20, adim: 1, kumeler: [
      { ad: 'yeni', etiket: 'yeni', p: [0, 0, 1, 3] },
      { ad: 'duzenli', etiket: 'düzenli', p: [2, 6, 10] },
      { ad: 'sadik', etiket: 'sadık', p: [8, 12, 20, 20] } ] },
  ];
  const RISK = { ad: 'risk', min: 0, max: 100, kumeler: [
    { ad: 'dusuk', etiket: 'düşük', p: [0, 0, 15, 30] },
    { ad: 'orta', etiket: 'orta', p: [20, 40, 60] },
    { ad: 'yuksek', etiket: 'yüksek', p: [50, 68, 85] },
    { ad: 'cok_yuksek', etiket: 'çok yüksek', p: [75, 90, 100, 100] } ] };

  const AKSIYONLAR = [
    [0, 'Tek hatırlatma'], [30, 'Çift hatırlatma'], [55, 'Telefonla teyit'], [75, 'Kapora veya yedek randevu'] ];

  const K = (sonuc, aciklama, kosul) => ({ sonuc, aciklama, kosul });
  const KURALLAR = [
    K('cok_yuksek', 'Hep gelmeyen ve sessiz kalan müşteri', { oran: 'yuksek', yanit: 'yok' }),
    K('yuksek', 'Geçmişi kötü, yanıtı isteksiz', { oran: 'yuksek', yanit: 'gec' }),
    K('orta', 'Geçmişi kötü ama bu sefer hemen teyit etti', { oran: 'yuksek', yanit: 'hizli' }),
    K('yuksek', 'Ara sıra gelmeyen ve yanıt vermeyen', { oran: 'orta', yanit: 'yok' }),
    K('orta', 'Ara sıra gelmeyen, geç yanıt', { oran: 'orta', yanit: 'gec' }),
    K('dusuk', 'Ara sıra gelmeyen ama hemen teyit etti', { oran: 'orta', yanit: 'hizli' }),
    K('orta', 'Geçmişi temiz ama sessiz', { oran: 'dusuk', yanit: 'yok' }),
    K('dusuk', 'Geçmişi temiz, geç de olsa yanıtladı', { oran: 'dusuk', yanit: 'gec' }),
    K('dusuk', 'Geçmişi temiz, hemen teyit', { oran: 'dusuk', yanit: 'hizli' }),
    K('cok_yuksek', 'Tanınmayan müşteri hiç yanıt vermedi', { ziyaret: 'yeni', yanit: 'yok' }),
    K('yuksek', 'Yeni müşteri, uzak tarihe randevu', { ziyaret: 'yeni', gun: 'uzun' }),
    K('orta', 'Yeni müşteri, geç yanıt', { ziyaret: 'yeni', yanit: 'gec' }),
    K('dusuk', 'Yeni müşteri ama yakın tarih ve hızlı teyit', { ziyaret: 'yeni', gun: 'kisa', yanit: 'hizli' }),
    K('yuksek', 'Çok gelmiş ama gelmeme oranı da yüksek', { ziyaret: 'sadik', oran: 'yuksek' }),
    K('orta', 'Sadık müşteri sessiz kaldı', { ziyaret: 'sadik', yanit: 'yok' }),
    K('cok_yuksek', 'Uzak tarih, yanıt yok', { gun: 'uzun', yanit: 'yok' }),
    K('orta', 'Uzak tarih, geç yanıt', { gun: 'uzun', yanit: 'gec' }),
    K('cok_yuksek', 'Uzak tarih ve kötü geçmiş', { gun: 'uzun', oran: 'yuksek' }),
    K('yuksek', 'Yakın tarih ama kötü geçmiş', { gun: 'kisa', oran: 'yuksek' }),
    K('dusuk', 'Yakın tarih, hızlı teyit', { gun: 'kisa', yanit: 'hizli' }),
    K('orta', 'Orta vadeli randevu, orta geçmiş', { gun: 'orta', oran: 'orta' }),
    K('orta', 'Uzak tarih, temiz geçmiş', { gun: 'uzun', oran: 'dusuk' }),
    K('dusuk', 'Sadık ve temiz geçmiş', { ziyaret: 'sadik', oran: 'dusuk' }),
    K('dusuk', 'Düzenli müşteri hızlı teyit etti', { ziyaret: 'duzenli', yanit: 'hizli' }),
    K('orta', 'Düzenli müşteri, orta geçmiş', { ziyaret: 'duzenli', oran: 'orta' }),
  ];

  // Eğitim kümesinden öğrenilen Sugeno katsayıları [a0, a_oran, a_gun, a_yanit, a_ziyaret] (girdiler 0-1 ölçekli)
  const SUGENO = [[89.95352,3.97232,-3.49041,2.01356,-0.01594],[65.90471,2.60625,2.62307,0.46108,1.06147],[22.90914,-5.38866,-6.6475,-0.03222,-2.49256],[53.0,0.97708,9.70349,-6.39205,14.06484],[22.41257,-3.26613,4.68137,-2.388,-4.05952],[15.71687,2.62775,-2.05917,0.6517,15.30931],[32.99497,3.45052,13.05001,-1.15379,-10.97353],[12.32447,-0.54465,3.07507,9.99845,-2.12695],[14.3217,1.69459,-11.22,6.80236,-1.27432],[67.49615,5.79437,18.13187,-17.34174,-2.85689],[39.85478,-10.98152,-15.32505,20.27491,-1.88396],[35.66214,-2.59972,15.79776,2.60073,-2.14507],[17.09806,-8.63065,2.19579,3.21937,-1.61966],[69.92437,0.89414,1.03031,0.08438,1.04114],[35.38481,1.39006,10.15458,-1.57224,-1.96442],[95.63678,0.88111,12.90641,6.14018,5.59746],[49.72447,2.72725,5.43262,1.58912,0.46737],[69.2052,-12.31676,-11.08981,-1.6527,-1.816],[51.10433,-6.98316,1.00852,19.9168,1.90708],[5.2596,-11.90251,0.67928,2.90468,-4.51284],[40.265,1.87753,2.52317,27.07668,2.56046],[24.03641,6.32722,-4.49742,14.44443,0.34754],[2.81032,2.69537,2.56325,-8.64655,-5.42855],[2.43844,-6.01407,2.62178,0.19048,1.59081],[23.28201,-1.07364,-1.32835,14.33876,4.77744]];
  const OLCEK = [100, 30, 48, 20];

  function mf(x, p) {
    if (p.length === 3) {
      const [a, b, c] = p;
      if (x === b) return 1;
      if (x <= a || x >= c) return 0;
      return x < b ? (x - a) / (b - a) : (c - x) / (c - b);
    }
    const [a, b, c, d] = p;
    if (x >= b && x <= c) return 1;
    if (x <= a || x >= d) return 0;
    return x < b ? (x - a) / (b - a) : (d - x) / (d - c);
  }

  const EVREN = Array.from({ length: 201 }, (_, i) => i * 0.5);
  const RISK_MF = {};
  RISK.kumeler.forEach(k => { RISK_MF[k.ad] = EVREN.map(x => mf(x, k.p)); });

  function bulaniklastir(girdi) {
    const mu = {};
    VARS.forEach(v => {
      const x = Math.min(v.max, Math.max(v.min, girdi[v.ad]));
      mu[v.ad] = {};
      v.kumeler.forEach(k => { mu[v.ad][k.ad] = mf(x, k.p); });
    });
    return mu;
  }

  // skfuzzy.defuzz ile aynı formüller
  function centroid(x, y) {
    let ma = 0, a = 0;
    for (let i = 1; i < x.length; i++) {
      const x1 = x[i - 1], x2 = x[i], y1 = y[i - 1], y2 = y[i];
      if ((y1 === 0 && y2 === 0) || x1 === x2) continue;
      let m, ar;
      if (y1 === y2) { m = 0.5 * (x1 + x2); ar = (x2 - x1) * y1; }
      else if (y1 === 0) { m = (2 / 3) * (x2 - x1) + x1; ar = 0.5 * (x2 - x1) * y2; }
      else if (y2 === 0) { m = (1 / 3) * (x2 - x1) + x1; ar = 0.5 * (x2 - x1) * y1; }
      else { m = ((2 / 3) * (x2 - x1) * (y2 + 0.5 * y1)) / (y1 + y2) + x1; ar = 0.5 * (x2 - x1) * (y1 + y2); }
      ma += m * ar; a += ar;
    }
    return ma / a;
  }
  function bisector(x, y) {
    let s = 0; const acc = [];
    for (let i = 1; i < x.length; i++) {
      const x1 = x[i - 1], x2 = x[i], y1 = y[i - 1], y2 = y[i];
      if (!((y1 === 0 && y2 === 0) || x1 === x2)) {
        if (y1 === y2) s += (x2 - x1) * y1;
        else if (y1 === 0) s += 0.5 * (x2 - x1) * y2;
        else if (y2 === 0) s += 0.5 * (x2 - x1) * y1;
        else s += 0.5 * (x2 - x1) * (y1 + y2);
      }
      acc.push(s);
    }
    const idx = acc.findIndex(v => v >= s / 2);
    const sub = s / 2 - (idx === 0 ? 0 : acc[idx - 1]);
    const x1 = x[idx], x2 = x[idx + 1], y1 = y[idx], y2 = y[idx + 1], dx = x2 - x1;
    if (y1 === y2) return sub / y1 + x1;
    const root = Math.sqrt((2 * sub * (y2 - y1)) / dx + y1 * y1);
    return x1 + ((root - y1) * dx) / (y2 - y1);
  }
  function mom(x, y) {
    const m = Math.max(...y); let t = 0, n = 0;
    for (let i = 0; i < y.length; i++) if (y[i] === m) { t += x[i]; n++; }
    return t / n;
  }

  function cikar(girdi) {
    const mu = bulaniklastir(girdi);
    const w = KURALLAR.map(k => Math.min(...Object.entries(k.kosul).map(([d, c]) => mu[d][c])));
    const birlesik = new Array(EVREN.length).fill(0);
    const kirpik = {}; // çıkış kümesi -> en güçlü ateşleme
    KURALLAR.forEach((k, i) => { if (w[i] > (kirpik[k.sonuc] || 0)) kirpik[k.sonuc] = w[i]; });
    Object.entries(kirpik).forEach(([ad, h]) => {
      const m = RISK_MF[ad];
      for (let i = 0; i < EVREN.length; i++) birlesik[i] = Math.max(birlesik[i], Math.min(h, m[i]));
    });
    const bos = Math.max(...birlesik) === 0;
    const puan = bos ? { centroid: 50, bisector: 50, mom: 50 }
      : { centroid: centroid(EVREN, birlesik), bisector: bisector(EVREN, birlesik), mom: mom(EVREN, birlesik) };
    // Sugeno
    const xs = [1, ...VARS.map((v, j) => girdi[v.ad] / OLCEK[j])];
    const sw = w.reduce((a, b) => a + b, 0) || 1e-12;
    let sug = 0;
    w.forEach((wi, i) => { sug += (wi / sw) * SUGENO[i].reduce((a, c, j) => a + c * xs[j], 0); });
    puan.sugeno = Math.min(100, Math.max(0, sug));
    puan.crisp = girdi.oran > 30 ? 100 : 0;
    return { mu, w, kirpik, birlesik, puan };
  }

  // Eşikler: sabit = onaylı 30/55/75; ayarlı = eğitim kümesinde kaybı en aza indiren (results/esikler.json)
  const ESIKLER = {
    sabit: [30, 55, 75],
    ayarli: { crisp: [0, 0, 2.5], centroid: [0, 20, 72.5], bisector: [0, 25, 75], mom: [0, 12.5, 95], sugeno: [0, 15, 77.5] },
  };
  function esik(tur, yontem) { return tur === 'ayarli' ? ESIKLER.ayarli[yontem] : ESIKLER.sabit; }
  // r puanı, t = [t1, t2, t3]: aşılan eşik sayısı = aksiyon indeksi
  function aksiyon(r, t = ESIKLER.sabit) {
    const i = t.filter(x => r >= x).length;
    return AKSIYONLAR[i];
  }

  const api = { VARS, RISK, AKSIYONLAR, KURALLAR, EVREN, RISK_MF, ESIKLER, mf, cikar, aksiyon, esik };
  g.Fuzzy = api;
  if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
