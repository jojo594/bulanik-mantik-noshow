"""Kural tabanı.

Her kural: EĞER (koşullar, VE ile bağlı) İSE risk = <küme>.
Koşul sözlüğü: değişken adı -> küme adı. VE = min.

Tasarım mantığı:
- Kural 1-9: oran × yanıt tam ızgarası. Her girdi kombinasyonunda en az bir kural
  ateşlensin diye (kapsama garantisi) iskelet bu ikiliden kuruldu; ikisi de no-show'un
  en güçlü iki göstergesi.
- Kural 10-15: ziyaret geçmişi. Yeni müşteride oran bilgisi boş (0 randevudan oran
  çıkmaz), o yüzden yeni müşteri kuralları oranı değil yanıt ve günü kullanır.
- Kural 16-22: randevu ne kadar önceden alındı. Uzun süre = unutma riski.
- Kural 23-25: koruyucu birleşimler (sadık + hızlı yanıt vb.).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Kural:
    no: int
    kosul: dict[str, str]
    sonuc: str  # risk kümesi
    aciklama: str

    def metin(self) -> str:
        from .variables import GIRDILER, RISK

        etiket = {d.ad: d for d in GIRDILER}
        parcalar = [
            f"{etiket[d].etiket.lower()} {etiket[d].kume(k).etiket}" for d, k in self.kosul.items()
        ]
        return f"EĞER {' VE '.join(parcalar)} İSE risk {RISK.kume(self.sonuc).etiket}"


def _k(no, sonuc, aciklama, **kosul):
    return Kural(no, kosul, sonuc, aciklama)


KURALLAR: tuple[Kural, ...] = (
    # Oran × yanıt iskeleti
    _k(1, "cok_yuksek", "Hep gelmeyen ve sessiz kalan müşteri", oran="yuksek", yanit="yok"),
    _k(2, "yuksek", "Geçmişi kötü, yanıtı isteksiz", oran="yuksek", yanit="gec"),
    _k(3, "orta", "Geçmişi kötü ama bu sefer hemen teyit etti", oran="yuksek", yanit="hizli"),
    _k(4, "yuksek", "Ara sıra gelmeyen ve yanıt vermeyen", oran="orta", yanit="yok"),
    _k(5, "orta", "Ara sıra gelmeyen, geç yanıt", oran="orta", yanit="gec"),
    _k(6, "dusuk", "Ara sıra gelmeyen ama hemen teyit etti", oran="orta", yanit="hizli"),
    _k(7, "orta", "Geçmişi temiz ama sessiz", oran="dusuk", yanit="yok"),
    _k(8, "dusuk", "Geçmişi temiz, geç de olsa yanıtladı", oran="dusuk", yanit="gec"),
    _k(9, "dusuk", "Geçmişi temiz, hemen teyit", oran="dusuk", yanit="hizli"),
    # Ziyaret geçmişi
    _k(10, "cok_yuksek", "Tanınmayan müşteri hiç yanıt vermedi", ziyaret="yeni", yanit="yok"),
    _k(11, "yuksek", "Yeni müşteri, uzak tarihe randevu", ziyaret="yeni", gun="uzun"),
    _k(12, "orta", "Yeni müşteri, geç yanıt", ziyaret="yeni", yanit="gec"),
    _k(13, "dusuk", "Yeni müşteri ama yakın tarih ve hızlı teyit", ziyaret="yeni", gun="kisa", yanit="hizli"),
    _k(14, "yuksek", "Çok gelmiş ama gelmeme oranı da yüksek", ziyaret="sadik", oran="yuksek"),
    _k(15, "orta", "Sadık müşteri sessiz kaldı", ziyaret="sadik", yanit="yok"),
    # Kaç gün önceden
    _k(16, "cok_yuksek", "Uzak tarih, yanıt yok", gun="uzun", yanit="yok"),
    _k(17, "orta", "Uzak tarih, geç yanıt", gun="uzun", yanit="gec"),
    _k(18, "cok_yuksek", "Uzak tarih ve kötü geçmiş", gun="uzun", oran="yuksek"),
    _k(19, "yuksek", "Yakın tarih ama kötü geçmiş", gun="kisa", oran="yuksek"),
    _k(20, "dusuk", "Yakın tarih, hızlı teyit", gun="kisa", yanit="hizli"),
    _k(21, "orta", "Orta vadeli randevu, orta geçmiş", gun="orta", oran="orta"),
    _k(22, "orta", "Uzak tarih, temiz geçmiş", gun="uzun", oran="dusuk"),
    # Koruyucu birleşimler
    _k(23, "dusuk", "Sadık ve temiz geçmiş", ziyaret="sadik", oran="dusuk"),
    _k(24, "dusuk", "Düzenli müşteri hızlı teyit etti", ziyaret="duzenli", yanit="hizli"),
    _k(25, "orta", "Düzenli müşteri, orta geçmiş", ziyaret="duzenli", oran="orta"),
)


if __name__ == "__main__":
    for k in KURALLAR:
        print(f"R{k.no:02d}  {k.metin()}")
