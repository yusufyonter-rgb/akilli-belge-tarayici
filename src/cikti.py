"""Çıktı katmanı: sonucu PNG / PDF olarak kaydetme (PDF dışa aktarma ekstra özelliktir)."""
import io
import os
from datetime import datetime

import cv2
from PIL import Image


def png_bayt(goruntu):
    """Görüntüyü PNG bayt dizisine çevirir (indirme düğmesi için)."""
    basarili, tampon = cv2.imencode(".png", goruntu)
    if not basarili:
        raise RuntimeError("PNG kodlanamadı")
    return tampon.tobytes()


def pdf_bayt(goruntu, cozunurluk=150):
    """Görüntüyü tek sayfalık PDF bayt dizisine çevirir."""
    if goruntu.ndim == 2:
        rgb = cv2.cvtColor(goruntu, cv2.COLOR_GRAY2RGB)
    else:
        rgb = cv2.cvtColor(goruntu, cv2.COLOR_BGR2RGB)
    tampon = io.BytesIO()
    Image.fromarray(rgb).save(tampon, format="PDF", resolution=cozunurluk)
    return tampon.getvalue()


def dosyaya_kaydet(goruntu, klasor="ciktilar", on_ek="tarama"):
    """Sonucu zaman damgalı PNG olarak klasöre kaydeder, yolunu döndürür."""
    os.makedirs(klasor, exist_ok=True)
    yol = os.path.join(klasor, f"{on_ek}_{datetime.now():%Y%m%d_%H%M%S}.png")
    cv2.imwrite(yol, goruntu)
    return yol
