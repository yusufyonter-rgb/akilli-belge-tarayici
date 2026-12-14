"""Ön işleme katmanı: boyutlandırma, gri tonlama, bulanıklaştırma, kenar bulma.

Amaç: Belgenin köşelerini bulmayı kolaylaştıracak, gürültüsü azaltılmış
tek kanallı bir kenar görüntüsü üretmek.
"""
import cv2
import numpy as np


def tek_sayi_yap(n):
    """Çekirdek boyutları tek sayı olmak zorunda; çift gelirse bir artır."""
    n = int(n)
    return n if n % 2 == 1 else n + 1


def en_fazla_boyuta_kucult(goruntu, max_kenar=2000):
    """Çok büyük (telefon) fotoğraflarını uzun kenarı max_kenar olacak şekilde küçültür.
    Amaç: işlem süresini CPU'da makul tutmak."""
    h, w = goruntu.shape[:2]
    uzun = max(h, w)
    if uzun <= max_kenar:
        return goruntu.copy()
    oran = max_kenar / uzun
    return cv2.resize(goruntu, (int(w * oran), int(h * oran)), interpolation=cv2.INTER_AREA)


def boyutlandir(goruntu, hedef_yukseklik=500):
    """Kenar/kontur bulma için görüntüyü hedef_yukseklik piksele indirir.

    Döndürür: (küçük_görüntü, oran). oran = orijinal_yükseklik / küçük_yükseklik.
    Köşeler küçük görüntüde bulunur, sonra bu oranla orijinale taşınır.
    """
    yukseklik = goruntu.shape[0]
    if yukseklik <= hedef_yukseklik:
        return goruntu.copy(), 1.0
    oran = yukseklik / hedef_yukseklik
    genislik = int(goruntu.shape[1] / oran)
    kucuk = cv2.resize(goruntu, (genislik, hedef_yukseklik), interpolation=cv2.INTER_AREA)
    return kucuk, oran


def gri_yap(goruntu_bgr):
    """BGR (3 kanal) -> gri tonlama (tek kanal). Kenar bulma tek kanalla çalışır."""
    return cv2.cvtColor(goruntu_bgr, cv2.COLOR_BGR2GRAY)


def bulaniklastir(gri, cekirdek=5):
    """Gauss bulanıklaştırma: gürültüden doğan sahte kenarları azaltır."""
    k = tek_sayi_yap(cekirdek)
    return cv2.GaussianBlur(gri, (k, k), 0)


def kenar_bul(bulanik, alt_esik=75, ust_esik=200):
    """Canny kenar bulma + 3x3 genişletme (dilate).

    Genişletme, kenar çizgisindeki 1 piksellik kopuklukları kapatır; böylece
    belgenin dış çerçevesi tek bir kapalı kontur olarak bulunabilir.
    """
    kenar = cv2.Canny(bulanik, alt_esik, ust_esik)
    cekirdek = np.ones((3, 3), np.uint8)
    return cv2.dilate(kenar, cekirdek, iterations=1)


def on_isle(goruntu_bgr, hedef_yukseklik=500, alt_esik=75, ust_esik=200, bulanik_cekirdek=5):
    """Tüm ön işleme adımlarını sırayla çalıştırır ve ara sonuçları sözlük olarak döndürür."""
    kucuk, oran = boyutlandir(goruntu_bgr, hedef_yukseklik)
    gri = gri_yap(kucuk)
    bulanik = bulaniklastir(gri, bulanik_cekirdek)
    kenar = kenar_bul(bulanik, alt_esik, ust_esik)
    return {"kucuk": kucuk, "oran": oran, "gri": gri, "bulanik": bulanik, "kenar": kenar}
