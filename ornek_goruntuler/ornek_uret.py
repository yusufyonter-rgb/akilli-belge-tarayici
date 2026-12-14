"""Test için sentetik (bilgisayarda üretilmiş) belge fotoğrafları oluşturur.

Kullanım:  python ornek_goruntuler/ornek_uret.py
Kendi çektiğin gerçek belge fotoğraflarını da bu klasöre koyabilirsin.
"""
import os
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(42)


def duz_belge(w=850, h=1100):
    """Başlık, metin satırları, tablo ve logo içeren beyaz bir kâğıt (ASCII metin)."""
    kagit = np.full((h, w, 3), 250, np.uint8)
    cv2.putText(kagit, "RAPOR / REPORT", (60, 110), cv2.FONT_HERSHEY_DUPLEX, 1.6, (30, 30, 30), 3)
    cv2.circle(kagit, (730, 95), 45, (160, 90, 30), -1)
    cv2.line(kagit, (60, 140), (790, 140), (30, 30, 30), 2)
    satirlar = ["Goruntu Isleme Teknikleri - Donem Projesi",
                "Konu: Akilli Belge Tarayici",
                "Bu belge perspektif donusum testi icin",
                "uretilmistir. Satirlar duz okunmalidir.",
                "OpenCV ile kenar, kontur ve esikleme."]
    for i, s in enumerate(satirlar):
        cv2.putText(kagit, s, (60, 210 + i * 55), cv2.FONT_HERSHEY_SIMPLEX, 0.95, (40, 40, 40), 2)
    for r in range(5):  # tablo
        for c in range(3):
            cv2.rectangle(kagit, (60 + c * 243, 540 + r * 60), (60 + (c + 1) * 243, 600 + r * 60), (60, 60, 60), 2)
            cv2.putText(kagit, f"{r*3+c+1:02d}", (120 + c * 243, 580 + r * 60), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (40, 40, 140), 2)
    for i in range(6):
        cv2.putText(kagit, "Lorem ipsum dolor sit amet, consectetur.", (60, 920 + i * 30),
                    cv2.FONT_HERSHEY_PLAIN, 1.6, (50, 50, 50), 1)
    return kagit


def masa(w, h, taban, ton):
    """Dokulu (gürültülü) masa arka planı."""
    gurultu = rng.normal(0, ton, (h, w, 1)).astype(np.float32)
    gurultu = cv2.GaussianBlur(gurultu, (0, 0), 1.2)[..., None]
    zemin = np.array(taban, np.float32).reshape(1, 1, 3) + gurultu * 3
    return np.clip(zemin, 0, 255).astype(np.uint8)


def sahne(dosya, koseler, masa_rengi, golge=0.0, isik_egimi=0.0, w=1600, h=1200, gurultu=6):
    kagit = duz_belge()
    zemin = masa(w, h, masa_rengi, 4)
    src = np.array([[0, 0], [849, 0], [849, 1099], [0, 1099]], np.float32)
    dst = np.array(koseler, np.float32)
    M = cv2.getPerspectiveTransform(src, dst)
    warp = cv2.warpPerspective(kagit, M, (w, h))
    maske = cv2.warpPerspective(np.full(kagit.shape[:2], 255, np.uint8), M, (w, h))
    # kâğıdın altına yumuşak gölge
    golge_m = cv2.GaussianBlur(np.roll(maske, (18, 22), (0, 1)), (0, 0), 14).astype(np.float32) / 255
    zemin = (zemin * (1 - 0.45 * golge_m[..., None])).astype(np.uint8)
    sonuc = np.where(maske[..., None] > 0, warp, zemin)
    # aydınlatma eğimi + köşegen gölge
    xx, yy = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))
    t = np.clip((xx + yy - 1.0) / 0.45, 0, 1)
    isik = 1 - isik_egimi * xx - golge * (t * t * (3 - 2 * t)) * 0.8  # yumuşak gölge geçişi
    sonuc = np.clip(sonuc * isik[..., None], 0, 255)
    sonuc += rng.normal(0, gurultu, sonuc.shape)
    cv2.imwrite(os.path.join(KLASOR, dosya), np.clip(sonuc, 0, 255).astype(np.uint8),
                [cv2.IMWRITE_JPEG_QUALITY, 92])


if __name__ == "__main__":
    # 1) kolay: koyu masa, belirgin eğiklik
    sahne("ornek1_kolay.jpg", [[420, 90], [1150, 140], [1230, 1110], [330, 1040]], (45, 75, 110))
    # 2) orta: güçlü aydınlatma farkı ve gölge
    sahne("ornek2_golgeli.jpg", [[380, 70], [1170, 110], [1260, 1120], [290, 1050]], (60, 90, 120),
          golge=0.5, isik_egimi=0.25)
    # 3) zor: kâğıda çok yakın renkte masa (düşük kontrast)
    sahne("ornek3_zor_dusuk_kontrast.jpg", [[400, 80], [1160, 130], [1240, 1100], [320, 1040]],
          (222, 232, 236), isik_egimi=0.1)
    # 4) zor: belgenin bir köşesi kadraj dışında
    sahne("ornek4_zor_kose_disarida.jpg", [[420, 90], [1150, 140], [1230, 1260], [330, 1180]], (45, 75, 110))
    print("Örnek görüntüler üretildi:", KLASOR)
