"""Dönem projesi raporunu üretir: rapor/Bulanik_Mantik_Donem_Projesi_Raporu.docx

Kapak, ders klasöründeki LAB5_Rapor.docx'ten alınır ("LAB RAPORU" -> "DÖNEM PROJESİ RAPORU").
Gövde biçimi lab raporlarıyla aynıdır (Times New Roman; başlık 14/12 punto kalın,
metin 12 punto iki yana yaslı, şekil yazısı 10 punto italik).
Tablolardaki sayılar results/ altındaki CSV'lerden okunur.

Önce: uv run python experiments/run_all.py && uv run python experiments/duyarlilik.py
      && uv run python experiments/yuzeyler.py && uv run python experiments/ornek_sekil.py
Çalıştırma: uv run python rapor/rapor_olustur.py
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402

from src.data_gen import HIZMETLER  # noqa: E402
from src.rules import KURALLAR  # noqa: E402
from src.variables import GIRDILER, RISK  # noqa: E402

KAPAK = Path.home() / "Desktop/lectures_2026_guz/fuzzyLogic/LAB5_Rapor.docx"
CIKTI = ROOT / "rapor" / "Bulanik_Mantik_Donem_Projesi_Raporu.docx"
FIG = ROOT / "figures"
RES = ROOT / "results"
FONT = "Times New Roman"

# ------------------------------------------------------------------ yardımcılar


def virgul(x, d=1):
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def _font(run, size, bold=False, italic=False, mono=False):
    ad = "Courier New" if mono else FONT
    run.font.name = ad
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), ad)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)


def _ppr(p, keep_next=False, page_break=False, outline=None):
    ppr = p._p.get_or_add_pPr()
    if keep_next:
        ppr.append(OxmlElement("w:keepNext"))
    if page_break:
        ppr.append(OxmlElement("w:pageBreakBefore"))
    if outline is not None:
        o = OxmlElement("w:outlineLvl")
        o.set(qn("w:val"), str(outline))
        ppr.append(o)


class Rapor:
    def __init__(self, doc):
        self.doc = doc
        self.sekil = 0
        self.tablo = 0

    def _p(self):
        return self.doc.add_paragraph()

    def h1(self, metin, sayfa=False):
        p = self._p()
        _ppr(p, keep_next=True, page_break=sayfa, outline=0)
        p.paragraph_format.space_before = Pt(18 if not sayfa else 0)
        p.paragraph_format.space_after = Pt(8)
        _font(p.add_run(metin), 14, bold=True)

    def h2(self, metin):
        p = self._p()
        _ppr(p, keep_next=True, outline=1)
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(6)
        _font(p.add_run(metin), 12, bold=True)

    def h3(self, metin):
        p = self._p()
        _ppr(p, keep_next=True, outline=2)
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        _font(p.add_run(metin), 12, bold=True, italic=True)

    def p(self, metin, italik_ilk=None):
        p = self._p()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        if italik_ilk:
            _font(p.add_run(italik_ilk), 12, italic=True)
        _font(p.add_run(metin), 12)
        return p

    def maddeler(self, liste):
        for m in liste:
            p = self._p()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.45)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.15
            _font(p.add_run("-  " + m), 12)

    def denklem(self, metin):
        p = self._p()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(8)
        _font(p.add_run(metin), 12, italic=True)

    def kod(self, satirlar):
        p = self._p()
        ppr = p._p.get_or_add_pPr()
        ppr.append(OxmlElement("w:keepLines"))
        bdr = OxmlElement("w:pBdr")
        for kenar in ("top", "left", "bottom", "right"):
            e = OxmlElement(f"w:{kenar}")
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), "4")
            e.set(qn("w:space"), "4")
            e.set(qn("w:color"), "BFBFBF")
            bdr.append(e)
        ppr.append(bdr)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "F2F2F2")
        ppr.append(shd)
        p.paragraph_format.left_indent = Cm(0.2)
        p.paragraph_format.right_indent = Cm(0.2)
        p.paragraph_format.space_after = Pt(8)
        for i, s in enumerate(satirlar):
            r = p.add_run(s)
            _font(r, 9, mono=True)
            if i < len(satirlar) - 1:
                r.add_break()

    def sekil_ekle(self, dosya, yazi, genislik=15.5):
        self.sekil += 1
        p = self._p()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _ppr(p, keep_next=True)
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(str(FIG / dosya), width=Cm(genislik))
        c = self._p()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraph_format.space_after = Pt(10)
        _font(c.add_run(f"Şekil {self.sekil}. {yazi}"), 10, italic=True)
        return self.sekil

    def tablo_ekle(self, baslik, basliklar, satirlar, genislikler, hizala=None, kalin_satir=()):
        self.tablo += 1
        c = self._p()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _ppr(c, keep_next=True)
        c.paragraph_format.space_before = Pt(6)
        c.paragraph_format.space_after = Pt(3)
        _font(c.add_run(f"Tablo {self.tablo}. {baslik}"), 10, italic=True)

        t = self.doc.add_table(rows=1 + len(satirlar), cols=len(basliklar))
        tbl = t._tbl
        tpr = tbl.tblPr
        bor = OxmlElement("w:tblBorders")
        for kenar in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{kenar}")
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), "4")
            e.set(qn("w:space"), "0")
            e.set(qn("w:color"), "808080")
            bor.append(e)
        tpr.append(bor)
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), "center")
        tpr.append(jc)
        hizala = hizala or ["l"] * len(basliklar)
        for r_i, satir in enumerate([basliklar, *satirlar]):
            row = t.rows[r_i]
            trpr = row._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit")
            trpr.append(cs)
            if r_i == 0:
                th = OxmlElement("w:tblHeader")
                trpr.append(th)
            for c_i, deger in enumerate(satir):
                cell = row.cells[c_i]
                cell.width = Cm(genislikler[c_i])
                if r_i == 0:
                    shd = OxmlElement("w:shd")
                    shd.set(qn("w:val"), "clear")
                    shd.set(qn("w:color"), "auto")
                    shd.set(qn("w:fill"), "F2F2F2")
                    cell._tc.get_or_add_tcPr().append(shd)
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(0)
                par.paragraph_format.space_before = Pt(0)
                par.alignment = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER,
                                 "r": WD_ALIGN_PARAGRAPH.RIGHT}[hizala[c_i]]
                if r_i < len(satirlar):
                    _ppr(par, keep_next=True)
                _font(par.add_run(str(deger)), 10, bold=(r_i == 0 or (r_i - 1) in kalin_satir))
        # sütun genişlikleri (Word + LibreOffice)
        grid = tbl.tblGrid
        for gc, w in zip(grid.findall(qn("w:gridCol")), genislikler):
            gc.set(qn("w:w"), str(int(w * 567)))
        bosluk = self._p()
        bosluk.paragraph_format.space_after = Pt(4)
        return self.tablo


# ------------------------------------------------------------------ kapak


def kapak_hazirla():
    doc = Document(str(KAPAK))
    body = doc.element.body
    paragraflar = body.findall(qn("w:p"))
    kapak_son = None
    for i, p in enumerate(paragraflar):
        metin = "".join(t.text or "" for t in p.iter(qn("w:t")))
        if metin.strip().startswith("DOÇ. DR."):
            kapak_son = i
            break
    if kapak_son is None:
        raise SystemExit("Kapakta 'DOÇ. DR.' satırı bulunamadı; şablon değişmiş olabilir.")
    sil = False
    for el in list(body):
        if el.tag == qn("w:sectPr"):
            continue
        if sil:
            body.remove(el)
        if el is paragraflar[kapak_son]:
            sil = True

    def degistir(eski, yeni):
        for p in doc.paragraphs:
            if p.text.strip() == eski:
                ilk = p.runs[0]
                ilk.text = yeni
                for r in p.runs[1:]:
                    r.text = ""
                return
        raise SystemExit(f"Kapakta '{eski}' bulunamadı.")

    degistir("LAB RAPORU", "DÖNEM PROJESİ RAPORU")
    degistir("LAB 5", "RANDEVU NO-SHOW RİSK MOTORU")

    # silinen lab görsellerinin ilişkilerini temizle (kapak logosu kalır)
    xml = doc.element.xml
    for rid, rel in list(doc.part.rels.items()):
        if "image" in rel.reltype and f'"{rid}"' not in xml:
            del doc.part.rels[rid]
    return doc


# ------------------------------------------------------------------ içerik


def yaz(r: Rapor):
    k = pd.read_csv(RES / "karsilastirma.csv")
    tohum = pd.read_csv(RES / "duyarlilik_tohum.csv")
    esik = json.loads((RES / "esikler.json").read_text())
    kk = k.set_index("Yöntem")

    def ts(ad, s="sabit"):
        return virgul(kk.loc[ad, f"Tasarruf, {s} eşik (%)"])

    C, CE, BI, MO, SU = ("Crisp (oran > %30)", "Mamdani · centroid", "Mamdani · bisector",
                         "Mamdani · MOM", "Sugeno (1. derece)")

    # ---------------- ÖZET
    r.h1("ÖZET", sayfa=True)
    r.p("Bu projede bir kuaför ya da güzellik salonundaki randevunun gelmeme (no-show) riskini 0 ile 100 arasında "
        "puanlayan bir bulanık çıkarım sistemi kurdum. Sistem dört bilgiye bakıyor: müşterinin geçmiş gelmeme oranı, "
        "randevunun kaç gün önceden alındığı, hatırlatma mesajına kaç saatte yanıt verildiği ve müşterinin daha önce "
        "kaç kez geldiği. Çıkan puan dört aksiyondan birine çevriliyor: tek hatırlatma, çift hatırlatma, telefonla "
        "teyit veya kapora.")
    r.p("Aynı 25 kurallık kural tabanı üzerinde Mamdani çıkarımını üç durulaştırma yöntemiyle (centroid, bisector, "
        "MOM) ve birinci derece Sugeno çıkarımını çalıştırdım. Hepsini salonların elle uyguladığı tek eşikli bir "
        "kuralla karşılaştırdım: geçmiş gelmeme oranı %30'dan büyükse müşteri riskli. Değerlendirme için 5.000 "
        "randevuluk sentetik bir veri ürettim. Puanı aksiyona çeviren eşikleri iki kulvarda denedim: elle seçilmiş "
        "sabit eşikler (30/55/75) ve eğitim verisinden kaybı en aza indirecek şekilde ayarlanmış eşikler.")
    r.p(f"1.500 randevuluk test kümesinde bulanık sistemlerin AUC değeri {virgul(kk.loc[MO,'AUC'],3)} ile "
        f"{virgul(kk.loc[SU,'AUC'],3)} arasında, crisp kuralınki {virgul(kk.loc[C,'AUC'],3)} çıktı. Boş koltuk "
        f"kaybındaki azalma sabit eşikte crisp kural için %{ts(C)}, Mamdani/centroid için %{ts(CE)} oldu. Ayarlı "
        f"eşikte bu değerler %{ts(C,'ayarlı')} ve %{ts(CE,'ayarlı')}'e çıktı. Herkesi telefonla aramak gibi tek tip "
        f"bir politika %{ts('Herkese telefon')} sağladığı için bulanık sistem bu politikayı yalnızca ayarlı eşikle "
        "geçebildi. Sonuçlar 10 farklı rastgele tohumda aynı sırayı korudu.")
    r.p("Anahtar kelimeler: bulanık çıkarım, Mamdani, Sugeno, durulaştırma, randevu gelmeme riski, eşik ayarı.")

    # ---------------- 1 GİRİŞ
    r.h1("1. GİRİŞ", sayfa=True)
    r.p("Randevuyla çalışan bir salonda gelmeyen müşteri, o saat için ayrılmış koltuğun ve personelin boşa geçmesi "
        "demek. Salon o saati çoğu zaman başka birine veremiyor, yani hizmet ücreti tamamen kayboluyor. Bunu azaltmanın "
        "bilinen yolları hatırlatma mesajı, teyit araması ve kapora. Ama her birinin bir bedeli var. Herkesten kapora "
        "istersen düzenli gelen müşteriyi kaçırırsın, kimseye bir şey yapmazsan koltuk boş kalır.")
    r.p("Konuyu seçmemin bir sebebi, bir güzellik salonu için randevu ve müşteri yönetim yazılımı geliştiriyor olmam. "
        "O yazılıma gelmemeleri azaltan bir özellik eklemeyi düşünüyordum, bu proje o özelliğin çekirdeği oldu.")
    r.p("Salonlarda pratikte verilen karar genelde tek bir eşiğe dayanıyor: bu müşteri sık sık gelmiyor, ondan kapora "
        "alalım. Böyle bir kuralın iki sorunu var. Birincisi sınır keskin. Geçmiş gelmeme oranı %29 olan müşteri "
        "güvenli, %31 olan riskli sayılıyor, oysa ikisi neredeyse aynı davranıyor. İkincisi kural tek bilgiye bakıyor. "
        "Randevuyu 20 gün önceden alıp hatırlatmaya hiç yanıt vermeyen yeni bir müşterinin geçmiş oranı 0 olduğu için "
        "kural onu güvenli kabul ediyor.")
    r.p("Bulanık mantık bu iki soruna doğrudan uyuyor. Her girdi birden fazla kümeye kısmen ait olabildiği için "
        "sınırlar yumuşuyor, kurallar da birkaç bilgiyi aynı anda kullanabiliyor. Bölüm 2'de sistemin tasarımını, "
        "Bölüm 3'te deney düzenini, Bölüm 4'te bulguları anlatıyorum. Bulguları iki kulvarda veriyorum (sabit eşik ve "
        "ayarlı eşik) ve her kulvarda aynı dört karşılaştırmayı yapıyorum. Bölüm 5'te sınırlılıkları, Bölüm 6'da "
        "sonucu yazdım.")

    # ---------------- 2 TASARIM
    r.h1("2. SİSTEMİN TASARIMI", sayfa=True)
    r.h2("2.1. Girdi ve Çıkış Değişkenleri")
    r.p("Sistemin dört girdisi ve bir çıkışı var. Girdileri seçerken iki şeye baktım: salonun randevu yazılımında "
        "zaten tutulan bilgiler olmaları ve her birinin gelmeme davranışıyla makul bir ilişkisinin olması. Hatırlatma "
        "yanıt süresinde üst sınırı 48 saat aldım ve hiç yanıt vermeyen müşteriyi bu değere koydum. Her girdi üç, "
        "çıkış dört kümeye ayrılıyor. Üyelik fonksiyonları üçgen (tri) ve yamuk (trap) biçiminde, parametreleri "
        "Tablo 1'de.")

    def kume_metin(d):
        return "; ".join(f"{k.etiket} {k.tip}({', '.join(f'{v:g}' for v in k.parametre)})" for k in d.kumeler)

    birim = {"oran": "0-100 %", "gun": "0-30 gün", "yanit": "0-48 saat", "ziyaret": "0-20 ziyaret", "risk": "0-100 puan"}
    r.tablo_ekle("Girdi ve çıkış değişkenlerinin üyelik fonksiyonları",
                 ["Değişken", "Evren", "Kümeler ve parametreler"],
                 [[d.etiket, birim[d.ad], kume_metin(d)] for d in (*GIRDILER, RISK)],
                 [4.2, 2.4, 9.4])
    r.sekil_ekle("uyelik_fonksiyonlari.png", "Girdi ve çıkış değişkenlerinin üyelik fonksiyonları", 13.5)
    r.p("Komşu kümeler arasında boşluk yok, evrenin her noktası en az bir kümeye sıfırdan büyük derecede ait. "
        "Kesişim noktalarındaki üyelik derecesi ise 0,17 ile 0,33 arasında, yani 0,5'in altında kalıyor. En düşük "
        "kesişimler hızlı/geç yanıt ve yeni/düzenli müşteri arasında. Kesişimlerin tam 0,5'te olduğu bir alternatifi "
        "(Ruspini bölüntüsü) de denedim, sonucu Bölüm 4.4'te.")

    r.h2("2.2. Kural Tabanı")
    r.p("25 kural yazdım. Her kural iki veya üç koşulu VE ile bağlıyor ve risk kümelerinden birine "
        "bağlanıyor. Kuralları dört grupta düşündüm. İlk dokuz kural geçmiş oran ile yanıt süresinin tam ızgarası, bu "
        "ikisi gelmemenin en güçlü iki göstergesi olduğu için iskeleti onlardan kurdum. Bu ızgara sayesinde hangi girdi "
        "gelirse gelsin en az bir kural ateşleniyor. Bunu dört girdinin 3'er kümesinden çıkan 81 köşe kombinasyonunun "
        "hepsinde denedim, ateşlenmeyen kombinasyon çıkmadı.")
    r.p("R10-R15 ziyaret geçmişine bakıyor. Yeni bir müşterinin geçmiş randevusu olmadığı için gelmeme oranı bir şey "
        "söylemiyor, o yüzden yeni müşteri kuralları oran yerine yanıt süresini ve randevu gününü kullanıyor. R16-R22 "
        "randevunun ne kadar önceden alındığına bakıyor, uzak tarihli randevu daha kolay unutuluyor. Son üç kural "
        "koruyucu: sadık veya düzenli bir müşterinin temiz davranışı riski aşağı çekiyor. Kuralların tamamı Tablo 2'de.")

    kisa = {"oran": "oran", "gun": "gün", "yanit": "yanıt", "ziyaret": "ziyaret"}
    ad = {d.ad: d for d in GIRDILER}
    satir = []
    for kr in KURALLAR:
        kosul = " VE ".join(f"{kisa[v]} {ad[v].kume(c).etiket}" for v, c in kr.kosul.items())
        satir.append([f"R{kr.no}", kosul, RISK.kume(kr.sonuc).etiket, kr.aciklama])
    r.tablo_ekle("Kural tabanı (25 kural)", ["No", "Eğer", "İse risk", "Gerekçe"], satir,
                 [1.1, 6.0, 2.1, 6.8], ["c", "l", "l", "l"])

    r.h2("2.3. Mamdani Çıkarımı")
    r.p("Mamdani çıkarımını dört adımda kurdum. Önce her girdi değeri kendi kümelerine üyelik derecelerine çevriliyor "
        "(bulanıklaştırma). Sonra her kuralın ateşleme gücü, koşullarındaki üyelik derecelerinin en küçüğü olarak "
        "hesaplanıyor:")
    r.denklem("w_i = min( μ_A1(x1), μ_A2(x2), ... )")
    r.p("Her kural kendi çıkış kümesini bu güçte kırpıyor (min implikasyonu) ve kırpılmış kümeler maksimum ile "
        "birleştiriliyor:")
    r.denklem("μ_B'(z) = max_i [ min( w_i, μ_Bi(z) ) ]")
    r.p("Son adımda birleşik küme tek bir sayıya indiriliyor (durulaştırma, Bölüm 2.4). Bu adımları scikit-fuzzy'nin "
        "hazır kontrol modülünü kullanmadan elle yazdım. Kütüphaneden yalnızca üyelik fonksiyonlarını ve "
        "durulaştırma formüllerini aldım. Böylece her ara adımı (üyelik dereceleri, ateşleme güçleri, kırpılmış "
        "kümeler) dışarı alıp gösterebildim.")
    r.p("Sistemin nasıl çalıştığını bir örnekle anlatayım. Ayşe adında bir müşteri düşünelim: geçmiş gelmeme oranı "
        "%35, randevuyu 20 gün önceden almış, hatırlatmaya 20 saatte yanıt vermiş ve daha önce 1 kez gelmiş. "
        "Bulanıklaştırmada oran \"orta\" kümesine 1,00, gün \"uzun\" kümesine 1,00, ziyaret \"yeni\" kümesine 1,00 "
        "derecede ait. Yanıt süresi ise iki kümeye birden kısmen ait: \"geç\" 0,33 ve \"yok\" 0,11. Klasik bir "
        "sistemde 20 saat ya geç sayılır ya sayılmaz, burada ikisinin arasında bir yerde duruyor.")
    r.p("Bu girdilerle 7 kural ateşleniyor. En güçlüsü R11 (yeni müşteri, uzak tarih), gücü 1,00. R5, R12 ve R17 "
        "0,33 ile, R4, R10 ve R16 0,11 ile ateşleniyor. Böylece \"yüksek\" kümesi 1,00 seviyesinde, \"orta\" 0,33, "
        "\"çok yüksek\" 0,11 seviyesinde kırpılıyor, \"düşük\" hiç ateşlenmiyor. Birleşik küme Şekil 2'de.")
    r.sekil_ekle("ornek_ayse.png", "Ayşe örneğinde kırpılmış çıkış kümeleri, birleşik küme ve üç durulaştırma noktası",
                 15.5)

    r.h2("2.4. Durulaştırma Yöntemleri")
    r.p("Üç durulaştırma yöntemini karşılaştırdım. Centroid, birleşik kümenin ağırlık merkezini alıyor:")
    r.denklem("z* = ∫ z · μ(z) dz / ∫ μ(z) dz")
    r.p("Bisector, kümenin altındaki alanı iki eşit parçaya bölen noktayı veriyor. MOM (mean of maximum) ise üyeliğin "
        "en yüksek olduğu noktaların ortalaması. Ayşe için centroid 59,2, bisector 63,1, MOM 68,0 çıkıyor (Şekil 2). "
        "Üçü de sabit eşiklerle \"telefonla teyit\" bandına düşüyor. MOM yalnızca tepeye baktığı için \"orta\" ve "
        "\"çok yüksek\" kümelerinden gelen katkıyı tamamen görmezden geliyor. Bu da onu diğer ikisinden daha sert "
        "yapıyor.")

    r.h2("2.5. Birinci Derece Sugeno")
    r.p("Sugeno modelinde öncül kısım Mamdani ile aynı: aynı kurallar, aynı üyelik fonksiyonları, aynı min-VE. Fark "
        "sonuç kısmında. Her kural bir küme yerine girdilerin doğrusal bir fonksiyonunu üretiyor ve çıkış bunların "
        "ateşleme gücüyle ağırlıklı ortalaması oluyor:")
    r.denklem("z_i = a0 + a1·oran + a2·gün + a3·yanıt + a4·ziyaret")
    r.denklem("risk = Σ w_i z_i / Σ w_i")
    r.p("Bu yüzden Sugeno'da ayrı bir durulaştırma adımı yok. 25 kuralın 5'er katsayısı, toplam 125 parametre, var. "
        "Bunları elle vermek yerine eğitim verisinden en küçük kareler yöntemiyle öğrendim. Bu, ANFIS'in sonuç "
        "parametrelerini öğrendiği adımla aynı [4]. Hedef olarak gelmedi × 100 kullandım. Girdileri önce 0-1 aralığına "
        "ölçekledim. Az veri gören kuralların saçma katsayılar almaması için ridge cezası (λ = 5) ekledim. Bu ceza "
        "katsayıları, her kuralın kendi çıkış kümesinin tepe değerine (10, 40, 68, 90) eşit olduğu sıfırıncı derece "
        "başlangıca doğru çekiyor. Ayşe için Sugeno 43,8 veriyor.")

    r.h2("2.6. Crisp Karşılaştırma Kuralı")
    r.p("Karşılaştırma için salonların bugün elle yaptığı şeyi kodladım: geçmiş gelmeme oranı %30'dan büyükse puan "
        "100, değilse 0. Ayşe'nin oranı %35 olduğu için bu kural ona 100 veriyor.")

    # ---------------- 3 DENEY DÜZENİ
    r.h1("3. DENEY DÜZENİ", sayfa=True)
    r.h2("3.1. Sentetik Veri")
    r.p("Elimde etiketli gerçek salon verisi olmadığı için 5.000 randevuluk sentetik bir veri ürettim. Alanları "
        "geliştirdiğim salon yazılımının veri yapısına göre seçtim: hizmet, ücret, randevunun kaç gün önceden "
        "alındığı, hatırlatma yanıtı ve müşterinin geçmişi. Tüm rastgele sayılar sabit bir tohumla (SEED = 42) "
        "üretiliyor, yani sonuçlar her çalıştırmada aynı çıkıyor.")
    r.p("Her müşterinin gözlenmeyen bir güvenilmezlik eğilimi var, bunu z ~ N(0, 1) ile modelledim. z hem geçmişi, "
        "hem yanıt davranışını, hem de bu randevuya gelip gelmemeyi etkiliyor. Bulanık sistem z'yi göremiyor, "
        "sadece dört girdiyi görüyor. Gerçek hayatta da durum böyle. Üreticinin ayrıntıları:")
    r.maddeler([
        "Müşterilerin %22'si yeni (geçmiş randevusu yok). Diğerlerinin geçmiş randevu sayısı 1 + NegBin(2; 0,25), "
        "en fazla 30. Geçmişte gelmediği randevu sayısı Binom(n, σ(−1,9 + z)).",
        "Önceki ziyaret, geçmişte gelinen randevu sayısı (en fazla 20). Gelmeme oranı, gelinmeyen / geçmiş randevu.",
        "Randevuların %40'ı 0-3 gün önceden alınıyor, kalanı ortalaması 9 gün olan üstel dağılımdan (en fazla 30).",
        "Hatırlatmaya hiç yanıt vermeme olasılığı σ(−1,6 + 0,8z + 0,04·gün). Yanıt verenlerin süresi ortalaması "
        "3·e^(0,45z) saat olan üstel dağılımdan.",
        "Gelmeme etiketi gizli bir lojistik modelden çekiliyor. Modelde z, randevu gününün doyuma ulaşan etkisi, "
        "yanıtsızlık, geç yanıt, yeni müşteri, 10'dan fazla ziyaret ve \"uzak tarih ve yanıt yok\" etkileşimi var.",
    ])
    hz = [[h, f"{u:,}".replace(",", "."), f"%{int(round(o*100))}"] for h, u, o in HIZMETLER]
    r.tablo_ekle("Sentetik veride hizmetler, ücretleri ve payları", ["Hizmet", "Ücret (TL)", "Pay"], hz,
                 [4.5, 3.0, 2.5], ["l", "r", "r"])
    r.p("Bu ayarlarla verideki gelmeme oranı %21,1 çıktı. Veriyi gelmeme oranını koruyarak %70 eğitim (3.500) ve "
        "%30 test (1.500) olarak ayırdım. Gizli modeli kurallara bakarak yazmadım, kuralları da gizli modele bakarak "
        "yazmadım. Ama ikisini de ben yazdım, o yüzden sonuçlar bu modelin varsayımlarına bağlı. Bunu Bölüm 5'te "
        "tekrar ele alıyorum.")

    r.h2("3.2. Aksiyonlar ve Maliyet Modeli")
    r.p("Bir yöntemin iyi olup olmadığını sadece \"riskliyi ne kadar iyi buldu\" diye ölçmek yetmiyor. Salonun asıl "
        "derdi para. O yüzden her randevu için beklenen kaybı hesapladım:")
    r.denklem("Kayıp = p · (1 − r) · u + c")
    r.p("Burada p gelmeme olasılığı, u hizmet ücreti, r aksiyonun gelmemeyi göreli olarak azaltma oranı, c ise "
        "aksiyonun randevu başına maliyeti. Aksiyonların değerleri Tablo 4'te. Bu sayılar ölçülmüş değil, benim "
        "tahminim. Kapora maliyetini şöyle düşündüm: kapora istenen müşterilerin yaklaşık %5'i salonu bırakır, bir "
        "müşterinin salona toplam değeri yaklaşık 3.000 TL, ikisinin çarpımı 150 TL. Telefonun 20 TL'si personelin "
        "birkaç dakikasını ve işin bölünmesini temsil ediyor.")
    r.tablo_ekle("Aksiyonların etkisi ve maliyeti (varsayım)", ["Aksiyon", "Gelmemeyi azaltma (r)", "Maliyet (c)"],
                 [["Tek hatırlatma", "-", "0 TL"], ["Çift hatırlatma", "%15", "0 TL"],
                  ["Telefonla teyit", "%35", "20 TL"], ["Kapora veya yedek randevu", "%60", "150 TL"]],
                 [5.5, 4.0, 3.0], ["l", "c", "c"])
    r.p("Bu modelde doğru aksiyon müşteriye göre değişiyor. Gelmeme olasılığı %10 olan bir fön müşterisi (300 TL) "
        "için en ucuz seçenek çift hatırlatma: 0,085 × 300 = 25,5 TL. Telefon 39,5 TL, kapora 162 TL tutuyor. "
        "Olasılığı %40 olan bir keratin müşterisinde (2.500 TL) ise en ucuzu kapora: 0,16 × 2.500 + 150 = 550 TL, "
        "telefonda 670 TL, hiçbir şey yapmazsa 1.000 TL.")

    r.h2("3.3. İki Kulvar: Sabit Eşik ve Ayarlı Eşik")
    r.p("Bulanık sistemin verdiği puan bir şey yapmıyor, onu aksiyona bir cetvel çeviriyor. Cetvelin çizgileri üç "
        "eşik: t1'in altı tek hatırlatma, t1 ile t2 arası çift hatırlatma, t2 ile t3 arası telefon, t3 ve üstü kapora. "
        "Bu eşikleri iki şekilde belirledim ve iki yolu da bütün raporda yan yana tuttum.")
    r.p("Birinci kulvar sabit eşik: 30, 55 ve 75. Bunları planlama aşamasında makul göründükleri için elle seçtim, "
        "herhangi bir maliyet hesabına dayanmıyorlar. İkinci kulvar ayarlı eşik. Burada her yöntem için olası bütün "
        "eşik üçlülerini 2,5 puan adımla denedim (t1 ≤ t2 ≤ t3, 0 ile 100 arası, 12.341 üçlü). Eğitim kümesinde "
        "toplam kaybı en düşük yapan üçlüyü seçtim. Eğitimde gizli olasılık yerine gerçekleşen etiketleri "
        "kullandım, çünkü gerçek bir salonun elinde olan bilgi bu. Seçilen eşikleri sistemin görmediği test kümesinde "
        "ölçtüm. Her yöntemin bulunan eşikleri Tablo 5'te.")
    sira = [C, CE, BI, MO, SU]
    r.tablo_ekle("Eğitim kümesinde ayarlanan eşikler", ["Yöntem", "t1", "t2", "t3"],
                 [[y, *[virgul(t, 1) for t in esik[y]]] for y in sira], [5.5, 2.0, 2.0, 2.0],
                 ["l", "c", "c", "c"])
    r.p("Bütün yöntemlerde t1 = 0 çıktı, yani tek hatırlatma hiç kullanılmıyor. Çift hatırlatmayı bedava kabul "
        "ettiğim için bu beklenen bir şey. Crisp kuralın eşikleri (0/0/2,5) ise şu anlama geliyor: riskli "
        "müşteriden kapora al, geri kalan herkesi telefonla ara.")

    r.h2("3.4. Karşılaştırma Noktaları ve Ölçütler")
    r.p("Yöntemleri birbirleriyle karşılaştırmanın yanında dört tek tip politikayla ve bir tavanla da "
        "karşılaştırdım. Tek tip politikalar herkese aynı aksiyonu uyguluyor: herkese tek hatırlatma, çift "
        "hatırlatma, telefon ve kapora. Tavan ise kâhin dediğim politika. Kâhin her randevunun gerçek gelmeme "
        "olasılığını biliyor ve her randevuya en ucuz aksiyonu seçiyor. Hiçbir yöntem bunu geçemez.")
    r.p("Üç ölçüt kullandım. AUC, yöntemin gelmeyeni gelenden ne kadar iyi ayırdığını gösteriyor [6]. Brier skoru "
        "tahmin edilen olasılığın isabetini ölçüyor [7]. Bulanık puanlar olasılık olmadığı için önce eğitim kümesinde "
        "puanı olasılığa çeviren bir lojistik regresyon kurdum, Brier'i ondan sonra hesapladım. Asıl ölçüt ise beklenen "
        "kayıp. Bunu \"herkese tek hatırlatma\" politikasına göre yüzde tasarruf olarak verdim. Referans kayıp test "
        f"kümesinde {virgul(kk.loc['Herkese tek hatırlatma','Kayıp, sabit eşik (TL)'],0)} TL.")

    # ---------------- 4 BULGULAR
    r.h1("4. BULGULAR", sayfa=True)
    r.h2("4.1. Ayırma Gücü")
    r.p("AUC ve Brier eşiğe bağlı değil, bu yüzden onları iki kulvardan önce veriyorum (Tablo 6).")
    r.tablo_ekle("Test kümesinde ayırma gücü (n = 1.500)", ["Yöntem", "AUC", "Brier (kalibre)"],
                 [[y, virgul(kk.loc[y, "AUC"], 3), virgul(kk.loc[y, "Brier (kalibre)"], 4)] for y in sira],
                 [5.5, 2.5, 3.0], ["l", "c", "c"], kalin_satir=(4,))
    r.p(f"Bulanık yöntemlerin hepsi crisp kuralı açık farkla geçiyor. Crisp kuralın AUC'si "
        f"{virgul(kk.loc[C,'AUC'],3)}, yani rastgele tahminden (0,5) çok az iyi. En iyi ayıran Sugeno "
        f"({virgul(kk.loc[SU,'AUC'],3)}). Bunun sebebi büyük ihtimalle katsayılarının veriden öğrenilmiş olması. "
        f"Mamdani'de centroid ve bisector neredeyse aynı ({virgul(kk.loc[CE,'AUC'],3)}), MOM biraz geride "
        f"({virgul(kk.loc[MO,'AUC'],3)}). MOM birçok farklı müşteriye aynı tepe değerini veriyor: 1.500 test randevusunda "
        "yalnızca 76 farklı puan üretiyor, centroid 290. Bu yüzden puanları daha az ayrışıyor. ROC eğrileri Şekil 3'te.")
    r.sekil_ekle("roc.png", "Test kümesinde ROC eğrileri", 11.0)
    r.p("Farkın nereden geldiği kontrol yüzeylerinde görülüyor (Şekil 4). Gelmeme oranı ve yanıt süresi taranıp "
        "diğer iki girdi verinin medyanında (gün = 3, ziyaret = 4) sabit tutulduğunda, crisp kural oran %30'da tek "
        "bir duvardan ibaret. Yanıt süresi ne olursa olsun puan değişmiyor. Mamdani yüzeyi ise iki girdiyle birlikte "
        "kademeli yükseliyor. Geçmişi temiz olup hatırlatmaya hiç yanıt vermeyen müşteri crisp kuralda 0 alırken "
        "Mamdani'de 40 civarına çıkıyor. Üç girdi çiftinin üç yöntemdeki yüzeyleri figures/kontrol_yuzeyleri.png "
        "dosyasında.")
    r.sekil_ekle("yuzey_oran_yanit.png", "Gelmeme oranı ve yanıt süresine göre kontrol yüzeyleri: crisp kural ve "
                 "Mamdani (centroid)", 15.5)

    satirlar = []
    for y in ["Herkese tek hatırlatma", "Herkese çift hatırlatma", "Herkese telefon", "Herkese kapora"]:
        satirlar.append([y, "%" + ts(y), "-"])
    for y in sira:
        satirlar.append([y, "%" + ts(y), "%" + ts(y, "ayarlı")])
    satirlar.append(["Kâhin (tavan)", "%" + ts("Kâhin (gerçek olasılığı bilir)"), "-"])
    r.h2("4.2. Birinci Kulvar: Sabit Eşik (30/55/75)")
    tno = r.tablo_ekle("Test kümesinde kayıptaki azalma, iki kulvar (referans: herkese tek hatırlatma)",
                       ["Politika veya yöntem", "Sabit eşik", "Ayarlı eşik"], satirlar, [6.5, 3.0, 3.0],
                       ["l", "r", "r"])
    r.p(f"İki kulvarın sonuçları Tablo {tno}'da birlikte. Bu bölümde ilk sütunu, Bölüm 4.3'te ikinci sütunu "
        "yorumluyorum.")
    r.h3("4.2.1. Crisp ve Bulanık")
    r.p(f"Sabit eşikle crisp kural kaybı yalnızca %{ts(C)} azaltıyor, Mamdani/centroid %{ts(CE)}. Crisp kuralın "
        "puanı 0 veya 100 olduğu için bu eşiklerle iki aksiyondan birini seçebiliyor: tek hatırlatma veya kapora. "
        "Oranı %30'un üstündeki herkese 150 TL'lik kapora gidiyor, bunun kazandırdığı ile kaybettirdiği neredeyse "
        "birbirini götürüyor. Bulanık sistem ise aradaki iki aksiyonu da kullanabiliyor.")
    r.h3("4.2.2. Mamdani ve Sugeno")
    r.p(f"Burada ters bir sonuç var. Sugeno en iyi ayıran yöntem olmasına rağmen sabit eşikte kaybı %{ts(SU)} "
        f"azaltıyor, centroid'in (%{ts(CE)}) gerisinde. Sebep puan ölçeği. Sugeno gerçek etikete göre eğitildiği "
        "için puanı olasılığa yakın. Test kümesindeki medyanı 12, centroid'inki 21. Elle seçilen 30/55/75 eşikleri "
        "Mamdani'nin ölçeğine göre konduğu için Sugeno riskli müşteriyi doğru sıralasa bile puanı eşiği geçmiyor ve "
        "telefon veya kapora önerilmiyor.")
    r.h3("4.2.3. Durulaştırma Yöntemleri")
    r.p(f"Centroid %{ts(CE)}, bisector %{ts(BI)}, MOM %{ts(MO)}. Centroid ile bisector birbirine yakın, çünkü ikisi "
        "de birleşik kümenin tamamına bakıyor. MOM sadece tepeye baktığı için puanları uçlara itiyor ve sabit "
        "eşiklerle en kötü sonucu veriyor.")
    r.h3("4.2.4. Tek Tip Politikalar ve Kâhin")
    r.p(f"Bu kulvarın asıl dersi burada. Herkese çift hatırlatma göndermek tek başına %{ts('Herkese çift hatırlatma')} "
        f"sağlıyor, bu da sabit eşikli bulanık yöntemlerin hepsinden fazla. Herkesi telefonla aramak "
        f"%{ts('Herkese telefon')} sağlıyor. Kâhin %{ts('Kâhin (gerçek olasılığı bilir)')}. Sebebi, sabit eşiklerle "
        "müşterilerin yaklaşık üçte ikisinin (centroid'de %69) 30'un altında kalıp tek hatırlatma alması. Oysa maliyet modelinde çift "
        "hatırlatma bedava, telefon da ortalama müşteride kârlı. Yani sabit eşikli sistem riskli müşteriyi doğru "
        "buluyor ama çok az kişiye bir şey yapıyor. Herkesten kapora istemek ise kaybı "
        f"%{ts('Herkese kapora').replace('−','')} artırıyor.")

    r.h2("4.3. İkinci Kulvar: Ayarlı Eşik")
    r.sekil_ekle("esik_ayari.png", "Sabit ve ayarlı eşikle test kümesinde kayıptaki azalma", 13.0)
    r.h3("4.3.1. Crisp ve Bulanık")
    r.p(f"Eşikler ayarlanınca crisp kural %{ts(C,'ayarlı')}'e, Mamdani/centroid %{ts(CE,'ayarlı')}'e çıkıyor. "
        "Fark yaklaşık 9 puan ve sabit kulvardakiyle aynı büyüklükte. Crisp kuralın ayarlı hali aslında \"herkesi "
        "ara, riskliden kapora al\" politikası. Bulanık sistemin üstünlüğü eşik seçimine bağlı değil.")
    r.h3("4.3.2. Mamdani ve Sugeno")
    r.p(f"Sabit kulvardaki ters sonuç burada kayboluyor. Sugeno kendi ölçeğine uygun eşiklerle (0/15/77,5) "
        f"%{ts(SU,'ayarlı')} ile en iyi sonucu veriyor, centroid %{ts(CE,'ayarlı')}. Demek ki Sugeno'nun sabit "
        "kulvardaki zayıflığı modelin kendisinden değil, puanının elle konmuş eşiklerle uyuşmamasından geliyordu.")
    r.h3("4.3.3. Durulaştırma Yöntemleri")
    r.p(f"Centroid %{ts(CE,'ayarlı')}, bisector %{ts(BI,'ayarlı')}, MOM %{ts(MO,'ayarlı')}. Sabit kulvarda 2 "
        "puanı bulan fark 0,2 puana iniyor. Her yöntem kendi eşiklerini bulunca durulaştırma seçiminin maliyete "
        "etkisi neredeyse kalmıyor. MOM'un eşiklerinin (0/12,5/95) diğerlerinden çok farklı olması da puanlarını "
        "uçlara ittiğini doğruluyor.")
    r.h3("4.3.4. Tek Tip Politikalar ve Kâhin")
    tel = kk.loc["Herkese telefon", "Tasarruf, sabit eşik (%)"]
    kah = kk.loc["Kâhin (gerçek olasılığı bilir)", "Tasarruf, sabit eşik (%)"]
    ce_a = kk.loc[CE, "Tasarruf, ayarlı eşik (%)"]
    su_a = kk.loc[SU, "Tasarruf, ayarlı eşik (%)"]
    r.p(f"Ayarlı eşikle bulanık yöntemler herkesi telefonla aramayı geçiyor: %{virgul(tel)} yerine "
        f"%{virgul(ce_a)}-{virgul(su_a)}. Bu, telefon politikası ile kâhin arasındaki açığın "
        f"%{virgul(100*(ce_a-tel)/(kah-tel),0)}-{virgul(100*(su_a-tel)/(kah-tel),0)} kadarını kapatmak demek. "
        "Fark büyük değil ama bu kulvarda bulanık sistem \"neden herkesi aramıyorsun\" sorusuna cevap verebiliyor. "
        "Kazanç, düşük riskli müşterilere yapılmayan aramalardan ve en riskli küçük gruptan alınan kaporadan geliyor.")

    r.h2("4.4. Duyarlılık Analizi")
    r.p("Sonuçların tek bir rastlantıya veya tek bir varsayıma bağlı olup olmadığını dört şekilde sınadım.")
    r.p("Tohum. Veriyi 10 farklı tohumla (0-9) yeniden üretip her birinde bütün deneyi tekrarladım. Ortalama ve "
        "standart sapmalar Tablo 8'de. Sıralama hiçbir tohumda değişmedi, standart sapmalar 1,4 puanın altında. "
        "Aynı tohumlarda herkese çift hatırlatma %15,0, herkese telefon %21,5 ± 0,5, kâhin %29,6 ± 0,8 çıktı.",
                italik_ilk=None)
    ts_ = tohum.set_index("Yöntem")
    r.tablo_ekle("10 tohumda ortalama ± standart sapma",
                 ["Yöntem", "AUC", "Tasarruf, sabit eşik", "Tasarruf, ayarlı eşik"],
                 [[y, f"{virgul(ts_.loc[y,'AUC ort'],3)} ± {virgul(ts_.loc[y,'AUC ss'],3)}",
                   f"%{virgul(ts_.loc[y,'Tasarruf (%) ort'])} ± {virgul(ts_.loc[y,'Tasarruf (%) ss'])}",
                   f"%{virgul(ts_.loc[y,'Tasarruf, ayarlı eşik (%) ort'])} ± "
                   f"{virgul(ts_.loc[y,'Tasarruf, ayarlı eşik (%) ss'])}"] for y in sira],
                 [5.0, 3.2, 3.6, 3.6], ["l", "c", "c", "c"])
    r.p("Kapora maliyeti. 150 TL'lik kapora maliyetini 50 ile 300 TL arasında değiştirdim (Şekil 7, sabit eşik). "
        "Mamdani/centroid her değerde crisp kuralı geçiyor ve en az etkilenen yöntem o (%16,2'den %12,1'e). MOM çok "
        "etkileniyor (%19,6'dan %2,0'a), çünkü puanlarını uçlara itip birçok müşteriyi kapora bandına sokuyor. Crisp "
        "kural yaklaşık 165 TL'nin üstünde kaybı artırmaya başlıyor. Herkesten kapora almak ise ancak kapora "
        "maliyeti yaklaşık 87 TL'nin altındaysa kârlı.")
    r.sekil_ekle("duyarlilik_kapora.png", "Kapora maliyetine göre kayıptaki azalma (sabit eşik)", 13.0)
    r.p("Telefon maliyeti. Telefonu 20 yerine 40 TL kabul etseydim, randevu başına ortalama referans kayıp 145 TL "
        "olduğu için herkese telefon politikası yaklaşık 14 puan kaybederek %7 civarına düşerdi. Yani tek tip "
        "politikaların gücü büyük ölçüde benim telefon varsayımımdan geliyor. Aksiyon pahalılaştıkça kimin "
        "aranacağını seçmek daha değerli hale geliyor.")
    r.p("Üyelik fonksiyonları. Onaylı parametreler yerine kesişimlerin 0,5'te olduğu Ruspini bölüntüsünü [5] "
        "kullandım. Aynı çekirdekleri koruyup eğimleri komşu çekirdekler arasına yaydım, böylece her noktada üyelikler "
        "toplamı 1 oldu. Centroid'de AUC 0,761'den 0,766'ya, sabit eşikte tasarruf %14,6'dan %15,3'e, ayarlı eşikte "
        "%23,5'ten %23,7'ye çıktı. Sugeno'da AUC 0,783'e yükseldi ama tasarruf iki kulvarda da biraz düştü. Fark "
        "küçük olduğu için onaylı parametreleri korudum.")

    # ---------------- 5 TARTIŞMA
    r.h1("5. TARTIŞMA VE SINIRLILIKLAR", sayfa=True)
    r.p("En büyük sınırlılık verinin sentetik olması. Gizli modeli kurallardan bağımsız yazmaya çalıştım ama "
        "gelmemeyi neyin etkilediğine dair aynı sezgiler ikisinde de var. Gerçek bir salonun verisinde ilişkiler "
        "daha gürültülü olabilir, örneğin hatırlatma yanıtı o kadar güçlü bir gösterge çıkmayabilir. Sonuçların "
        "mutlak değerlerinden çok yöntemlerin sıralamasına güveniyorum, sıralama da 10 tohumda değişmedi.")
    r.p("İkinci sınırlılık maliyet varsayımları. Aksiyonların etkisi ve maliyeti ölçülmedi. Bölüm 4.4'te telefon "
        "maliyetinin tek tip politikaların ne kadar güçlü göründüğünü belirlediğini gösterdim. Bu sayılar bir "
        "salondan alınacak gerçek rakamlarla (bir teyit araması kaç dakika sürüyor, kapora istenen müşterinin kaçı "
        "geri geliyor) değiştirilmeli.")
    r.p("Üçüncüsü, risk puanı hizmet ücretine bakmıyor. Bölüm 3.2'deki örnekte aynı aksiyonun fön müşterisinde "
        "zarar, keratin müşterisinde kâr ettiğini gördük. Bulanık sistemin çıktısını ücretle birleştirip aksiyonu "
        "beklenen kayba göre seçmek bir sonraki adım olabilir.")
    r.p("Son olarak eşik ayarı etiketli veri istiyor. Yeni açılan bir salonda bu veri yok. Pratikte sabit eşiklerle "
        "başlayıp birkaç ay veri biriktikten sonra eşikleri ayarlamak mantıklı görünüyor. İki kulvarı ayrı ayrı "
        "raporlamamın bir sebebi de bu: ikisi de gerçek hayatta karşılığı olan durumlar.")

    # ---------------- 6 SONUÇ
    r.h1("6. SONUÇ")
    r.p("Randevu gelmeme riskini puanlayan, 4 girdili ve 25 kurallı bir bulanık çıkarım sistemi kurdum. Mamdani "
        "(üç durulaştırma) ve birinci derece Sugeno ile çalıştırıp tek eşikli crisp kuralla, tek tip politikalarla "
        "ve kâhinle karşılaştırdım.")
    r.p("Her iki kulvarda da bulanık sistem crisp kuralı açık farkla geçti. AUC 0,56'dan 0,74-0,77'ye çıktı, kayıptaki "
        "azalma yaklaşık 9-13 puan arttı. Bu sonuç 10 tohumda ve 50-300 TL arasındaki bütün kapora maliyetlerinde "
        "korundu.")
    r.p("Eşik seçimi, yöntem seçiminden daha çok fark yarattı. Sabit eşikte yöntemler arasında 3 puanlık fark "
        "vardı ve hiçbiri herkesi telefonla aramayı geçemedi. Ayarlı eşikte dört bulanık yöntem %23,3-24,0 arasında "
        "buluştu ve hepsi telefon politikasını geçti. Puanı aksiyona bağlayan cetvel, puanı üreten modelden daha "
        "az önemli değil.")
    r.p("Python kodu, deney betikleri, interaktif demo ve bu raporu üreten betik proje klasöründe. Bütün sonuçlar "
        "Ek A'daki komutlarla yeniden üretilebiliyor.")

    # ---------------- KAYNAKLAR
    r.h1("KAYNAKLAR", sayfa=True)
    for i, kay in enumerate([
        "Zadeh, L. A. (1965). Fuzzy sets. Information and Control, 8(3), 338-353.",
        "Mamdani, E. H., & Assilian, S. (1975). An experiment in linguistic synthesis with a fuzzy logic controller. "
        "International Journal of Man-Machine Studies, 7(1), 1-13.",
        "Takagi, T., & Sugeno, M. (1985). Fuzzy identification of systems and its applications to modeling and "
        "control. IEEE Transactions on Systems, Man, and Cybernetics, SMC-15(1), 116-132.",
        "Jang, J.-S. R. (1993). ANFIS: Adaptive-network-based fuzzy inference system. IEEE Transactions on Systems, "
        "Man, and Cybernetics, 23(3), 665-685.",
        "Ruspini, E. H. (1969). A new approach to clustering. Information and Control, 15(1), 22-32.",
        "Hanley, J. A., & McNeil, B. J. (1982). The meaning and use of the area under a receiver operating "
        "characteristic (ROC) curve. Radiology, 143(1), 29-36.",
        "Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. Monthly Weather Review, "
        "78(1), 1-3.",
        "scikit-fuzzy: Fuzzy logic toolkit for SciPy. https://github.com/scikit-fuzzy/scikit-fuzzy",
    ], 1):
        p = r._p()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        p.paragraph_format.space_after = Pt(4)
        _font(p.add_run(f"[{i}] {kay}"), 11)

    # ---------------- EK
    r.h1("EK A. KOD VE ÇALIŞTIRMA")
    r.p("Proje Python ile yazıldı, ortam uv ile yönetiliyor. Dosyaların görevleri:")
    r.maddeler([
        "src/variables.py: girdi ve çıkış değişkenleri, üyelik fonksiyonları, Ruspini alternatifi",
        "src/rules.py: 25 kural",
        "src/mamdani.py: Mamdani çıkarımı ve üç durulaştırma (ara adımları dışarı veren sürüm)",
        "src/hizli.py: aynı Mamdani'nin vektörel sürümü (deneylerde kullanılıyor)",
        "src/sugeno.py: birinci derece Sugeno ve en küçük kareler ile eğitim",
        "src/baseline.py: crisp kural",
        "src/data_gen.py: sentetik veri üreteci",
        "src/degerlendirme.py: maliyet modeli ve eşik ayarı",
        "experiments/: karşılaştırma, duyarlılık, kontrol yüzeyi ve örnek şekil betikleri",
        "demo/app.py: Streamlit demosu",
    ])
    r.kod([
        "uv run python experiments/run_all.py       # ana karşılaştırma, iki kulvar",
        "uv run python experiments/duyarlilik.py    # tohum, kapora, üyelik, eşik",
        "uv run python experiments/yuzeyler.py      # kontrol yüzeyleri",
        "uv run python experiments/ornek_sekil.py   # Ayşe örneği",
        "uv run python rapor/rapor_olustur.py       # bu rapor",
        "uv run streamlit run demo/app.py           # interaktif demo",
    ])


PPR_SIRA = ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr",
            "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap",
            "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid",
            "spacing", "ind", "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc", "textDirection",
            "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr", "pPrChange"]
TBLPR_SIRA = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize",
              "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook",
              "tblCaption", "tblDescription", "tblPrChange"]


def sirala(doc):
    """pPr ve tblPr çocuklarını OOXML şemasının istediği sıraya koyar (Word sırayı önemsiyor)."""
    def yerel(el):
        return el.tag.split("}")[-1]
    for liste, etiket in ((PPR_SIRA, "w:pPr"), (TBLPR_SIRA, "w:tblPr")):
        for pr in doc.element.body.iter(qn(etiket)):
            cocuklar = list(pr)
            cocuklar.sort(key=lambda e: liste.index(yerel(e)) if yerel(e) in liste else len(liste))
            for c in cocuklar:
                pr.remove(c)
                pr.append(c)


def main():
    doc = kapak_hazirla()
    yaz(Rapor(doc))
    sirala(doc)
    CIKTI.parent.mkdir(exist_ok=True)
    doc.save(str(CIKTI))
    print("Yazıldı:", CIKTI)


if __name__ == "__main__":
    main()
