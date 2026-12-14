"""Akıllı Belge Tarayıcı - Streamlit arayüzü.
# Akıllı Belge Tarayıcı - Streamlit arayüzü.

# Çalıştırma: python -m streamlit run app.py
"""

import glob
import os

import cv2
import numpy as np
import streamlit as st

from src.tarayici import belge_tara
from src.cikti import png_bayt, pdf_bayt, dosyaya_kaydet


st.set_page_config(
    page_title="Akıllı Belge Tarayıcı",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Akıllı Belge Tarayıcı")

st.caption(
    "Eğik çekilmiş belge fotoğrafını bulur, düzleştirir "
    "ve tarayıcı çıktısına çevirir "
    "(Python + OpenCV, derin öğrenme yok)."
)

MOD_ADLARI = {
    "Tarama (siyah-beyaz)": "tarama",
    "Gri tonlama": "gri",
    "Renkli (gölge düzeltmeli)": "renkli"
}

KOSE_ADLARI = ["Sol üst", "Sağ üst", "Sağ alt", "Sol alt"]


def dosyadan_oku(bayt):
    # Yüklenen dosyanın baytlarını BGR görüntüsüne çevirir.
    return cv2.imdecode(
        np.frombuffer(bayt, np.uint8),
        cv2.IMREAD_COLOR
    )


# GÖRÜNTÜ KAYNAĞI

st.sidebar.header("1) Görüntü kaynağı")

kaynak = st.sidebar.radio(
    "Kaynak",
    ["Dosya yükle", "Webcam ile çek", "Örnek görüntü"]
)

goruntu, kimlik = None, None

if kaynak == "Dosya yükle":

    dosya = st.sidebar.file_uploader(
        "Belge fotoğrafı",
        type=["jpg", "jpeg", "png", "bmp"]
    )

    if dosya is not None:
        goruntu = dosyadan_oku(dosya.getvalue())
        kimlik = f"{dosya.name}_{dosya.size}"

elif kaynak == "Webcam ile çek":

    foto = st.sidebar.camera_input(
        "Belgeyi kameraya göster ve fotoğraf çek"
    )

    if foto is not None:
        goruntu = dosyadan_oku(foto.getvalue())
        kimlik = f"webcam_{len(foto.getvalue())}"

else:

    ornekler = sorted(
        glob.glob(os.path.join("ornek_goruntuler", "*.jpg"))
    )

    if ornekler:
        secim = st.sidebar.selectbox(
            "Örnek",
            ornekler,
            format_func=os.path.basename
        )

        goruntu = cv2.imread(secim)
        kimlik = secim

    else:
        st.sidebar.warning(
            "ornek_goruntuler/ klasöründe görüntü yok."
        )


# ÇIKTI MODU

st.sidebar.header("2) Çıktı modu")

mod = MOD_ADLARI[
    st.sidebar.radio("Mod", list(MOD_ADLARI))
]


# GELİŞMİŞ AYARLAR

st.sidebar.header("3) Gelişmiş ayarlar")

alt_esik = st.sidebar.slider(
    "Canny alt eşik",
    0, 255, 75
)

ust_esik = st.sidebar.slider(
    "Canny üst eşik",
    0, 400, 200
)

cekirdek = st.sidebar.select_slider(
    "Gauss çekirdek boyutu",
    options=[3, 5, 7, 9, 11, 15],
    value=5
)

manuel = st.sidebar.toggle(
    "Köşeleri elle ayarla (ekstra)"
)


# ANA ALAN

if goruntu is None:
    st.info(
        "Soldan bir belge fotoğrafı yükleyin, "
        "webcam ile çekin veya örnek görüntü seçin."
    )
    st.stop()


ayar = dict(
    mod=mod,
    alt_esik=alt_esik,
    ust_esik=ust_esik,
    bulanik_cekirdek=cekirdek
)

sonuc = belge_tara(goruntu, **ayar)
st.success("Görüntü başarıyla işlendi!")

st.write("Tespit yöntemi:", sonuc["yontem"])
st.write("Çıktı boyutu:", sonuc["sonuc"].shape if sonuc["sonuc"] is not None else "Çıktı yok")


# MANUEL KÖŞE AYARI

if manuel:
    h, w = sonuc["girdi"].shape[:2]

    if sonuc["koseler"] is not None:
        varsayilan = sonuc["koseler"]
    else:
        varsayilan = np.array([
            [.1 * w, .1 * h],
            [.9 * w, .1 * h],
            [.9 * w, .9 * h],
            [.1 * w, .9 * h]
        ])

    st.sidebar.caption(
        "Köşe konumlarını yüzde olarak ayarlayın."
    )

    secilen = []

    for i, ad in enumerate(KOSE_ADLARI):
        vx = int(round(100 * varsayilan[i, 0] / w))
        vy = int(round(100 * varsayilan[i, 1] / h))

        x = st.sidebar.slider(
            f"{ad} X (%)",
            0, 100, min(max(vx, 0), 100),
            key=f"{kimlik}_{i}x"
        )

        y = st.sidebar.slider(
            f"{ad} Y (%)",
            0, 100, min(max(vy, 0), 100),
            key=f"{kimlik}_{i}y"
        )

        secilen.append([
            x / 100 * w,
            y / 100 * h
        ])

    sonuc = belge_tara(
        goruntu,
        **ayar,
        kose_manuel=np.array(secilen, np.float32)
    )
# GÖRÜNTÜLERİ EKRANDA GÖSTER

st.divider()
st.subheader("Tarama Sonuçları")

sol, sag = st.columns(2)

with sol:
    st.markdown("### Orijinal Görüntü")
    st.image(
        cv2.cvtColor(goruntu, cv2.COLOR_BGR2RGB),
        use_container_width=True
    )

with sag:
    st.markdown("### Taranmış Belge")

    if sonuc["sonuc"] is not None:
        taranmis = sonuc["sonuc"]

        if len(taranmis.shape) == 3:
            taranmis = cv2.cvtColor(taranmis, cv2.COLOR_BGR2RGB)

        st.image(taranmis, use_container_width=True)
    else:
        st.error("Belge tarama sonucu oluşturulamadı.")
        st.divider()
st.subheader("Dosyayı İndir")

st.download_button(
    label="PNG olarak indir",
    data=png_bayt(sonuc["sonuc"]),
    file_name="taranmis_belge.png",
    mime="image/png"
)

st.download_button(
    label="PDF olarak indir",
    data=pdf_bayt(sonuc["sonuc"]),
    file_name="taranmis_belge.pdf",
    mime="application/pdf"
)