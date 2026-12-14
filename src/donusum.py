"""Dönüşüm katmanı: perspektif düzeltme ve tarama görünümleri."""
import cv2
import numpy as np

from .on_isleme import tek_sayi_yap, gri_yap


def perspektif_donustur(goruntu, koseler):
    """Eğik çekilmiş belgeyi dik, düz bir dikdörtgen haline getirir.

    4 köşe noktası -> çıktı dikdörtgeninin 4 köşesi eşleştirilerek 3x3 perspektif
    matrisi hesaplanır (cv2.getPerspectiveTransform) ve uygulanır (cv2.warpPerspective).
    Çıktı genişlik/yüksekliği, karşılıklı kenarların uzun olanından alınır.
    """
    sol_ust, sag_ust, sag_alt, sol_alt = koseler.astype("float32")
    genislik = int(max(np.linalg.norm(sag_alt - sol_alt), np.linalg.norm(sag_ust - sol_ust)))
    yukseklik = int(max(np.linalg.norm(sag_ust - sag_alt), np.linalg.norm(sol_ust - sol_alt)))
    genislik, yukseklik = max(genislik, 1), max(yukseklik, 1)

    hedef = np.array([[0, 0], [genislik - 1, 0],
                      [genislik - 1, yukseklik - 1], [0, yukseklik - 1]], dtype="float32")
    matris = cv2.getPerspectiveTransform(koseler.astype("float32"), hedef)
    return cv2.warpPerspective(goruntu, matris, (genislik, yukseklik))


def gri_gorunum(goruntu_bgr):
    """Sadece gri tonlamalı çıktı."""
    return gri_yap(goruntu_bgr)


def tarama_gorunumu(goruntu_bgr, c=10):
    """Fotokopi/tarayıcı görünümü: adaptif eşikleme ile siyah-beyaz çıktı.

    Adaptif eşik, her pikseli kendi komşuluğunun Gauss ağırlıklı ortalamasıyla
    kıyaslar; bu yüzden gölgeli/eşit aydınlanmamış kâğıtta da yazı net çıkar.
    Blok boyutu görüntü boyutuna göre ölçeklenir.
    """
    gri = gri_yap(goruntu_bgr)
    gri = cv2.medianBlur(gri, 3)  # tuz-biber gürültüsünü azalt
    blok = tek_sayi_yap(max(11, min(gri.shape[:2]) // 40))
    return cv2.adaptiveThreshold(gri, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY, blok, c)


def renkli_duzelt(goruntu_bgr):
    """Renkli çıktı + gölge/aydınlatma düzeltme (ekstra özellik).

    Her kanal için arka plan (kâğıdın aydınlık seviyesi) tahmin edilir:
    dilate yazıyı siler, büyük çekirdekli medyan filtre arka planı pürüzsüzleştirir.
    Kanal, arka plandan farkı alınıp ters çevrilerek düzeltilir ve normalize edilir.
    """
    boy = tek_sayi_yap(max(21, min(goruntu_bgr.shape[:2]) // 50))
    kanallar = []
    for kanal in cv2.split(goruntu_bgr):
        arka = cv2.dilate(kanal, np.ones((7, 7), np.uint8))
        arka = cv2.medianBlur(arka, boy)
        fark = 255 - cv2.absdiff(kanal, arka)
        fark = cv2.normalize(fark, None, 0, 255, cv2.NORM_MINMAX)
        kanallar.append(fark)
    return cv2.merge(kanallar)
