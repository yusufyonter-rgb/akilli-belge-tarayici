"""Tespit katmanı: kontur bulma ve belgenin 4 köşesini belirleme."""
import cv2
import numpy as np


def kose_sirala(noktalar):
    """4 noktayı her zaman aynı sırada döndürür: sol-üst, sağ-üst, sağ-alt, sol-alt.

    Yöntem: x+y toplamı en küçük olan sol-üst, en büyük olan sağ-alt köşedir.
    y-x farkı en küçük olan sağ-üst, en büyük olan sol-alt köşedir.
    """
    pts = np.asarray(noktalar, dtype="float32").reshape(4, 2)
    sirali = np.zeros((4, 2), dtype="float32")
    toplam = pts.sum(axis=1)
    fark = np.diff(pts, axis=1).ravel()  # y - x
    sirali[0] = pts[np.argmin(toplam)]   # sol-üst
    sirali[2] = pts[np.argmax(toplam)]   # sağ-alt
    sirali[1] = pts[np.argmin(fark)]     # sağ-üst
    sirali[3] = pts[np.argmax(fark)]     # sol-alt
    return sirali


def belge_konturu_bul(kenar, min_alan_orani=0.10, en_fazla_kontur=5):
    """Kenar görüntüsünde belgenin 4 köşesini arar.

    Adımlar:
      1) cv2.findContours ile tüm konturları bul
      2) alana göre büyükten küçüğe sırala, en büyük birkaçına bak
      3) cv2.approxPolyDP ile çokgene yaklaştır; 4 köşeli ve dışbükey ise belgedir
      4) Bulunamazsa yedek: en büyük konturun cv2.minAreaRect dikdörtgeni

    Döndürür: (köşeler[4x2] veya None, yöntem) ; yöntem: "kontur" | "yaklasik" | None
    """
    konturlar, _ = cv2.findContours(kenar.copy(), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    konturlar = sorted(konturlar, key=cv2.contourArea, reverse=True)[:en_fazla_kontur]
    toplam_alan = kenar.shape[0] * kenar.shape[1]
    alt_sinir = min_alan_orani * toplam_alan

    for kontur in konturlar:
        if cv2.contourArea(kontur) < alt_sinir:
            break  # liste büyükten küçüğe sıralı; kalanlar da küçük
        cevre = cv2.arcLength(kontur, True)
        yaklasik = cv2.approxPolyDP(kontur, 0.02 * cevre, True)
        if len(yaklasik) == 4 and cv2.isContourConvex(yaklasik):
            return kose_sirala(yaklasik), "kontur"

    # Yedek yöntem: köşe sayısı 4 çıkmadıysa en büyük konturu saran döndürülmüş dikdörtgen
    if konturlar and cv2.contourArea(konturlar[0]) >= alt_sinir:
        kutu = cv2.boxPoints(cv2.minAreaRect(konturlar[0]))
        return kose_sirala(kutu), "yaklasik"

    return None, None
