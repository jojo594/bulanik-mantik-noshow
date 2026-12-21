# MATLAB Online'da çalıştırma

## 1. Hazırlık (5 dk)

1. https://matlab.mathworks.com adresine okul hesabınla gir.
2. Komut penceresine `ver fuzzy` yaz.
   - "Fuzzy Logic Toolbox" satırı çıkarsa tamam.
   - Çıkmazsa: Home > Add-Ons > "Fuzzy Logic Toolbox" > Install. Okul lisansında normalde var.
3. Sol taraftaki **Current Folder** paneline (MATLAB Drive) şu iki klasörü **aynı üst klasörün içine** yükle:
   ```
   bulanik-mantik-noshow/
   ├── matlab/     ← bu klasörün tamamı
   ├── results/    ← randevular.csv ve test_puanlari.csv yeterli
   └── rapor/ekran ← boş klasör, grafikler buraya kaydedilecek
   ```
   En kolay yol: bilgisayarda `matlab`, `results` ve `rapor/ekran` klasörlerini içeren bir `bulanik-mantik-noshow` klasörü hazırla. Sonra Upload ile yükle ya da sürükleyip bırak.
4. Current Folder'da `matlab` klasörüne çift tıkla, o klasörün içine gir.

## 2. Çalıştır

Komut penceresine:

```matlab
calistir_hepsi
```

Bu komut beş adımı sırayla çalıştırır. İstersen adımları tek tek de çalıştırabilirsin:

| Dosya | Ne yapar | Süre |
|---|---|---|
| `adim1_sistemi_kur.m` | Mamdani FIS'i kodla kurar, `noshow_mamdani.fis` yazar, kuralları listeler, 81 köşe kontrolü yapar, Designer'ı açar | ~5 sn |
| `adim2_ayse_ornegi.m` | Ayşe örneği: bulanıklaştırma, ateşleyen kurallar, 3 durulaştırma, kontrol yüzeyleri | ~5 sn |
| `adim3_sugeno_egit.m` | Sugeno katsayılarını eğitim verisinden en küçük kareler ile öğrenir, `noshow_sugeno.fis` yazar | ~2 sn |
| `adim4_karsilastirma.m` | 1.500 test randevusunda 5 yöntemi kıyaslar: AUC, Brier, sabit ve ayarlı eşikle tasarruf, ROC | ~30-60 sn |
| `adim5_dogrulama.m` | MATLAB puanlarını Python sonuçlarıyla karşılaştırır | ~1 sn |

Yardımcı fonksiyonlar: `mamdani_olustur`, `sugeno_olustur`, `atesleme_gucleri`, `veri_oku`, `puanla_hepsi`,
`kayip_tablosu`, `aksiyon_sec`, `beklenen_kayip`, `esik_ayarla`, `auc_hesapla`, `roc_egrisi`, `kalibre_brier`.

Hazır `.fis` dosyaları da klasörde. Designer'da doğrudan açmak için: Apps > Fuzzy Logic Designer > Open > `noshow_mamdani.fis`.

## 3. Ekran görüntüleri

Rapor `rapor/ekran/` klasöründeki dosyaları **bu adlarla** arar. Dosya varsa yerine koyar, yoksa boş çerçeve bırakır.

**Kendiliğinden kaydedilenler.** MATLAB Online'dan indirip bilgisayardaki `rapor/ekran/` klasörüne koyman yeterli. Current Folder'da dosyaya sağ tık > Download.

| Dosya | Hangi adım |
|---|---|
| `02_uyelik_fonksiyonlari.png` | adım 1 |
| `05_ayse_cikis_kumesi.png` | adım 2 |
| `06_yuzey_oran_yanit.png` | adım 2 |
| `07_yuzey_gun_ziyaret.png` | adım 2 |
| `10_roc.png` | adım 4 |

**Elle alınacaklar.** Mac'te Cmd+Shift+4 ile alıp aşağıdaki adla kaydet.

| Dosya | Ne çekilecek |
|---|---|
| `01_designer.png` | Fuzzy Logic Designer ana görünümü: 4 girdi, `noshow_mamdani` kutusu, `risk` çıkışı (adım 1 açar) |
| `03_kural_tabani.png` | Designer'da **Rules** sekmesi, 25 kural görünür olacak şekilde. Olmazsa adım 1'in komut penceresindeki kural listesi |
| `04_ayse_kural_cikarimi.png` | Designer'da **Rule Inference** görünümü, girdi `[35 20 20 1]`. Eski sürümde `ruleview(mamdani_olustur)` yazıp Input kutusuna `[35 20 20 1]` gir |
| `08_sugeno_egitim.png` | Adım 3'ün komut penceresi çıktısı (katsayı tablosu + Ayşe Sugeno riski) |
| `09_karsilastirma_konsol.png` | Adım 4'ün komut penceresi çıktısı (politikalar + 5 yöntemin tablosu) |
| `11_dogrulama.png` | Adım 5'in komut penceresi çıktısı |

Sonra bana "ekran görüntüleri klasörde" de, raporu resimlerle yeniden derlerim. MATLAB'ın yazdığı
`matlab/sonuclar/karsilastirma_matlab.csv` dosyasını da indirip aynı yere koyarsan, rapordaki tabloları MATLAB çıktısıyla
karşılaştırıp yazarım.

## 4. Beklenen sonuçlar (kontrol için)

- Adım 1: `Kose kombinasyonu: 81, hic kural atesmeyen: 0`
- Adım 2: Ayşe için centroid ≈ 59,2, bisector ≈ 63,0, MOM 68,0. Aksiyon: telefonla teyit. 7 kural ateşler, en güçlüsü R11 (w = 1,00).
- Adım 3: Ayşe Sugeno ≈ 43,8
- Adım 4 (yaklaşık): AUC crisp 0,563, centroid 0,761, Sugeno 0,772. Sabit eşikte tasarruf crisp %1,7, centroid %14,6. Ayarlı eşikte crisp %14,5, centroid %23,5.
- Adım 5: "MATLAB kuralı" sütununda farklar ~0. scikit-fuzzy sütununda farklar 1,5 puanın altında. Bunun sebebi MATLAB'ın durulaştırmayı 201 noktada ayrık yapması.

## Hata çıkarsa

- `Undefined function 'mamfis'`: toolbox yok ya da çok eski sürüm (R2018b öncesi). MATLAB Online her zaman günceldir.
- `Unable to find file ... randevular.csv`: `results` klasörü `matlab` ile aynı üst klasörde değil.
- Hata mesajının ekran görüntüsünü bana at, düzeltirim.
