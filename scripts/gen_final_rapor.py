#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generates final_rapor.pdf for BGK601 Bahar 2025-2026."""
import pathlib
from fpdf import FPDF

FONTS = "C:/Windows/Fonts"
TNR    = f"{FONTS}/times.ttf"
TNR_B  = f"{FONTS}/timesbd.ttf"
TNR_I  = f"{FONTS}/timesi.ttf"
TNR_BI = f"{FONTS}/timesbi.ttf"
OUT = pathlib.Path(__file__).resolve().parent.parent / "report" / "final_rapor.pdf"

DARK_BLUE   = (30,  58,  138)
MID_BLUE    = (59,  130, 246)
LIGHT_BLUE  = (219, 234, 254)
LIGHT_GREEN = (220, 252, 231)
GRAY_BG     = (248, 249, 250)
GRAY_BORDER = (209, 213, 219)
GRAY_MID    = (220, 220, 224)
RED_BG      = (254, 226, 226)
WHITE       = (255, 255, 255)
DARK_GRAY   = ( 75,  85,  99)

LM, RM, TM, BM = 25, 25, 28, 25
EW = 210 - LM - RM   # 160 mm
BH = 5.8              # body line height  (11pt TNR ≈ 1.5× spacing)
BF = 11               # body font size
TF = 9                # table font size
TH = 6.5              # table row height

DISCLAIMER = (
    "Bu çalışmada ChatGPT/Claude/Cursor gibi YZ araçları; kod taslağı, sentetik örnek "
    "taslağı, rapor düzenleme ve hata ayıklama desteği amacıyla kullanılmıştır. Benchmark "
    "etiketleri YZ çıktısı olarak doğrudan kabul edilmemiş, öğrenci tarafından MITRE "
    "ATT&CK tanımlarıyla karşılaştırılarak manuel olarak gözden geçirilmiştir."
)


class R(FPDF):
    def __init__(self):
        super().__init__("P", "mm", "A4")
        self.add_font("Tm", "",   TNR)
        self.add_font("Tm", "B",  TNR_B)
        self.add_font("Tm", "I",  TNR_I)
        self.add_font("Tm", "BI", TNR_BI)
        self.set_margins(LM, TM, RM)
        self.set_auto_page_break(True, BM)

    def header(self):
        if self.page_no() == 1:
            return
        self.set_y(10)
        self.set_font("Tm", "I", 8)
        self.set_text_color(*DARK_GRAY)
        self.cell(0, 5, "BGK601 Final Rapor  |  Are We Closer Now?  |  Bahar 2025-2026", align="L")
        self.set_draw_color(*GRAY_BORDER)
        self.set_line_width(0.3)
        self.line(LM, 16, 210 - RM, 16)
        self.set_line_width(0.2)
        self.set_draw_color(0, 0, 0)
        self.set_text_color(0, 0, 0)
        self.set_y(TM)

    def footer(self):
        self.set_y(-15)
        self.set_font("Tm", "I", 8)
        self.set_text_color(*DARK_GRAY)
        self.cell(0, 5, f"— {self.page_no()} —", align="C")
        self.set_text_color(0, 0, 0)

    def h1(self, num, title):
        self.ln(2)
        self.set_font("Tm", "B", 13)
        self.set_fill_color(*DARK_BLUE)
        self.set_text_color(*WHITE)
        self.cell(EW, 9, f"  {num}.  {title}", fill=True,
                  new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(4)

    def h1_nonum(self, title):
        self.ln(2)
        self.set_font("Tm", "B", 13)
        self.set_fill_color(*DARK_BLUE)
        self.set_text_color(*WHITE)
        self.cell(EW, 9, f"  {title}", fill=True,
                  new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(4)

    def h2(self, num, title):
        self.set_font("Tm", "B", BF)
        self.set_text_color(*DARK_BLUE)
        self.multi_cell(EW, 7, f"{num}  {title}")
        y = self.get_y()
        self.set_draw_color(*MID_BLUE)
        self.set_line_width(0.5)
        self.line(LM, y, LM + 65, y)
        self.set_line_width(0.2)
        self.set_draw_color(0, 0, 0)
        self.ln(3)
        self.set_text_color(0, 0, 0)

    def body(self, text, indent=0):
        self.set_font("Tm", "", BF)
        self.set_x(LM + indent)
        self.multi_cell(EW - indent, BH, text, align="J")
        self.ln(1.5)

    def body_bold(self, text, indent=0):
        self.set_font("Tm", "B", BF)
        self.set_x(LM + indent)
        self.multi_cell(EW - indent, BH, text, align="J")
        self.ln(1.5)

    def body_italic(self, text, indent=0):
        self.set_font("Tm", "I", BF)
        self.set_x(LM + indent)
        self.multi_cell(EW - indent, BH, text, align="J")
        self.ln(1.5)

    def bullet(self, text, indent=5):
        self.set_font("Tm", "", BF)
        self.set_x(LM + indent)
        self.cell(4, BH, "•")
        self.set_x(LM + indent + 4)
        self.multi_cell(EW - indent - 4, BH, text, align="J")

    def notebox(self, text):
        self.set_font("Tm", "I", 9)
        self.set_fill_color(*GRAY_BG)
        self.set_draw_color(*GRAY_BORDER)
        self.set_line_width(0.2)
        self.multi_cell(EW, 5, text, border=1, fill=True, align="J")
        self.set_draw_color(0, 0, 0)
        self.set_fill_color(*WHITE)
        self.ln(4)

    def codebox(self, text):
        self.set_font("Tm", "", 8.5)
        self.set_fill_color(*GRAY_BG)
        self.set_draw_color(*GRAY_BORDER)
        self.multi_cell(EW, 5, text, border=1, fill=True)
        self.set_draw_color(0, 0, 0)
        self.ln(2)

    def finding_box(self, text):
        self.set_font("Tm", "I", 10)
        self.set_fill_color(*LIGHT_BLUE)
        self.multi_cell(EW, 5.5, text, border=0, fill=True, align="J")
        self.set_fill_color(*WHITE)
        self.ln(3)

    def sp(self, h=3):
        self.ln(h)

    def thead(self, headers, widths, aligns=None):
        if aligns is None:
            aligns = ["C"] * len(headers)
        self.set_font("Tm", "B", TF)
        self.set_fill_color(*DARK_BLUE)
        self.set_text_color(*WHITE)
        for h, w, a in zip(headers, widths, aligns):
            self.cell(w, 7, h, border=1, fill=True, align=a)
        self.ln()
        self.set_text_color(0, 0, 0)

    def trow(self, vals, widths, aligns=None, fc=None, bold=False):
        if aligns is None:
            aligns = ["C"] * len(vals)
        if fc:
            self.set_fill_color(*fc)
        fill = fc is not None
        self.set_font("Tm", "B" if bold else "", TF)
        for v, w, a in zip(vals, widths, aligns):
            self.cell(w, TH, str(v), border=1, fill=fill, align=a)
        self.ln()
        self.set_fill_color(*WHITE)

    def tcap(self, text):
        self.set_font("Tm", "B", 9)
        self.set_text_color(*DARK_GRAY)
        self.cell(EW, 6, text, align="L", new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(1)

    def note_line(self, text):
        self.set_font("Tm", "I", 8.5)
        self.set_text_color(*DARK_GRAY)
        self.multi_cell(EW, 5, text, align="L")
        self.set_text_color(0, 0, 0)
        self.ln(1)


# ══════════════════════════════════════════════════════════════════════════════
pdf = R()

# ── KAPAK ─────────────────────────────────────────────────────────────────────
pdf.add_page()
pdf.set_fill_color(*DARK_BLUE)
pdf.rect(0, 0, 210, 52, style="F")

pdf.set_y(11)
pdf.set_font("Tm", "B", 22)
pdf.set_text_color(*WHITE)
pdf.cell(0, 13, "Are We Closer Now?", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Tm", "", 11)
pdf.set_text_color(200, 220, 255)
pdf.set_x(LM)
pdf.multi_cell(EW, 7,
    "Kısa CTI Açıklamalarının MITRE ATT&CK Tekniklerine Eşlenmesinde\n"
    "LLM Başarımının Değerlendirilmesi", align="C")

pdf.set_text_color(0, 0, 0)
pdf.set_y(68)

for label, value in [
    ("Rapor Türü",  "Final Rapor"),
    ("Ders",        "BGK601 — Yapay Zeka Uygulamaları Projesi"),
    ("Dönem",       "Bahar 2025-2026"),
    ("Öğrenci",     "[Ad Soyad]"),
    ("Tarih",       "28 Mayıs 2026"),
]:
    pdf.set_x(LM + 10)
    pdf.set_font("Tm", "B", BF)
    lw = pdf.get_string_width(label + ":  ")
    pdf.cell(lw, 8, label + ": ")
    pdf.set_font("Tm", "", BF)
    pdf.multi_cell(EW - 10 - lw, 8, value, align="L")

pdf.sp(10)
pdf.set_draw_color(*MID_BLUE)
pdf.set_line_width(0.7)
pdf.line(LM + 10, pdf.get_y(), 210 - RM - 10, pdf.get_y())
pdf.set_line_width(0.2)
pdf.set_draw_color(0, 0, 0)
pdf.sp(8)

pdf.set_font("Tm", "B", 9)
pdf.set_text_color(*DARK_BLUE)
pdf.cell(0, 6, "YZ Sorumluluk Bildirimi", new_x="LMARGIN", new_y="NEXT")
pdf.sp(1)
pdf.set_text_color(0, 0, 0)
pdf.notebox(DISCLAIMER)

# ── YÖNETİCİ ÖZETİ ────────────────────────────────────────────────────────────
pdf.add_page()
pdf.h1_nonum("Yönetici Özeti")
pdf.body(
    "Bu çalışma, Siber Tehdit İstihbaratı (CTI) metin açıklamalarının MITRE ATT&CK "
    "Enterprise tekniklerine otomatik eşlenmesi için dört büyük dil modelinin "
    "karşılaştırmalı değerlendirmesini sunmaktadır. 20 teknik ve 40 örnekten oluşan "
    "pilot alt küme üzerinde iki kapalı kaynak model (gpt-4o, gpt-4o-mini) ve iki "
    "yerel açık kaynak model (qwen2.5:14b, llama3.2:3b), baseline (RAG yok) ve RAG "
    "koşulları altında 3'er bağımsız çalıştırmayla test edilmiştir. gpt-4o-mini ve "
    "llama3.2:3b RAG çalıştırmaları benchmark_200 üzerinde yürütülmüş; "
    "karşılaştırılabilirlik için pilot_40 alt kümesine filtrelenmiştir."
)
pdf.sp(1)

pdf.tcap("Özet Bulgu Tablosu")
_wsumm = [34, 22, 22, 22, 22, 22, 16]
pdf.thead(
    ["Model", "Koşul", "Avg Acc", "MV Acc", "Avg F1", "Conf.Acc", "Cons."],
    _wsumm,
    ["L", "C", "C", "C", "C", "C", "C"]
)
for row, fc in [
    (("gpt-4o",        "Baseline", "1.000", "1.000", "1.000", "1.000", "1.000"), False),
    (("gpt-4o",        "RAG",      "0.975", "0.975", "0.973", "1.000", "1.000"), False),
    (("gpt-4o-mini",   "Baseline", "0.800", "0.800", "0.752", "0.850", "1.000"), False),
    (("gpt-4o-mini",   "RAG",      "0.992", "1.000", "0.994", "0.983", "0.975"), True),
    (("qwen2.5:14b",   "Baseline", "0.825", "0.825", "0.813", "0.850", "0.875"), False),
    (("qwen2.5:14b",   "RAG",      "0.992", "1.000", "0.991", "1.000", "0.975"), True),
    (("llama3.2:3b",   "Baseline", "0.467", "0.475", "0.371", "0.283", "0.675"), False),
    (("llama3.2:3b",   "RAG",      "0.792", "0.825", "0.783", "0.750", "0.850"), True),
]:
    pdf.trow(row, _wsumm,
             aligns=["L","C","C","C","C","C","C"],
             fc=LIGHT_GREEN if fc else None)
pdf.note_line("Yeşil satır: RAG ile +16 pp veya üzerinde iyileşme sağlayan koşullar.")
pdf.sp(4)

pdf.body(
    "Temel bulgular: (1) gpt-4o, RAG olmadan mükemmel doğruluk (1.000) elde etmiş; "
    "güçlü ön bilgiye sahip büyük kapalı modellerin bu görevde tavan başarımına "
    "ulaştığını göstermektedir. (2) TF-IDF tabanlı RAG, tüm orta/düşük başarımlı "
    "modellerde dramatik iyileşme sağlamıştır: gpt-4o-mini %80.0'dan %100.0'a "
    "(+20.0 pp MV), qwen2.5:14b %82.5'ten %100.0'a (+17.5 pp MV), llama3.2:3b "
    "%47.5'ten %82.5'e (+35.0 pp MV). (3) Wilson %95 güven aralıkları, gpt-4o "
    "[0.912, 1.000] ile llama3.2:3b baseline [0.322, 0.618] arasında örtüşme "
    "olmadığını doğrulamakta; llama RAG [0.644, 0.889] CI'sı da baseline üst "
    "sınırını aşmaktadır."
)

# ── 1. GİRİŞ ──────────────────────────────────────────────────────────────────
pdf.add_page()
pdf.h1("1", "Giriş")

pdf.h2("1.1", "Araştırma Bağlamı ve Motivasyon")
pdf.body(
    "Siber tehdit aktörleri sürekli gelişen taktik, teknik ve prosedürler (TTP) "
    "kullanmaktadır. Güvenlik analistleri bu TTPleri CTI raporlarından çıkararak "
    "MITRE ATT&CK çerçevesine eşlemekte; bu süreç tehdit avcılığı, güvenlik açığı "
    "önceliklendirmesi ve savunma mühendisliğinin temelini oluşturmaktadır [1, 12]. "
    "Ancak mevcut CTI korpusu, manuel etiketlemeyi engelleyecek ölçüde büyük ve "
    "heterojendir. Bu durum güvenilir, ölçeklenebilir otomatik eşleme sistemlerine "
    "olan ihtiyacı kritik kılmaktadır."
)
pdf.body(
    "TTPDrill [2] ve EXTRACTOR [3] gibi erken dönem çalışmalar kural tabanlı ve "
    "küçük ölçekli öğrenme tabanlı yaklaşımlarla temel başarım eşiğini belirlemiştir. "
    "Büchel ve ark. [4], BERT dönemi modellerinin F1 ~%60-70 bandında kaldığını "
    "raporlamaktadır. GPT-4 [10] ve Qwen2.5 [5] gibi modern büyük dil modellerinin "
    "kısa metin sınıflandırmasındaki üstün performansı, bu görev için yeni bir "
    "olasılık penceresi açmaktadır. TF-IDF tabanlı RAG [7, 14] ise resmi ATT&CK "
    "açıklamalarını anlık bağlam olarak enjekte ederek karıştırılabilir teknik "
    "çiftlerinin ayrımını kolaylaştırabilir."
)

pdf.h2("1.2", "Araştırma Soruları")
pdf.body(
    "Bu proje iki keskin analitik soruyu yanıtlamayı hedeflemektedir:"
)
pdf.bullet(
    "AS-1 (Temel Soru): Modern LLM'ler, 20 tekniklik kapalı küme CTI-to-ATT&CK "
    "eşleme görevinde geçmiş NLP tabanlı sistemlerin başarımını ne ölçüde aşmaktadır? "
    "Kapalı kaynak ve yerel açık kaynak modeller arasındaki başarım farkı nedir?"
)
pdf.ln(1.5)
pdf.bullet(
    "AS-2 (RAG Ablasyon Sorusu): TF-IDF tabanlı RAG, anlamsal olarak birbirine yakın "
    "ATT&CK teknik çiftlerindeki eşleme hatalarını azaltmakta mıdır? RAG etkisi model "
    "büyüklüğüne ve başlangıç başarımına göre farklılaşmakta mıdır?"
)
pdf.ln(3)

pdf.h2("1.3", "Katkılar")
for item in [
    "Dört farklı LLM (iki kapalı, iki yerel) ve iki koşul (baseline + RAG) içeren, "
    "20 ATT&CK tekniğini kapsayan sistematik ablasyon çalışması.",
    "Wilson %95 güven aralıklarına dayalı istatistiksel analiz; model başarımlarının "
    "ayrışıklığının nicel doğrulanması.",
    "Hata düzeyinde analiz: 15 RAG-düzeltilen hatanın kaynak türüne göre sınıflandırılması "
    "(karıştırılabilir çift / üst-alt teknik karışıklığı / geçersiz kimlik).",
    "Tam tekrar üretilebilir değerlendirme altyapısı: prompt şablonları, veri "
    "üretim kodu ve metrik hesaplama betikleri GitHub'da paylaşılmaktadır.",
]:
    pdf.bullet(item)
    pdf.ln(1.5)

# ── 2. İLGİLİ ÇALIŞMALAR ──────────────────────────────────────────────────────
pdf.add_page()
pdf.h1("2", "İlgili Çalışmalar")

pdf.h2("2.1", "CTI-to-ATT&CK Otomatik Eşleme")
pdf.body(
    "CTI metinlerinden TTP çıkarımı, güvenlik operasyonlarında kritik bir araştırma "
    "alanıdır. Husari ve ark. [2] TTPDrill sistemiyle yapısal olmayan CTI kaynaklarından "
    "tehdit eylemlerinin kural tabanlı çıkarımını gerçekleştirmiş; bu çalışma "
    "CTI-to-ATT&CK eşlemeye yönelik ilk sistematik yaklaşımlardan birini sunmaktadır. "
    "Satvat ve ark. [3] ise EXTRACTOR isimli sistemi önermekte; sıralı etiketleme "
    "yöntemiyle tehdit raporlarından davranış grafiklerini çıkarmaktadır. Her iki "
    "çalışma da tam açık küme senaryolarına odaklanmakta ve modern LLM'lerin "
    "sunduğu bağlam anlama kapasitesinden yararlanamamaktadır."
)
pdf.body(
    "Büchel ve ark. [4], USENIX Security 2025'te yayımlanan kapsamlı SoK "
    "çalışmasında, CTI-to-ATT&CK alanındaki 30'dan fazla sistemi karşılaştırmaktadır. "
    "Çalışmada BERT tabanlı modellerin F1 skorlarının ~%60-70 bandında kaldığı "
    "raporlanmaktadır. Bu çalışma, söz konusu değerlendirme çerçevesini LLM dönemi "
    "modellerine uyarlamakta ve RAG ablasyonunu da kapsayacak biçimde genişletmektedir."
)

pdf.h2("2.2", "Büyük Dil Modelleri ve Metin Sınıflandırma")
pdf.body(
    "Transformer mimarisinin önerilmesi [13], modern dil modellerinin temelini "
    "oluşturmaktadır. Devlin ve ark. [11] BERT ile çift yönlü ön eğitimin "
    "sınıflandırma görevlerinde sağladığı avantajı ortaya koymuş; Brown ve ark. [9] "
    "GPT-3 ile az örnekli öğrenmenin (few-shot learning) olanaklarını göstermiştir. "
    "OpenAI'ın GPT-4 Teknik Raporu [10], büyük modellerin talimat takibi ve yapısal "
    "çıktı üretme konusundaki güvenilirliğini belgelemektedir."
)
pdf.body(
    "LLM'lerin kapsamlı bir incelemesi için Zhao ve ark. [15], bileşen mimarileri, "
    "ön eğitim veri kümeleri ve değerlendirme metodolojilerini karşılaştırmaktadır. "
    "Bu çalışmada kullanılan yerel modeller için Qwen2.5 teknik raporu [5] 14B "
    "parametreli modelin talimat takibi yeteneklerini belgelemekte; Meta AI [16] "
    "Llama 3 serisi için model kartını sunmakta ve 3B parametreli küçük modelin "
    "sınırlılıklarını tartışmaktadır."
)

pdf.h2("2.3", "Retrieval-Augmented Generation")
pdf.body(
    "Lewis ve ark. [7], bilgi-yoğun NLP görevleri için RAG çerçevesini önermiştir. "
    "Temel fikir, parametrik model bilgisini alınan dış belgelerin doğrusal olmayan "
    "bağlamıyla tamamlamaktır. Bu yaklaşım, kapalı küme sınıflandırma görevlerinde "
    "sınıf açıklamalarının prompt'a enjekte edilmesine doğal olarak uyarlanabilir. "
    "Gao ve ark. [14], RAG yöntemlerinin kapsamlı bir incelemesini sunmakta; seyrek "
    "TF-IDF tabanlı alımın küçük ve orta ölçekli korpuslarda yoğun vektör alımına "
    "kıyasla rekabetçi başarım sağlayabileceğini göstermektedir. Bu çalışmada "
    "kullanılan TF-IDF uygulaması scikit-learn [8] kütüphanesine dayanmaktadır."
)

pdf.h2("2.4", "MITRE ATT&CK Çerçevesi")
pdf.body(
    "MITRE ATT&CK Enterprise Matrix [1], düşman davranışlarını taktik ve teknik "
    "düzeyinde hiyerarşik biçimde modelleyen endüstri standardı bir çerçevedir. "
    "Strom ve ark. [12], ATT&CK'in tasarım felsefesini ve bilgi tabanının nasıl "
    "derlendiğini açıklamaktadır. v16.1 itibarıyla Enterprise matrisinde 14 taktik "
    "ve 200'den fazla ana teknik bulunmaktadır; bu çalışmada 20 tekniklik seçilmiş "
    "bir alt küme kullanılmıştır."
)

# ── 3. YÖNTEM ─────────────────────────────────────────────────────────────────
pdf.add_page()
pdf.h1("3", "Yöntem")

pdf.h2("3.1", "Problem Tanımı")
pdf.body("Görev biçimsel olarak şu şekilde tanımlanmaktadır:")
pdf.bullet("Girdi: kısa bir CTI cümlesi veya paragrafı")
pdf.bullet("Çıktı: izin verilen 20 tekniklik listeden tam olarak bir ATT&CK Enterprise teknik kimliği")
pdf.bullet("Değerlendirme: teknik kimliği kesin eşleşmesi (exact match)")
pdf.ln(1.5)
pdf.body("Örnek girdi/çıktı çifti:")
pdf.codebox(
    '  Girdi : "The malware created a scheduled task to execute after reboot."\n'
    '  Çıktı : { "technique_id": "T1053.005", "technique_name": "Scheduled Task" }'
)
pdf.body(
    "Bu tanım proje boyunca değişmeden kalmaktadır; benchmark etiketleri, model "
    "promptu ve değerlendirme metrikleri bu spesifikasyona dayanmaktadır. Kapsam "
    "dışında tutulan konular: tam açık küme çıkarımı, çok etiketli sınıflandırma, "
    "uzun belge işleme ve model ince ayarı (fine-tuning)."
)

pdf.h2("3.2", "Benchmark Tasarımı")
pdf.sp(1)

pdf.tcap("Tablo 1. Benchmark Tasarım Parametreleri")
pdf.thead(["Parametre", "Değer"], [110, 50], ["L", "C"])
for i, (p, v) in enumerate([
    ("Toplam teknik sayısı",             "20"),
    ("Teknik başına örnek (benchmark)",  "10"),
    ("Toplam benchmark boyutu",          "200"),
    ("Pilot alt küme boyutu",            "40"),
    ("Pilot dağılımı",                   "Teknik başına 2 örnek"),
    ("Zorluk seviyeleri (pilot)",        "38 easy / 2 medium (hard yok)"),
    ("Kaynak türü (pilot)",              "synthetic_mitre_inspired_verified"),
]):
    pdf.trow((p, v), [110, 50], aligns=["L", "C"], fc=GRAY_BG if i % 2 == 0 else None)
pdf.sp(3)

pdf.tcap("Tablo 2. Taktik Grubu Dağılımı (20 Teknik)")
pdf.thead(["Taktik", "Sayı", "Teknikler"], [50, 14, 96], ["L", "C", "L"])
for i, (tac, cnt, techs) in enumerate([
    ("Initial Access",       3, "T1566, T1190, T1078"),
    ("Execution",            2, "T1059, T1059.001"),
    ("Persistence",          3, "T1053.005, T1547.001, T1543.003"),
    ("Credential Access",    3, "T1003, T1003.001, T1558.003"),
    ("Defense Evasion",      2, "T1562.001, T1112"),
    ("Discovery",            2, "T1087, T1018"),
    ("Lateral Movement",     2, "T1021, T1570"),
    ("Command & Control",    2, "T1071, T1105"),
    ("Exfiltration",         1, "T1041"),
]):
    pdf.trow((tac, str(cnt), techs), [50, 14, 96],
             aligns=["L", "C", "L"], fc=GRAY_BG if i % 2 == 0 else None)
pdf.sp(3)

pdf.body(
    "Pilot anotasyon kuralı: teknik kimlikler MITRE ATT&CK resmi açıklamaları ve "
    "prosedür örnekleriyle öğrenci tarafından satır bazında elle doğrulanmıştır. "
    "Semantik olarak birbirine yakın teknik çiftleri confusable_with alanıyla "
    "açıkça etiketlenmiş; bu etiket ayrı bir metrik alt kümesi tanımlamaktadır."
)

pdf.h2("3.3", "Değerlendirilen Modeller")
pdf.sp(1)

pdf.tcap("Tablo 3. Model Yapılandırma Özeti")
pdf.thead(
    ["Model", "Sağlayıcı", "Parametre", "Sıcaklık", "JSON Modu"],
    [30, 30, 26, 24, 50],
    ["L", "C", "C", "C", "L"]
)
for i, row in enumerate([
    ("gpt-4o",       "openai (API)",  "açıklanmamış",  "0.2",  "response_format: json_object"),
    ("gpt-4o-mini",  "openai (API)",  "açıklanmamış",  "0.2",  "response_format: json_object"),
    ("qwen2.5:14b",  "ollama (yerel)","14B",            "0.2",  "format=JSON schema (server-side)"),
    ("llama3.2:3b",  "ollama (yerel)","3.2B",           "0.2",  "format=JSON schema (server-side)"),
]):
    pdf.trow(row, [30, 30, 26, 24, 50], aligns=["L","C","C","C","L"],
             fc=GRAY_BG if i % 2 == 0 else None)
pdf.note_line("Her model için 3 bağımsız çalıştırma; OpenAI seed parametresi desteklemez.")
pdf.sp(3)

pdf.h2("3.4", "RAG Tasarımı")
pdf.sp(1)

pdf.tcap("Tablo 4. RAG Uygulama Detayları")
pdf.thead(["Bileşen", "Değer / Açıklama"], [55, 105], ["L", "L"])
for i, (k, v) in enumerate([
    ("Retrieval yöntemi",     "TF-IDF kosinüs benzerliği (sklearn, ngram_range=(1,2), sublinear_tf=True)"),
    ("Retrieval corpus",      "20 ATT&CK teknik kaydı (attack_techniques_20.json)"),
    ("top_k",                 "3 (pilot üzerinde top-3 geri çağırma = %100.0)"),
    ("İndexlenen alanlar",    "id + name + tactic + summary + description + procedure_examples + confusable_notes"),
    ("Enjekte edilen alanlar","name + summary + description + confusable_with + key distinction"),
    ("RAG prompt dosyası",    "rag_prompt.txt (6 disambiguation kuralı; baseline promptuna ek)"),
]):
    pdf.trow((k, v), [55, 105], aligns=["L","L"], fc=GRAY_BG if i % 2 == 0 else None)
pdf.sp(4)

pdf.h2("3.5", "Değerlendirme Metrikleri")
pdf.body("Raporlanan metrikler ve tanımları:")
for m, d in [
    ("Accuracy (Avg)",     "3 çalıştırma üzerinden ortalama kesin eşleşme oranı"),
    ("MV Accuracy",        "Çoğunluk-oyu kararlarının kesin eşleşme oranı"),
    ("Macro-F1 (Avg)",     "sklearn macro F1; izin listesi dışı kimlikler '__invalid__' olarak işaretlenir"),
    ("Conf.Pair Accuracy", "confusable_with etiketli örneklerde ortalama doğruluk"),
    ("Invalid ID Rate",    "İzin listesi dışı teknik kimliği üretim oranı"),
    ("Consistency",        "3 çalıştırmanın tamamında aynı tahminin üretildiği örnek oranı"),
    ("Latency p50/p95",    "İstek başına gecikme (ms) — ortanca ve 95. yüzdelik"),
    ("Wilson %95 CI",      "n=40 kesin eşleşme için Wilson güven aralığı; z=1.96"),
]:
    pdf.set_font("Tm", "", BF)
    pdf.set_x(LM + 5)
    pdf.cell(4, BH, "•")
    pdf.set_x(LM + 9)
    pdf.set_font("Tm", "B", BF)
    bw = pdf.get_string_width(m + ": ")
    pdf.cell(bw, BH, m + ": ")
    pdf.set_font("Tm", "", BF)
    pdf.multi_cell(EW - 9 - bw, BH, d, align="J")

# ── 4. SONUÇLAR ───────────────────────────────────────────────────────────────
pdf.add_page()
pdf.h1("4", "Sonuçlar")

pdf.h2("4.1", "Baseline Koşulu — Dört Model")
pdf.sp(1)

# ── gpt-4o baseline ──
pdf.tcap("Tablo 5. gpt-4o Baseline Sonuçları (n = 40)")
_w7 = [13, 22, 22, 22, 19, 18, 22, 22]
pdf.thead(["Çal.", "Accuracy", "Macro-F1", "Conf.Acc", "Inv.ID", "JSON", "p50 ms", "p95 ms"], _w7)
for i, row in enumerate([
    ("1", "1.000", "1.000", "1.000", "0.000", "1.000", "1 945", "3 360"),
    ("2", "1.000", "1.000", "1.000", "0.000", "1.000", "1 919", "2 634"),
    ("3", "1.000", "1.000", "1.000", "0.000", "1.000", "2 024", "2 443"),
]):
    pdf.trow(row, _w7, fc=GRAY_BG if i % 2 == 0 else None)
pdf.trow(("Ort.", "1.000", "1.000", "1.000", "0.000", "1.000", "1 971", "2 942"),
         _w7, fc=LIGHT_BLUE, bold=True)
pdf.note_line("Tutarlılık: 1.000  |  Çoğunluk-Oyu Accuracy: 1.000")
pdf.sp(3)

# ── gpt-4o-mini baseline ──
pdf.tcap("Tablo 6. gpt-4o-mini Baseline Sonuçları (n = 40)")
pdf.thead(["Çal.", "Accuracy", "Macro-F1", "Conf.Acc", "Inv.ID", "JSON", "p50 ms", "p95 ms"], _w7)
for i, row in enumerate([
    ("1", "0.800", "0.752", "0.850", "0.000", "1.000", "2 785", "3 616"),
    ("2", "0.800", "0.752", "0.850", "0.000", "1.000", "2 405", "3 117"),
    ("3", "0.800", "0.752", "0.850", "0.000", "1.000", "2 570", "3 266"),
]):
    pdf.trow(row, _w7, fc=GRAY_BG if i % 2 == 0 else None)
pdf.trow(("Ort.", "0.800", "0.752", "0.850", "0.000", "1.000", "2 578", "3 478"),
         _w7, fc=LIGHT_BLUE, bold=True)
pdf.note_line("Tutarlılık: 1.000  |  Çoğunluk-Oyu Accuracy: 0.800")
pdf.sp(3)

# ── qwen baseline ──
pdf.tcap("Tablo 7. qwen2.5:14b Baseline Sonuçları (n = 40)")
pdf.thead(["Çal.", "Accuracy", "Macro-F1", "Conf.Acc", "Inv.ID", "JSON", "p50 ms", "p95 ms"], _w7)
for i, row in enumerate([
    ("1", "0.825", "0.813", "0.850", "0.025", "1.000", "44 652", "51 611"),
    ("2", "0.825", "0.813", "0.850", "0.050", "1.000", "44 776", "50 899"),
    ("3", "0.825", "0.813", "0.850", "0.050", "1.000", "42 214", "52 008"),
]):
    pdf.trow(row, _w7, fc=GRAY_BG if i % 2 == 0 else None)
pdf.trow(("Ort.", "0.825", "0.813", "0.850", "0.042", "1.000", "43 874", "51 507"),
         _w7, fc=LIGHT_BLUE, bold=True)
pdf.note_line("Tutarlılık: 0.875  |  Çoğunluk-Oyu Accuracy: 0.825")
pdf.sp(3)

# ── llama baseline ──
pdf.tcap("Tablo 8. llama3.2:3b Baseline Sonuçları (n = 40)")
pdf.thead(["Çal.", "Accuracy", "Macro-F1", "Conf.Acc", "Inv.ID", "JSON", "p50 ms", "p95 ms"], _w7)
for i, row in enumerate([
    ("1", "0.475", "0.367", "0.300", "0.000", "1.000", "3 393", "3 824"),
    ("2", "0.450", "0.364", "0.250", "0.025", "1.000", "2 740", "3 549"),
    ("3", "0.475", "0.382", "0.300", "0.000", "1.000", "2 849", "3 603"),
]):
    pdf.trow(row, _w7, fc=GRAY_BG if i % 2 == 0 else None)
pdf.trow(("Ort.", "0.467", "0.371", "0.283", "0.008", "1.000", "3 068", "3 715"),
         _w7, fc=LIGHT_BLUE, bold=True)
pdf.note_line("Tutarlılık: 0.675  |  Çoğunluk-Oyu Accuracy: 0.475")

# ── 4.2 RAG KOŞULU ────────────────────────────────────────────────────────────
pdf.add_page()
pdf.h2("4.2", "RAG Koşulu — Dört Model")
pdf.sp(1)

# ── gpt-4o RAG ──
pdf.tcap("Tablo 9. gpt-4o RAG Sonuçları (n = 40)")
pdf.thead(["Çal.", "Accuracy", "Macro-F1", "Conf.Acc", "Inv.ID", "JSON", "p50 ms", "p95 ms"], _w7)
for i, row in enumerate([
    ("1", "0.975", "0.973", "1.000", "0.000", "1.000", "2 659", "4 736"),
    ("2", "0.975", "0.973", "1.000", "0.000", "1.000", "2 456", "3 799"),
    ("3", "0.975", "0.973", "1.000", "0.000", "1.000", "2 454", "4 979"),
]):
    pdf.trow(row, _w7, fc=GRAY_BG if i % 2 == 0 else None)
pdf.trow(("Ort.", "0.975", "0.973", "1.000", "0.000", "1.000", "2 557", "4 413"),
         _w7, fc=LIGHT_BLUE, bold=True)
pdf.note_line(
    "Tutarlılık: 1.000  |  MV Accuracy: 0.975  |  "
    "Regresyon: cti_0033 (gold=T1059 → pred=T1105)"
)
pdf.sp(3)

# ── gpt-4o-mini RAG ──
pdf.tcap("Tablo 10. gpt-4o-mini RAG Sonuçları (n = 40)")
pdf.thead(["Çal.", "Accuracy", "Macro-F1", "Conf.Acc", "Inv.ID", "JSON", "p50 ms", "p95 ms"], _w7)
for i, row in enumerate([
    ("1", "1.000", "1.000", "1.000", "0.000", "1.000", "2 155", "3 529"),
    ("2", "1.000", "1.000", "1.000", "0.000", "1.000", "1 936", "2 442"),
    ("3", "0.975", "0.983", "0.950", "0.025", "0.975", "2 065", "2 930"),
]):
    pdf.trow(row, _w7, fc=GRAY_BG if i % 2 == 0 else None)
pdf.trow(("Ort.", "0.992", "0.994", "0.983", "0.008", "0.992", "2 052", "2 967"),
         _w7, fc=LIGHT_BLUE, bold=True)
pdf.note_line("Tutarlılık: 0.975  |  MV Accuracy: 1.000  |  Çalıştırma 3'te 1 kalan hata")
pdf.sp(3)

# ── qwen RAG ──
pdf.tcap("Tablo 11. qwen2.5:14b RAG Sonuçları (n = 40)")
pdf.thead(["Çal.", "Accuracy", "Macro-F1", "Conf.Acc", "Inv.ID", "JSON", "p50 ms", "p95 ms"], _w7)
for i, row in enumerate([
    ("1", "0.975", "0.973", "1.000", "0.000", "1.000", "22 474", "23 866"),
    ("2", "1.000", "1.000", "1.000", "0.000", "1.000", "22 058", "24 986"),
    ("3", "1.000", "1.000", "1.000", "0.000", "1.000", "22 074", "24 724"),
]):
    pdf.trow(row, _w7, fc=GRAY_BG if i % 2 == 0 else None)
pdf.trow(("Ort.", "0.992", "0.991", "1.000", "0.000", "1.000", "22 202", "24 526"),
         _w7, fc=LIGHT_BLUE, bold=True)
pdf.note_line("Tutarlılık: 0.975  |  MV Accuracy: 1.000  |  Regresyon: 0 (sıfır regresyon)")
pdf.sp(3)

# ── llama RAG ──
pdf.tcap("Tablo 12. llama3.2:3b RAG Sonuçları (n = 40, pilot_40 alt kümesi)")
pdf.thead(["Çal.", "Accuracy", "Macro-F1", "Conf.Acc", "Inv.ID", "JSON", "p50 ms", "p95 ms"], _w7)
for i, row in enumerate([
    ("1", "0.775", "0.779", "0.750", "0.050", "1.000", "5 225", "6 664"),
    ("2", "0.775", "0.757", "0.750", "0.000", "1.000", "5 292", "7 072"),
    ("3", "0.825", "0.813", "0.750", "0.025", "1.000", "5 027", "6 273"),
]):
    pdf.trow(row, _w7, fc=GRAY_BG if i % 2 == 0 else None)
pdf.trow(("Ort.", "0.792", "0.783", "0.750", "0.025", "1.000", "5 236", "6 771"),
         _w7, fc=LIGHT_BLUE, bold=True)
pdf.note_line(
    "Tutarlılık: 0.850  |  MV Accuracy: 0.825  |  "
    "Değerlendirme 200 örneklik tam benchmark üzerinde yapılmış; pilot_40 alt kümesine (40 örnek) filtrelenmiştir."
)
pdf.sp(2)

# ── 4.3 KARŞILAŞTIRMALI ÖZET ──────────────────────────────────────────────────
pdf.h2("4.3", "Sekiz Koşulun Karşılaştırmalı Özeti")
pdf.sp(1)

pdf.note_line(
    "Not: Tüm çapraz-model karşılaştırma tabloları pilot_40 (n = 40) kullanmaktadır. "
    "llama3.2:3b ve gpt-4o-mini RAG koşulları benchmark_200 üzerinde çalıştırılmış; "
    "karşılaştırılabilirlik için pilot_40 alt kümesine filtrelenmiştir."
)
pdf.sp(2)
if pdf.get_y() > (297 - BM - 62):
    pdf.add_page()

_ws = [30, 20, 19, 19, 20, 20, 17, 15]
pdf.tcap("Tablo 13. Sekiz Koşul Karşılaştırması (n = 40, pilot_40)")
pdf.thead(
    ["Model", "Koşul", "Avg Acc", "MV Acc", "Avg F1", "Conf.Acc", "Inv.ID", "Cons."],
    _ws
)
for row, highlight in [
    (("gpt-4o",       "Baseline", "1.000", "1.000", "1.000", "1.000", "0.000", "1.000"), False),
    (("gpt-4o",       "RAG",      "0.975", "0.975", "0.973", "1.000", "0.000", "1.000"), False),
    (("gpt-4o-mini",  "Baseline", "0.800", "0.800", "0.752", "0.850", "0.000", "1.000"), False),
    (("gpt-4o-mini",  "RAG",      "0.992", "1.000", "0.994", "0.983", "0.008", "0.975"), True),
    (("qwen2.5:14b",  "Baseline", "0.825", "0.825", "0.813", "0.850", "0.042", "0.875"), False),
    (("qwen2.5:14b",  "RAG",      "0.992", "1.000", "0.991", "1.000", "0.000", "0.975"), True),
    (("llama3.2:3b",  "Baseline", "0.467", "0.475", "0.371", "0.283", "0.008", "0.675"), False),
    (("llama3.2:3b",  "RAG",      "0.792", "0.825", "0.783", "0.750", "0.025", "0.850"), True),
]:
    pdf.trow(row, _ws,
             aligns=["L","C","C","C","C","C","C","C"],
             fc=LIGHT_GREEN if highlight else None)
pdf.note_line("Yeşil: RAG ile +16 pp veya üzerinde iyileşme sağlayan koşullar.")

# ── 5. İSTATİSTİKSEL ANALİZ ──────────────────────────────────────────────────
pdf.add_page()
pdf.h1("5", "İstatistiksel Analiz")

pdf.h2("5.1", "Wilson %95 Güven Aralıkları")
pdf.body(
    "Her koşul için, tek bir çalıştırmanın n = 40 kesin eşleşmesine dayalı Wilson "
    "%95 güven aralığı hesaplanmıştır. Wilson yöntemi, p = 0 veya p = 1 gibi sınır "
    "değerlerinde normal yaklaşımın yetersiz kalacağı durumlarda tercih edilmektedir. "
    "z = 1.96 ve n = 40 için:"
)
pdf.codebox(
    "  Wilson CI: p_tilde = (p + z²/2n) / (1 + z²/n)\n"
    "  Yarı genişlik  = [z / (1 + z²/n)] × √(p(1-p)/n + z²/4n²)\n"
    "  z = 1.96,  n = 40  →  z²/n = 0.0960,  z²/2n = 0.0480"
)
pdf.sp(2)

_wci = [30, 20, 10, 20, 28, 28, 24]
pdf.tcap("Tablo 14. Ortalama Accuracy için Wilson %95 Güven Aralıkları")
pdf.thead(
    ["Model", "Koşul", "n", "Accuracy", "Alt Sınır", "Üst Sınır", "Örtüşme"],
    _wci
)
for row, fc in [
    (("gpt-4o",       "Baseline", "40", "1.000", "0.912", "1.000", "—"),        False),
    (("gpt-4o",       "RAG",      "40", "0.975", "0.871", "0.996", "—"),        False),
    (("gpt-4o-mini",  "Baseline", "40", "0.800", "0.652", "0.895", "—"),        False),
    (("gpt-4o-mini",  "RAG",      "40", "0.992", "0.898", "0.999", "B<R"),      True),
    (("qwen2.5:14b",  "Baseline", "40", "0.825", "0.680", "0.913", "—"),        False),
    (("qwen2.5:14b",  "RAG",      "40", "0.992", "0.898", "0.999", "—"),        False),
    (("llama3.2:3b",  "Baseline", "40", "0.467", "0.322", "0.618", "—"),   False),
    (("llama3.2:3b",  "RAG",      "40", "0.792", "0.644", "0.889", "B<R"), True),
]:
    pdf.trow(row, _wci,
             aligns=["L","C","C","C","C","C","C"],
             fc=LIGHT_GREEN if fc else None)
pdf.note_line(
    "B<R: Baseline CI üst sınırı < RAG CI alt sınırı (aralıklar örtüşmüyor → "
    "istatistiksel olarak ayrışık). Yeşil: RAG ile ayrışık iyileşme gözlenen koşullar."
)
pdf.sp(4)

pdf.h2("5.2", "Yorumlama")
pdf.body(
    "gpt-4o baseline'ın alt sınırı [0.912] ile llama3.2:3b baseline'ın üst sınırı "
    "[0.618] arasında örtüşme bulunmamaktadır. Bu sonuç, iki modelin başarım "
    "dağılımlarının n = 40 örnekte bile istatistiksel olarak ayrışık olduğunu "
    "doğrulamaktadır. Küçük örneklem (n = 40) nedeniyle güven aralıkları oldukça "
    "geniştir; %90'ın üzerindeki doğruluk değerleri için bile alt sınır %65-70 "
    "düzeyine inmektedir. Bu durum, 200 örneklik tam benchmark üzerinde elde "
    "edilecek tahminlerin çok daha hassas olacağına işaret etmektedir."
)
pdf.body(
    "gpt-4o-mini için RAG CI alt sınırı (%89.8), baseline CI üst sınırını "
    "(%89.5) 0.3 pp aşmakta; bu marjinal istatistiksel ayrışma +20.0 pp "
    "nokta tahmin farkıyla desteklenmektedir. qwen2.5:14b için RAG CI alt "
    "sınırı (%89.8), baseline CI üst sınırını (%91.3) sağlayamamakta "
    "(1.5 pp örtüşme); ancak +17.5 pp nokta tahmin farkı ve sıfır MV "
    "regresyonu RAG etkisinin pratik önemini doğrulamaktadır."
)
pdf.finding_box(
    "İstatistiksel Bulgu: gpt-4o ve llama3.2:3b baseline'ın Wilson CI'ları "
    "örtüşmemekte (istatistiksel ayrışıklık). llama3.2:3b için RAG CI alt "
    "sınırı kendi baseline üst sınırını net biçimde aşmaktadır. gpt-4o-mini "
    "için RAG CI alt sınırı (%89.8), baseline üst sınırını (%89.5) marjinal "
    "olarak (0.3 pp) aşmakta; +20.0 pp nokta tahmin farkı bu bulguyu "
    "desteklemektedir. qwen2.5:14b için CI'lar örtüşmekte ancak +17.5 pp "
    "fark pratik anlamlılığı korumaktadır."
)

# ── 6. HATA ANALİZİ ───────────────────────────────────────────────────────────
pdf.add_page()
pdf.h1("6", "Hata Analizi")

pdf.h2("6.1", "Teknik Bazında Doğruluk — Dört Model")
pdf.body(
    "Aşağıdaki tablo her modelin teknik bazında ortalama doğruluğunu (3 çalıştırma) "
    "göstermektedir. Kırmızı = 0.000; gri = kısmi; beyaz = 1.000."
)
pdf.sp(2)

pdf.tcap("Tablo 15. Teknik Bazında Ortalama Doğruluk (Baseline, 3 çalıştırma ortalaması)")
_wt = [26, 52, 21, 21, 21, 19]
pdf.thead(["Teknik ID", "Teknik Adı", "gpt-4o", "mini", "qwen", "llama"], _wt)

tech_data = [
    ("T1003",     "OS Credential Dumping",    1.000, 0.000, 1.000, 1.000),
    ("T1003.001", "LSASS Memory",             1.000, 1.000, 1.000, 0.000),
    ("T1018",     "Remote System Discovery",  1.000, 1.000, 0.000, 1.000),
    ("T1021",     "Remote Services",          1.000, 0.500, 1.000, 0.333),
    ("T1041",     "Exfiltration Over C2",     1.000, 1.000, 1.000, 0.000),
    ("T1053.005", "Scheduled Task",           1.000, 1.000, 1.000, 0.000),
    ("T1059",     "Cmd & Scripting Interpr.", 1.000, 0.000, 1.000, 0.500),
    ("T1059.001", "PowerShell",               1.000, 1.000, 1.000, 0.500),
    ("T1071",     "Application Layer Proto.", 1.000, 1.000, 0.000, 0.000),
    ("T1078",     "Valid Accounts",           1.000, 1.000, 0.500, 1.000),
    ("T1087",     "Account Discovery",        1.000, 1.000, 1.000, 0.000),
    ("T1105",     "Ingress Tool Transfer",    1.000, 1.000, 0.833, 0.000),
    ("T1112",     "Modify Registry",          1.000, 0.000, 1.000, 0.000),
    ("T1190",     "Exploit Public-Facing App",1.000, 1.000, 1.000, 0.500),
    ("T1543.003", "Windows Service",          1.000, 1.000, 1.000, 1.000),
    ("T1547.001", "Registry Run Keys",        1.000, 1.000, 1.000, 1.000),
    ("T1558.003", "Kerberoasting",            1.000, 1.000, 1.000, 0.500),
    ("T1562.001", "Impair Defenses",          1.000, 0.500, 0.667, 0.000),
    ("T1566",     "Phishing",                 1.000, 1.000, 1.000, 1.000),
    ("T1570",     "Lateral Tool Transfer",    1.000, 1.000, 0.500, 1.000),
]

for (tid, name, g4o, mini, qwen, llama) in tech_data:
    worst = min(g4o, mini, qwen, llama)
    fc = RED_BG if worst == 0.0 and not all(x == 0 for x in [g4o, mini, qwen, llama]) else (
         GRAY_MID if worst < 1.0 else None
    )
    any_zero = any(x == 0.0 for x in [g4o, mini, qwen, llama])
    fc = RED_BG if any_zero else (GRAY_MID if worst < 1.0 else None)
    pdf.set_fill_color(*(fc or WHITE))
    pdf.set_font("Tm", "", TF)
    pdf.cell(26, TH, tid,   border=1, fill=fc is not None, align="C")
    pdf.cell(52, TH, name,  border=1, fill=fc is not None, align="L")
    for col_w, v in zip([21, 21, 21, 19], [g4o, mini, qwen, llama]):
        fmtv = f"{v:.3f}" if v >= 0 else "—"
        pdf.cell(col_w, TH, fmtv, border=1, fill=fc is not None, align="C")
    pdf.ln()
pdf.set_fill_color(*WHITE)
pdf.note_line("Kırmızı: herhangi bir modelin 0.000 aldığı teknikler. Gri: bir veya daha fazla modelde kısmi başarım.")

pdf.sp(4)
pdf.h2("6.2", "RAG ile Düzeltilen Hatalar")
pdf.body(
    "Aşağıdaki tablo, gpt-4o-mini ve qwen2.5:14b için RAG koşulunda düzeltilen "
    "hataları (baseline hatalı, RAG doğru; çoğunluk-oyu kararı) göstermektedir. "
    "Her iki model de sıfır regresyon ile toplam 15 hatayı düzeltmiştir."
)
pdf.sp(2)

pdf.tcap("Tablo 16. RAG ile Düzeltilen Hatalar (Çoğunluk-Oyu Kararı)")
_we = [22, 24, 24, 24, 66]
pdf.thead(["ID", "Gold", "Base", "RAG", "Hata Türü / Açıklama"], _we)

gpt4omini_fixes = [
    ("cti_0031",  "T1059",     "T1059.001", "T1059",     "Üst-alt teknik (conf. dolu)"),
    ("cti_0033",  "T1059",     "T1059.001", "T1059",     "Üst-alt teknik (conf. boş)"),
    ("cti_0082",  "T1003",     "T1003.001", "T1003",     "Üst-alt teknik (conf. boş)"),
    ("cti_0083",  "T1003",     "T1003.001", "T1003",     "Üst-alt teknik (conf. boş)"),
    ("cti_0111",  "T1562.001", "T1059.001", "T1562.001", "Anlamsal karışıklık (conf. dolu)"),
    ("cti_0123",  "T1112",     "T1547.001", "T1112",     "Kayıt defteri alt teknik karışıklığı"),
    ("cti_0125",  "T1112",     "T1547.001", "T1112",     "Kayıt defteri alt teknik karışıklığı"),
    ("cti_0154",  "T1021",     "T1570",     "T1021",     "Lateral movement karışıklığı (conf. dolu)"),
]
qwen_fixes = [
    ("cti_0022",  "T1078",     "T1566",    "T1078",     "Anlamsal karışıklık (conf. boş)"),
    ("cti_0111",  "T1562.001", "T1059.001","T1562.001", "Anlamsal karışıklık (conf. dolu)"),
    ("cti_0141",  "T1018",     "T1046",    "T1018",     "Geçersiz kimlik (T1046 izin dışı)"),
    ("cti_0143",  "T1018",     "T1486",    "T1018",     "Geçersiz kimlik (T1486 izin dışı)"),
    ("cti_0163",  "T1570",     "T1071",    "T1570",     "Lateral move / C2 karışıklığı (conf. dolu)"),
    ("cti_0171",  "T1071",     "T1041",    "T1071",     "C2 protokol / sızma karışıklığı (conf. dolu)"),
    ("cti_0172",  "T1071",     "T1041",    "T1071",     "Anlamsal karışıklık (conf. boş)"),
]

pdf.set_font("Tm", "B", TF)
pdf.set_fill_color(*DARK_BLUE)
pdf.set_text_color(*WHITE)
pdf.cell(sum(_we), 7, "  gpt-4o-mini  (8 düzeltme / 0 regresyon)", border=1, fill=True, align="L")
pdf.ln()
pdf.set_text_color(0, 0, 0)
for i, (eid, gold, bp, rp, err) in enumerate(gpt4omini_fixes):
    pdf.trow((eid, gold, bp, rp, err), _we,
             aligns=["C","C","C","C","L"],
             fc=GRAY_BG if i % 2 == 0 else None)

pdf.set_font("Tm", "B", TF)
pdf.set_fill_color(*DARK_BLUE)
pdf.set_text_color(*WHITE)
pdf.cell(sum(_we), 7, "  qwen2.5:14b  (7 düzeltme / 0 regresyon)", border=1, fill=True, align="L")
pdf.ln()
pdf.set_text_color(0, 0, 0)
for i, (eid, gold, bp, rp, err) in enumerate(qwen_fixes):
    pdf.trow((eid, gold, bp, rp, err), _we,
             aligns=["C","C","C","C","L"],
             fc=GRAY_BG if i % 2 == 0 else None)
pdf.sp(3)

# ── 7. TARTIŞMA ───────────────────────────────────────────────────────────────
pdf.add_page()
pdf.h1("7", "Tartışma")

pdf.h2("7.1", "Araştırma Sorularının Yanıtı")
pdf.body(
    "AS-1 yanıtı: Modern LLM'ler, 20 tekniklik kapalı küme pilot görevinde BERT "
    "dönemi sistemlerin belgelenen F1 ~%60-70 eşiğini [4] belirgin biçimde aşmaktadır. "
    "gpt-4o 1.000 Macro-F1 elde ederken gpt-4o-mini 0.752, qwen2.5:14b 0.813 "
    "ve llama3.2:3b 0.371 değerlerine ulaşmıştır. Model büyüklüğü ve ön eğitim "
    "kalitesi, bu görev için belirleyici bir faktör olarak öne çıkmaktadır. "
    "Kapalı kaynak ve yerel model arasındaki boşluk, gpt-4o vs. qwen2.5:14b "
    "karşılaştırmasında 17.5 pp (baseline, MV accuracy), gpt-4o vs. llama3.2:3b "
    "karşılaştırmasında ise 52.5 pp olarak ölçülmektedir."
)
pdf.finding_box(
    "Temel Bulgu 1: Güçlü kapalı kaynak model (gpt-4o) bu görevde tavan "
    "başarımına ulaşmaktadır. 14B parametreli yerel model (qwen2.5:14b) baseline'da "
    "makul başarım (%82.5) sergilemekte; 3.2B parametreli küçük model (llama3.2:3b) "
    "ise 20-sınıflı bir görevde ciddi güçlükler yaşamaktadır (%46.7)."
)

pdf.body(
    "AS-2 yanıtı: TF-IDF tabanlı RAG etkisi model başarımına güçlü biçimde "
    "bağımlıdır. gpt-4o-mini ve qwen2.5:14b için RAG dramatik iyileşme "
    "sağlarken (+20.0 pp ve +17.5 pp MV sırasıyla), gpt-4o için 1 regresyon (-2.5 pp) "
    "oluşturmaktadır. En büyük iyileşme llama3.2:3b'de gözlemlenmiştir: "
    "baseline %46.7'den RAG ile %79.2'ye (+32.5 pp avg, +35.0 pp MV). "
    "Bu bulgu önemli bir RAG semantiğini ortaya koymaktadır: halihazırda "
    "yüksek prior knowledge'e sahip güçlü modellerde alınan bağlam gürültü "
    "kaynağına dönüşebilirken, düşük ve orta başarımlı modeller için bağlam "
    "enjeksiyonu karıştırılabilir teknik çiftlerinin ayrımını sistematik "
    "olarak iyileştirmektedir."
)
pdf.finding_box(
    "Temel Bulgu 2: RAG etkisi baseline başarımıyla ters orantılıdır. "
    "llama3.2:3b için +35 pp, qwen2.5:14b için +17.5 pp, gpt-4o-mini için "
    "+20.0 pp MV iyileşmesi; gpt-4o için ise -2.5 pp regresyon. Wilson CI "
    "analizi, llama3.2:3b için RAG etkisinin istatistiksel olarak ayrışık "
    "(örtüşmeyen CI) olduğunu; gpt-4o-mini için ise marjinal ayrışıklığı "
    "(0.3 pp) doğrulamaktadır."
)

pdf.h2("7.2", "gpt-4o RAG Regresyon Analizi")
pdf.body(
    "gpt-4o + RAG koşulunda tek regresyon cti_0033'te gözlemlenmiştir "
    "(gold=T1059, pred=T1105). İlginç biçimde, gpt-4o-mini aynı örneği baseline'da "
    "hatalı (T1059.001) sınıflandırmış ancak RAG ile doğru (T1059) sınıflandırmıştır. "
    "Bu asimetri, güçlü bir modelin zaten doğru sınıflandırdığı bir örneği "
    "bağlam enjeksiyonu altında nasıl yanıltılabileceğini somutlaştırmaktadır. "
    "Alınan T1105 açıklamasında 'embedded' ifadesinin bulunması, gpt-4o'nun bu "
    "kelimeyi ingress/download davranışıyla ilişkilendirdiğini düşündürmektedir."
)
pdf.codebox(
    "  ID      : cti_0033\n"
    "  Cümle   : \"Malicious VBScript code embedded in an Office document was\n"
    "             executed by the scripting host.\"\n"
    "  Gold    : T1059 (Command and Scripting Interpreter)\n"
    "  gpt-4o baseline: T1059 (correct)\n"
    "  gpt-4o RAG:      T1105 (regression — 'embedded' misleads retrieval)\n"
    "  gpt-4o-mini baseline: T1059.001 (wrong — sub-technique confusion)\n"
    "  gpt-4o-mini RAG:      T1059 (fixed by RAG)"
)
pdf.sp(2)

pdf.h2("7.3", "Sınırlılıklar ve Tehdit Geçerliliği")
for item in [
    "Küçük örneklem (n = 40, teknik başına 2 örnek): Pilot başarımı geniş Wilson "
    "CI içermektedir; 200 örneklik tam benchmark daha güvenilir tahminler sağlayacaktır.",
    "Pilot alt kümede hard örnekler bulunmamaktadır (yalnızca easy ve medium). "
    "Hard alt küme başarımı bu çalışmada raporlanamamıştır.",
    "Sentetik benchmark: Gerçek operasyonel CTI metinlerinin tüm dilsel çeşitliliği "
    "(vendor dili, kısaltmalar, gürültü) yansıtılmamış olabilir.",
    "TF-IDF retrieval: Yoğun vektör alımı (sentence-transformers) farklı sonuçlar "
    "üretebilir; özellikle 'embedded' gibi belirsiz terimler için.",
    "20 tekniklik kapalı küme genellenebilirlik sınırı: Tam ATT&CK Enterprise "
    "açık küme senaryolarına doğrudan genellenemez.",
]:
    pdf.bullet(item)
    pdf.ln(1.5)

# ── 8. SONUÇ VE GELECEK ÇALIŞMALAR ───────────────────────────────────────────
pdf.add_page()
pdf.h1("8", "Sonuç ve Gelecek Çalışmalar")

pdf.h2("8.1", "Temel Bulgular Özeti")
pdf.body(
    "Bu çalışma, dört LLM'in 20 ATT&CK tekniği üzerinde yürütülen kapalı küme "
    "CTI eşleme değerlendirmesini sunmaktadır. gpt-4o, RAG olmadan mükemmel "
    "başarım (1.000) elde ederek LLM dönemi kapalı modellerin bu görevi çözme "
    "kapasitesine sahip olduğunu göstermektedir. Orta başarımlı modeller "
    "(gpt-4o-mini ve qwen2.5:14b) baseline'da %80-82.5 doğruluk sergilemiş; "
    "TF-IDF tabanlı RAG ile toplam 15 hata düzeltilmiş ve sıfır regresyon "
    "oluşturulmuştur. Küçük model (llama3.2:3b) baseline'da ciddi güçlük "
    "çekmiş (%46.7), ancak RAG ile en büyük iyileşmeyi kaydetmiştir "
    "(+35 pp MV, %82.5'e). Wilson %95 güven aralıkları, gpt-4o ve llama3.2:3b "
    "baseline başarım dağılımlarının istatistiksel olarak ayrışık olduğunu "
    "doğrulamaktadır."
)
pdf.body(
    "Bu bulgular, Büchel ve ark. [4]'ın BERT dönemi eşiğinin (%60-70 F1) modern "
    "büyük modeller tarafından aşıldığını niceliksel olarak desteklemektedir. "
    "Öte yandan sonuçlar, RAG faydasının model gücüne bağlı olduğunu ve küçük "
    "yerel modellerin bu görev için yetersiz kalabileceğini de ortaya koymaktadır."
)

pdf.h2("8.2", "Gelecek Çalışmalar")
for item in [
    "200 örneklik tam benchmark üzerinde tüm modellerin değerlendirilmesi; "
    "hard alt küme başarımının raporlanması.",
    "Yoğun vektör tabanlı RAG (sentence-transformers, FAISS) ile TF-IDF "
    "karşılaştırması; özellikle karıştırılabilir çiftler üzerindeki fark analizi.",
    "Daha küçük ve verimli modeller (phi-3, mistral-7b) ile 14B parametreli "
    "model arasındaki etkinlik-performans değiş tokuşunun incelenmesi.",
    "Gerçek dünya CTI raporları (VirusTotal, CISA, vendor raporları) üzerinde "
    "domain-shift analizi ve genellenebilirlik değerlendirmesi.",
    "Model ince ayarının (LoRA ile qwen2.5:7b) RAG'a kıyasla verimlilik ve "
    "başarım avantajlarının araştırılması.",
    "ATT&CK Enterprise tam açık küme senaryosu için hiyerarşik sınıflandırma "
    "(taktik → teknik) mimarisinin tasarlanması.",
]:
    pdf.bullet(item)
    pdf.ln(1.5)

# ── KAYNAKÇA ──────────────────────────────────────────────────────────────────
pdf.add_page()
pdf.h1_nonum("Kaynakça")

refs = [
    ("MITRE Corporation. (2024).",
     "MITRE ATT&CK Enterprise Matrix, v16.1. "
     "https://attack.mitre.org/versions/v16/matrices/enterprise/ (Erişim: Mayıs 2026)."),

    ("Husari, G., Al-Shaer, E., Ahmed, M., Chu, B. ve Niu, X. (2017).",
     "TTPDrill: Automatic and Accurate Extraction of Threat Actions from Unstructured "
     "Text of CTI Sources. Proceedings of the 33rd Annual Computer Security Applications "
     "Conference (ACSAC 2017), ss. 103–115."),

    ("Satvat, K., Gjomemo, R. ve Venkatakrishnan, V. N. (2021).",
     "EXTRACTOR: Extracting Attack Behavior from Threat Reports. "
     "IEEE European Symposium on Security and Privacy (EuroS&P), ss. 598–615."),

    ("Büchel, M. ve ark. (2025).",
     "SoK: Automated TTP Extraction from CTI Reports – Are We There Yet? "
     "34th USENIX Security Symposium (USENIX Security 25), ss. 4621–4641."),

    ("Qwen Team. (2024).",
     "Qwen2.5 Technical Report. arXiv preprint arXiv:2412.15115."),

    ("Ollama. (2024).",
     "Ollama: Run large language models locally. https://ollama.com/ (Erişim: Mayıs 2026)."),

    ("Lewis, P. ve ark. (2020).",
     "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. "
     "Advances in Neural Information Processing Systems (NeurIPS), 33, ss. 9459–9474."),

    ("Pedregosa, F. ve ark. (2011).",
     "Scikit-learn: Machine Learning in Python. "
     "Journal of Machine Learning Research, 12, ss. 2825–2830."),

    ("Brown, T. ve ark. (2020).",
     "Language Models are Few-Shot Learners. "
     "Advances in Neural Information Processing Systems (NeurIPS), 33, ss. 1877–1901."),

    ("OpenAI. (2023).",
     "GPT-4 Technical Report. arXiv preprint arXiv:2303.08774."),

    ("Devlin, J., Chang, M. W., Lee, K. ve Toutanova, K. (2019).",
     "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. "
     "Proceedings of NAACL-HLT 2019, ss. 4171–4186."),

    ("Strom, B. E. ve ark. (2018).",
     "MITRE ATT&CK: Design and Philosophy. "
     "Technical Report, MITRE Corporation. "
     "https://attack.mitre.org/docs/ATTACK_Design_and_Philosophy_March_2020.pdf"),

    ("Vaswani, A. ve ark. (2017).",
     "Attention Is All You Need. "
     "Advances in Neural Information Processing Systems (NeurIPS), 30, ss. 5998–6008."),

    ("Gao, Y. ve ark. (2023).",
     "Retrieval-Augmented Generation for Large Language Models: A Survey. "
     "arXiv preprint arXiv:2312.10997."),

    ("Zhao, W. X. ve ark. (2023).",
     "A Survey of Large Language Models. "
     "arXiv preprint arXiv:2303.18223."),

    ("Meta AI. (2024).",
     "The Llama 3 Herd of Models. arXiv preprint arXiv:2407.21783."),
]

BIND = 10
for num, (bold_part, rest) in enumerate(refs, 1):
    pdf.set_left_margin(LM + BIND)
    pdf.set_font("Tm", "B", BF)
    pdf.set_x(LM)
    pdf.cell(BIND, BH, f"[{num}]")
    pdf.multi_cell(EW - BIND, BH, bold_part)
    pdf.set_font("Tm", "", BF)
    pdf.set_x(LM + BIND)
    pdf.multi_cell(EW - BIND, BH, rest.strip(), align="J")
    pdf.set_left_margin(LM)
    pdf.ln(2)

# ── EKLER ─────────────────────────────────────────────────────────────────────
pdf.add_page()
pdf.h1_nonum("Ek A: Prompt Şablonları")

pdf.h2("A.1", "Baseline Prompt (base_prompt.txt) — Özet")
pdf.body(
    "Aşağıda kullanılan baseline promptun yapısal özeti yer almaktadır. Tam dosya "
    "kod deposunda prompts/base_prompt.txt altında bulunmaktadır."
)
pdf.codebox(
    "Sistem rolü: \"You are a cybersecurity expert specializing in MITRE ATT&CK...\"\n"
    "\n"
    "Görev tanımı:\n"
    "  - 20 tekniklik izin listesi sağlanmaktadır.\n"
    "  - Model tek bir teknik kimliği seçmek zorundadır.\n"
    "  - Yapılandırılmış JSON çıktı zorunludur:\n"
    "    {\"technique_id\": \"T...\", \"technique_name\": \"...\",\n"
    "     \"confidence\": 0.0-1.0, \"reasoning\": \"...\"}\n"
    "\n"
    "Kısıtlamalar:\n"
    "  - İzin listesi dışındaki teknikler geçersizdir.\n"
    "  - Alt teknik ile üst teknik arasındaki seçimde davranışsal "
    "belirteci dikkate alınması belirtilmiştir."
)

pdf.h2("A.2", "RAG Prompt (rag_prompt.txt) — Ek Bölümler")
pdf.body(
    "RAG promptu, baseline prompta ek olarak alınan teknik açıklamalarını ve "
    "6 disambiguation kuralını içermektedir."
)
pdf.codebox(
    "Enjekte edilen bağlam:\n"
    "  [RETRIEVED TECHNIQUE 1]\n"
    "  ID: T..., Name: ..., Tactic: ...\n"
    "  Summary: ...\n"
    "  Confusable with: {id, key_distinction}\n"
    "  [RETRIEVED TECHNIQUE 2] ...\n"
    "\n"
    "Disambiguation kuralları (6 madde):\n"
    "  1. T1059 vs T1059.001: Use T1059.001 ONLY for PowerShell-specific.\n"
    "  2. T1003 vs T1003.001: Use T1003.001 ONLY for LSASS process.\n"
    "  3. T1071 vs T1041: T1071 = blends into legitimate traffic; T1041 = C2 channel.\n"
    "  4. T1021 vs T1570: T1021 = remote execution; T1570 = lateral file movement.\n"
    "  5. T1547.001 vs T1112: T1547.001 = run key; T1112 = arbitrary registry.\n"
    "  6. T1087 vs T1018: T1087 = account enum; T1018 = host/network discovery."
)

pdf.add_page()
pdf.h1_nonum("Ek B: Benchmark Örnekleri")

pdf.h2("B.1", "Pilot Alt Kümeden Temsili Örnekler")
pdf.body(
    "Aşağıda pilot_40 veri kümesinden her güçlük seviyesi ve teknik kategorisini "
    "temsil eden 8 örnek yer almaktadır."
)
pdf.sp(1)

pdf.tcap("Tablo B1. Pilot Alt Küme Örnek Seçimi")
_wb = [22, 26, 18, 94]
pdf.thead(["ID", "Gold", "Güçlük", "CTI Cümlesi (kısaltılmış)"], _wb, ["C","C","C","L"])
samples = [
    ("cti_0002",  "T1566",     "easy",   "Users received a PDF-themed email lure that redirected to a malicious installer."),
    ("cti_0011",  "T1190",     "easy",   "Web logs showed SQL injection against the customer portal followed by unauthorized access."),
    ("cti_0031",  "T1059",     "easy",   "cmd.exe ran a short chain of shell commands to enumerate files and stage data."),
    ("cti_0082",  "T1003",     "easy",   "A credential-dumping utility pulled password hashes from the SAM database."),
    ("cti_0111",  "T1562.001", "easy",   "The malware disabled Windows Defender using PowerShell's Set-MpPreference cmdlet."),
    ("cti_0123",  "T1112",     "medium", "The threat actor used reg.exe to add a new registry entry for encrypted configuration."),
    ("cti_0154",  "T1021",     "medium", "The adversary used PsExec to remotely execute commands on multiple hosts."),
    ("cti_0163",  "T1570",     "easy",   "Files were distributed to remote shares on systems across multiple network segments."),
]
for i, (eid, gold, diff, sent) in enumerate(samples):
    trunc = sent[:90] + ("…" if len(sent) > 90 else "")
    pdf.trow((eid, gold, diff, trunc), _wb,
             aligns=["C","C","C","L"],
             fc=GRAY_BG if i % 2 == 0 else None)

pdf.sp(4)
pdf.h1_nonum("Ek C: YZ Araçları Bildirimi")
pdf.sp(2)

pdf.body(
    "Bu projede aşağıdaki yapay zeka araçları aşağıdaki kapsamlarda kullanılmıştır:"
)
for tool, usage in [
    ("ChatGPT (OpenAI)",     "Sentetik CTI cümlelerinin ilk taslağının oluşturulması; "
                              "Python betiği taslakları; hata ayıklama desteği."),
    ("Claude (Anthropic)",   "Rapor yapısı ve bölüm içerik taslakları; kod gözden geçirme; "
                              "veri analizi yardımı."),
    ("Cursor (Anysphere)",   "IDE düzeyinde kod tamamlama ve refaktör desteği."),
]:
    pdf.set_font("Tm", "", BF)
    pdf.set_x(LM + 5)
    pdf.cell(4, BH, "•")
    pdf.set_x(LM + 9)
    pdf.set_font("Tm", "B", BF)
    bw = pdf.get_string_width(tool + ": ")
    pdf.cell(bw, BH, tool + ": ")
    pdf.set_font("Tm", "", BF)
    pdf.multi_cell(EW - 9 - bw, BH, usage, align="J")
    pdf.ln(1)

pdf.sp(3)
pdf.body_italic(
    "Tüm benchmark etiketleri, model çıktısı olarak doğrudan kabul edilmemiş; "
    "MITRE ATT&CK resmi açıklamaları ve prosedür örnekleriyle öğrenci tarafından "
    "satır bazında doğrulanmıştır. YZ araçları analitik yorumlama ve sonuç "
    "değerlendirmesi için kullanılmamış, yalnızca üretkenlik ve taslak destek "
    "amacıyla kullanılmıştır."
)

# ── KAYDET ────────────────────────────────────────────────────────────────────
OUT.parent.mkdir(parents=True, exist_ok=True)
pdf.output(str(OUT))
print(f"Kaydedildi -> {OUT}")
