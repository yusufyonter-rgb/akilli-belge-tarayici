"""Orkestra katmanı: tüm adımları sırayla çalıştıran ana fonksiyon.

Arayüz (app.py) ve notebook, görüntü işleme koduna yalnızca belge_tara() ile erişir.
"""
import cv2
import numpy as np

from .on_isleme import en_fazla_boyuta_kucult, on_isle
from .tespit import belge_konturu_bul, kose_sirala
from .donusum import perspektif_donustur, gri_gorunum, tarama_gorunumu, renkli_duzelt

MODLAR = ("tarama", "gri", "renkli")


def kose_ciz(goruntu, koseler, renk=(0, 200, 0)):
    """Bulunan belge çerçevesini ve köşelerini görüntü üzerine çizer (kopya döndürür)."""
    kopya = goruntu.copy()
    if koseler is not None:
        cv2.polylines(kopya, [koseler.astype(np.int32)], True, renk, 3)
        for x, y in koseler.astype(int):
            cv2.circle(kopya, (int(x), int(y)), 8, (0, 0, 255), -1)
    return kopya


def belge_tara(goruntu_bgr, mod="tarama", alt_esik=75, ust_esik=200,
               bulanik_cekirdek=5, kose_manuel=None, hedef_yukseklik=500, max_kenar=2000):
    """Bir fotoğraftaki belgeyi bulur, düzleştirir ve seçilen modda tarama çıktısı üretir.

    kose_manuel: verilirse otomatik tespit atlanır; 4x2 köşe (girdi görüntüsü piksel
                 koordinatlarında) kullanılır.
    Döndürür sözlük: girdi, kucuk, gri, bulanik, kenar, konturlu, koseler (girdi
                 ölçeğinde), yontem, duzlestirilmis, sonuc  (bulunamazsa son ikisi None)
    """
    if mod not in MODLAR:
        raise ValueError(f"mod {MODLAR} içinden biri olmalı")

    girdi = en_fazla_boyuta_kucult(goruntu_bgr, max_kenar)
    adimlar = on_isle(girdi, hedef_yukseklik, alt_esik, ust_esik, bulanik_cekirdek)
    oran = adimlar["oran"]

    if kose_manuel is not None:
        koseler = kose_sirala(kose_manuel)
        yontem = "manuel"
    else:
        kucuk_koseler, yontem = belge_konturu_bul(adimlar["kenar"])
        koseler = None if kucuk_koseler is None else kucuk_koseler * oran  # orijinal ölçeğe taşı

    sonuc = {"girdi": girdi, **adimlar, "koseler": koseler, "yontem": yontem,
             "konturlu": kose_ciz(adimlar["kucuk"], None if koseler is None else koseler / oran),
             "duzlestirilmis": None, "sonuc": None}
    if koseler is None:
        return sonuc

    duz = perspektif_donustur(girdi, koseler)
    sonuc["duzlestirilmis"] = duz
    if mod == "tarama":
        sonuc["sonuc"] = tarama_gorunumu(duz)
    elif mod == "gri":
        sonuc["sonuc"] = gri_gorunum(duz)
    else:
        sonuc["sonuc"] = renkli_duzelt(duz)
    return sonuc
