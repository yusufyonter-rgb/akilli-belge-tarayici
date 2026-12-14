"""Rapordaki 'Sonuçlar' şeklini üretir: iyi ve kötü çalışan durumlar."""
import os, sys
import cv2, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from src.tarayici import belge_tara
plt.rcParams["font.family"] = "Liberation Sans"

oku = lambda ad: cv2.imread(os.path.join(KOK, "ornek_goruntuler", ad))
g2, g3, g4 = oku("ornek2_golgeli.jpg"), oku("ornek3_zor_dusuk_kontrast.jpg"), oku("ornek4_zor_kose_disarida.jpg")
s2, s2r = belge_tara(g2, "tarama"), belge_tara(g2, "renkli")
s3, s4 = belge_tara(g3, "tarama"), belge_tara(g4, "tarama")
elle = belge_tara(g3, "tarama", kose_manuel=np.array([[400, 80], [1160, 130], [1240, 1100], [320, 1040]], np.float32))

paneller = [(s2["konturlu"], "(a) Gölgeli fotoğraf:\nköşeler doğru bulundu"), (s2["sonuc"], "(b) Tarama modu"),
            (s2r["sonuc"], "(c) Renkli + gölge düzeltme"),
            (s3["konturlu"], "(d) Düşük kontrast:\niç tablo belge sanıldı"),
            (s4["konturlu"], "(e) Köşe kadraj dışında:\niç tablo belge sanıldı"),
            (elle["sonuc"], "(f) (d) için elle köşe ayarı\nile düzeltilmiş sonuç")]
fig, ax = plt.subplots(2, 3, figsize=(6.3, 4.2))
for a, (img, t) in zip(ax.ravel(), paneller):
    a.imshow(img, cmap="gray", vmin=0, vmax=255) if img.ndim == 2 else a.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    a.set_title(t, fontsize=8); a.axis("off")
plt.tight_layout()
fig.savefig(os.path.join(KOK, "rapor_gorselleri", "sonuclar.png"), dpi=200, facecolor="white")
print("ok")
