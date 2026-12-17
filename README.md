# 📄 Akıllı Belge Tarayıcı

Eğik çekilmiş bir belge fotoğrafında kâğıdı otomatik bulan, perspektifini düzelten ve tarayıcı çıktısına çeviren
**Python + OpenCV** uygulaması (derin öğrenme / hazır model **yok**).

![Demo](demo/demo.gif)

> Görüntü İşleme Teknikleri dersi dönem projesi · Meslek Yüksekokulu · Yapay Zekâ Operatörlüğü Programı

## Kullanılan görüntü işleme yöntemleri

| Adım | OpenCV fonksiyonu | Amaç |
|---|---|---|
| Küçültme | `cv2.resize` (`INTER_AREA`) | Hız, küçük gürültüleri azaltma |
| Gri tonlama | `cv2.cvtColor` | Kenar bulma için tek kanal |
| Gauss bulanıklaştırma (5×5) | `cv2.GaussianBlur` | Sahte kenarları azaltma |
| Canny (75/200) + genişletme | `cv2.Canny`, `cv2.dilate` | Belge sınırlarını bulma |
| Kontur bulma + çokgen yaklaştırma | `cv2.findContours`, `cv2.approxPolyDP` | 4 köşeli belgeyi seçme |
| Perspektif dönüşüm | `cv2.getPerspectiveTransform`, `cv2.warpPerspective` | Eğik belgeyi düzleştirme |
| Adaptif eşikleme | `cv2.adaptiveThreshold` | Siyah-beyaz tarama görünümü |
| Gölge düzeltme (ekstra) | `cv2.dilate`, `cv2.medianBlur`, `cv2.absdiff` | Renkli çıktıda aydınlatmayı eşitleme |

## Özellikler

- Webcam, dosya yükleme veya örnek görüntü ile çalışır
- 3 çıktı modu: **Tarama (siyah-beyaz)**, **Gri tonlama**, **Renkli (gölge düzeltmeli)**
- Canny eşikleri ve Gauss çekirdeği arayüzden ayarlanabilir
- **Ekstra:** otomatik tespit başarısız olursa köşeleri sürgülerle elle ayarlama
- **Ekstra:** PNG ve PDF olarak indirme, tüm ara adımları gösteren panel
- Yalnızca CPU gerekir (GPU yok)

## Kurulum

```bash
git clone https://github.com/KULLANICI_ADI/akilli-belge-tarayici.git
cd akilli-belge-tarayici
python -m venv .venv
# Windows: .venv\Scripts\activate    |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Çalıştırma

```bash
streamlit run app.py
```

Tarayıcıda açılan sayfada soldan kaynağı seçin (dosya / webcam / örnek görüntü).
Yöntemlerin adım adım gösterimi için: `jupyter notebook notebooks/yontemler.ipynb`

## Klasör yapısı

```
akilli-belge-tarayici/
├── README.md
├── requirements.txt
├── app.py                  # Streamlit arayüzü
├── src/
│   ├── on_isleme.py        # küçültme, gri, Gauss, Canny
│   ├── tespit.py           # kontur, 4 köşe, köşe sıralama
│   ├── donusum.py          # perspektif, adaptif eşik, gölge düzeltme
│   ├── tarayici.py         # belge_tara(): tüm adımları birleştirir
│   └── cikti.py            # PNG / PDF çıktısı
├── notebooks/yontemler.ipynb
├── ornek_goruntuler/       # test görüntüleri (+ ornek_uret.py)
├── rapor_gorselleri/       # rapordaki şemalar (sema_uret.py, sonuc_uret.py)
└── demo/demo.gif
```

## Bilinen sınırlar

- Kâğıt ile arka plan rengi çok yakınsa ya da belgenin bir köşesi kadraj dışındaysa otomatik tespit
  yanılabilir (iç tabloyu belge sanabilir). Bu durumda **"Köşeleri elle ayarla"** kullanılır.
- Adaptif eşikte büyük dolu alanların (logo gibi) içi boş çıkabilir; renkli mod bu durumda daha iyidir.
- `demo/demo.gif` işlem hattının adımlarını gösterir; kendi ekran kaydınla değiştirebilirsin.

## Proje sahibi

Ad Soyad:Sami Yusuf  Yönter · Öğrenci No:255815039
