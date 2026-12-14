"""Rapor için akış diyagramı ve mimari şemasını üretir (matplotlib).
Kullanım: python rapor_gorselleri/sema_uret.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Ellipse, FancyArrowPatch

KLASOR = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "Liberation Sans"
KOYU, ACIK, SARI = "#1f3a5f", "#e8eef8", "#fff3cd"
FS = 8


def ok(ax, p1, p2, etiket=None, ofset=(0, 0.14), kesik=False):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=9, lw=1.1, color=KOYU,
                                 linestyle="--" if kesik else "-", shrinkA=0, shrinkB=0))
    if etiket:
        ax.text((p1[0] + p2[0]) / 2 + ofset[0], (p1[1] + p2[1]) / 2 + ofset[1], etiket,
                fontsize=FS, ha="center", va="center", color=KOYU, style="italic")


def cizgi(ax, p1, p2):
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=KOYU, lw=1.1, solid_capstyle="butt")


def kutu(ax, c, w, h, metin, renk=ACIK, bold=False):
    ax.add_patch(FancyBboxPatch((c[0] - w / 2, c[1] - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.06",
                                fc=renk, ec=KOYU, lw=1.1))
    ax.text(c[0], c[1], metin, fontsize=FS, ha="center", va="center", fontweight="bold" if bold else "normal")


def dikdortgen(ax, c, w, h, metin):
    ax.add_patch(plt.Rectangle((c[0] - w / 2, c[1] - h / 2), w, h, fc=ACIK, ec=KOYU, lw=1.1))
    ax.text(c[0], c[1], metin, fontsize=FS, ha="center", va="center")


def oval(ax, c, w, h, metin):
    ax.add_patch(Ellipse(c, w, h, fc=ACIK, ec=KOYU, lw=1.1))
    ax.text(c[0], c[1], metin, fontsize=FS, ha="center", va="center", fontweight="bold")


def paralelkenar(ax, c, w, h, metin, k=0.22):
    x, y = c
    ax.add_patch(Polygon([(x - w / 2 + k, y + h / 2), (x + w / 2 + k, y + h / 2),
                          (x + w / 2 - k, y - h / 2), (x - w / 2 - k, y - h / 2)], fc=ACIK, ec=KOYU, lw=1.1))
    ax.text(x, y, metin, fontsize=FS, ha="center", va="center")


def karar(ax, c, w, h, metin):
    x, y = c
    ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)], fc=SARI, ec="#a67c00", lw=1.1))
    ax.text(x, y, metin, fontsize=FS, ha="center", va="center")


def akis():
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.set_xlim(-1.3, 12.6); ax.set_ylim(-0.9, 5.6); ax.axis("off"); ax.set_aspect("equal")
    X = lambda c: c * 2.8
    Y = {0: 4.6, 1: 2.6, 2: 0.4}
    w, h = 2.3, 1.05
    oval(ax, (X(0), Y[0]), 1.5, 0.7, "Başla")
    paralelkenar(ax, (X(1), Y[0]), 2.1, h, "Görüntü al\n(webcam / dosya)")
    dikdortgen(ax, (X(2), Y[0]), w, h, "Küçült (500 px)\n+ gri tonlama")
    dikdortgen(ax, (X(3), Y[0]), w, h, "Gauss\nbulanıklaştırma")
    dikdortgen(ax, (X(4), Y[0]), w, h, "Canny 75/200\n+ genişletme")
    dikdortgen(ax, (X(4), Y[1]), w, h, "Konturları bul,\nalana göre sırala")
    karar(ax, (X(3), Y[1]), 2.4, 1.4, "4 köşeli\nkontur var mı?")
    dikdortgen(ax, (X(2), Y[1]), w, h, "Yedek köşe:\nminAreaRect veya\nelle ayar")
    dikdortgen(ax, (X(2), Y[2]), w, h, "Köşeleri sırala")
    dikdortgen(ax, (X(1), Y[2]), w, h, "Perspektif\ndönüşüm")
    dikdortgen(ax, (X(0), Y[2]), w, h, "Moda göre işle\n(tarama/gri/renkli)")
    paralelkenar(ax, (X(0), Y[1]), 2.1, h, "Sonucu göster,\nPNG/PDF kaydet")
    oval(ax, (X(1), Y[1]), 1.5, 0.7, "Bitir")
    hh = h / 2
    ok(ax, (X(0) + .75, Y[0]), (X(1) - 1.15, Y[0]))
    ok(ax, (X(1) + 1.05, Y[0]), (X(2) - w / 2, Y[0]))
    ok(ax, (X(2) + w / 2, Y[0]), (X(3) - w / 2, Y[0]))
    ok(ax, (X(3) + w / 2, Y[0]), (X(4) - w / 2, Y[0]))
    ok(ax, (X(4), Y[0] - hh), (X(4), Y[1] + hh))
    ok(ax, (X(4) - w / 2, Y[1]), (X(3) + 1.2, Y[1]))
    ok(ax, (X(3) - 1.2, Y[1]), (X(2) + w / 2, Y[1]), "Hayır", (0, 0.22))
    ok(ax, (X(2), Y[1] - hh), (X(2), Y[2] + hh))
    cizgi(ax, (X(3), Y[1] - 0.7), (X(3), Y[2]))
    ok(ax, (X(3), Y[2]), (X(2) + w / 2, Y[2]))
    ax.text(X(3) + 0.28, Y[1] - 1.0, "Evet", fontsize=FS, ha="left", va="center", color=KOYU, style="italic")
    ok(ax, (X(2) - w / 2, Y[2]), (X(1) + w / 2, Y[2]))
    ok(ax, (X(1) - w / 2, Y[2]), (X(0) + w / 2, Y[2]))
    ok(ax, (X(0), Y[2] + hh), (X(0), Y[1] - hh))
    ok(ax, (X(0) + 1.05, Y[1]), (X(1) - 0.75, Y[1]))
    fig.savefig(os.path.join(KLASOR, "akis_diyagrami.png"), dpi=220, bbox_inches="tight", facecolor="white")


def mimari():
    fig, ax = plt.subplots(figsize=(7.2, 3.1))
    ax.set_xlim(0, 12.4); ax.set_ylim(0, 5.3); ax.axis("off"); ax.set_aspect("equal")

    def grup(x, y, w, h, ad):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", fc="none",
                                    ec="#8a97ad", lw=1, linestyle="--"))
        ax.text(x + 0.12, y + h - 0.2, ad, fontsize=FS, fontweight="bold", color=KOYU, va="center")

    grup(0.05, 0.9, 2.3, 4.2, "Girdi")
    grup(2.9, 0.9, 2.6, 4.2, "Arayüz katmanı")
    grup(6.05, 1.8, 6.25, 3.3, "İşleme katmanı (src/)")
    for i, t in enumerate(["Webcam", "Görüntü dosyası", "Örnek görüntü"]):
        kutu(ax, (1.2, 3.95 - i * 1.15), 1.9, 0.75, t)
    kutu(ax, (4.2, 3.2), 2.3, 1.7, "app.py\nStreamlit arayüzü:\nsürgüler, önizleme,\nindirme düğmeleri")
    kutu(ax, (9.2, 3.95), 3.4, 0.7, "tarayici.py  –  belge_tara()", renk="#d5e3f7", bold=True)
    for cx, t in [(7.1, "on_isleme.py\ngri, Gauss,\nCanny"), (9.2, "tespit.py\nkontur, 4 köşe,\nköşe sıralama"),
                  (11.3, "donusum.py\nperspektif,\neşikleme")]:
        kutu(ax, (cx, 2.55), 1.9, 1.0, t)
    kutu(ax, (4.2, 1.25), 2.3, 0.75, "cikti.py\nPNG / PDF")
    kutu(ax, (9.2, 0.7), 3.4, 0.7, "ciktilar/  (taranmış görüntüler)")
    for i in range(3):
        ok(ax, (2.15, 3.95 - i * 1.15), (3.05, 3.2 + (1 - i) * 0.25))
    ok(ax, (5.35, 3.2), (7.45, 3.95), "görüntü + ayar / sonuç", (-0.3, 0.35))
    ok(ax, (8.25, 3.6), (7.1, 3.05))
    ok(ax, (9.2, 3.6), (9.2, 3.05))
    ok(ax, (10.15, 3.6), (11.3, 3.05))
    ok(ax, (8.05, 2.55), (8.25, 2.55)); ok(ax, (10.15, 2.55), (10.35, 2.55))
    ok(ax, (4.2, 2.35), (4.2, 1.65), "sonuç", (0.55, 0))
    ok(ax, (5.35, 1.25), (7.5, 0.7), "kaydet", (0.0, 0.2))
    fig.savefig(os.path.join(KLASOR, "mimari_semasi.png"), dpi=220, bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    akis(); mimari(); print("şemalar üretildi")
