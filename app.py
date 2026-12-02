import streamlit as st
import base64
import os
import time
from datetime import datetime
from scipy.stats import poisson
import altair as alt
import pandas as pd

st.set_page_config(page_title="FUTBOLLQ - SÜRÜM 1.0", page_icon="⚽", layout="wide")


def arka_plan_resmi_yukle():
    dosya_adi = "arka_plan.jpg"
    if os.path.exists(dosya_adi):
        with open(dosya_adi, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode()
        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: url("data:image/jpg;base64,{encoded_string}");
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
            }}
            
            .stApp {{
                color: #f0f0f0 !important;
            }}
            div[data-testid="stVerticalBlockBorderWrapper"] {{
                background-color: rgba(2, 48, 0, 0.85) !important;
                border-radius: 14px !important;
                border: 1.5px solid rgba(250, 207, 69, 0.6) !important;
            }}
            h1, h2, h3, label, p, .stMarkdown {{
                color: #ffffff !important;
            }}
            div[data-testid="stMetricValue"] {{
                color: #fbbf24 !important;
                font-weight: 700 !important;
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.warning(f"Arka plan resmi '{dosya_adi}' bulunamadı.")


def grafik_olustur(takim_adi, toplam_ag, toplam_yg, ev_yuzde, dep_yuzde):
    data = pd.DataFrame(
        {
            "Kategori": [
                "Attığı Gol",
                "Yediği Gol",
                "Ev Sahası Başarı %",
                "Deplasman Başarı %",
            ],
            "Değer": [toplam_ag, toplam_yg, ev_yuzde, dep_yuzde],
        }
    )
    chart = (
        alt.Chart(data)
        .mark_bar()
        .encode(x="Kategori", y="Değer", color="Kategori")
        .properties(title=f"{takim_adi} - Performans Grafiği", width=400, height=300)
    )
    st.altair_chart(chart)


def takim_veri_girisi(baslik, varsayilan_ad, prefix, varsayilan_veriler, varsayilan_toplam_korner):
    with st.container():
        st.header(baslik)
        takim_adi = st.text_input("Takım Adı", value=varsayilan_ad, key=f"{prefix}_ad")

        pozisyon = st.number_input(
            "Lig Pozisyonu (1-20)", min_value=1, max_value=20, value=10, key=f"{prefix}_lig_pozisyon"
        )
        carpan = 1 + (20 - pozisyon) * 0.03

        hafta = st.number_input(
            "Kaçıncı Haftadayız?", min_value=1, max_value=38, value=10, key=f"{prefix}_hafta"
        )

        galibiyet_sayisi = st.number_input(
            "Ligde Son 10 Haftada Alınan Galibiyet Sayısı",
            min_value=0,
            max_value=hafta,
            value=5,
            key=f"{prefix}_galibiyet",
        )
        maglubiyet_sayisi = st.number_input(
            "Ligde Son 10 Haftada Alınan Mağlubiyet Sayısı",
            min_value=0,
            max_value=hafta,
            value=2,
            key=f"{prefix}_maglubiyet",
        )

        toplam_ag, toplam_yg = 0, 0
        form_listesi = []
        ev_mac, ev_puan, ev_ag, ev_yg = 0, 0, 0, 0
        dep_mac, dep_puan, dep_ag, dep_yg = 0, 0, 0, 0
        gol_rakamlar = list(range(10))

        sayac = 0
        for v_yer, v_ag, v_yg in varsayilan_veriler:
            c_yer, c_ag, c_yg, c_sonuc = st.columns((1.1, 1, 1, 0.8))
            with c_yer:
                yer = st.selectbox(
                    f"{sayac+1}. Maç",
                    ("Ev", "Dep"),
                    index=0 if v_yer == "Ev" else 1,
                    key=f"{prefix}_yer_{sayac}",
                )
            with c_ag:
                ag = st.selectbox("Attığı", gol_rakamlar, index=v_ag, key=f"{prefix}_ag_{sayac}")
            with c_yg:
                yg = st.selectbox("Yediği", gol_rakamlar, index=v_yg, key=f"{prefix}_yg_{sayac}")
            with c_sonuc:
                st.write("")
                st.write("")
                if ag > yg:
                    st.markdown(":green[**[ G ]**]")
                    form_listesi.append("G")
                    puan = 3
                elif ag == yg:
                    st.markdown(":orange[**[ B ]**]")
                    form_listesi.append("B")
                    puan = 1
                else:
                    st.markdown(":red[**[ M ]**]")
                    form_listesi.append("M")
                    puan = 0

            toplam_ag += ag
            toplam_yg += yg

            if yer == "Ev":
                ev_mac += 1
                ev_puan += puan
                ev_ag += ag
                ev_yg += yg
            else:
                dep_mac += 1
                dep_puan += puan
                dep_ag += ag
                dep_yg += yg
            sayac += 1

        form_etkisi = 1 + (galibiyet_sayisi - maglubiyet_sayisi) * 0.05
        ev_yuzde = (ev_puan / (ev_mac * 3) * 100) if ev_mac > 0 else 0
        dep_yuzde = (dep_puan / (dep_mac * 3) * 100) if dep_mac > 0 else 0
        toplam_ag = toplam_ag * carpan * form_etkisi
        toplam_yg = toplam_yg * carpan * form_etkisi

        st.info(
            f"**Seri:** {' - '.join(form_listesi)} | **Gol:** {int(toplam_ag)}A / {int(toplam_yg)}Y | "
            f"🏠 **İç:** %{ev_yuzde:.0f} | ✈️ **Dep:** %{dep_yuzde:.0f} | "
            f"📅 Hafta: {hafta} | Lig Pozisyonu Çarpanı: %{carpan*100:.0f} | Form Etkisi: %{form_etkisi*100:.0f}"
        )

        grafik_olustur(takim_adi, toplam_ag, toplam_yg, ev_yuzde, dep_yuzde)

        k1, k2 = st.columns(2)
        with k1:
            toplam_korner = st.number_input(
                "Son 5 Maç Toplam Korner",
                min_value=0,
                max_value=500,
                value=varsayilan_toplam_korner,
                step=1,
                key=f"{prefix}_kor_top",
            )
            toplam_serbest_vurus = st.number_input(
                "Son 5 Maç Toplam Serbest Vuruş",
                min_value=0,
                max_value=500,
                value=67,
                step=1,
                key=f"{prefix}_sv_top",
            )
            toplam_faul = st.number_input(
                "Son 5 Maç Toplam Faul",
                min_value=0,
                max_value=500,
                value=61,
                step=1,
                key=f"{prefix}_faul_top",
            )
        with k2:
            toplam_sari_kart = st.number_input(
                "Son 5 Maç Toplam Sarı Kart",
                min_value=0,
                max_value=100,
                value=10,
                step=1,
                key=f"{prefix}_sk_top",
            )
            toplam_kirmizi_kart = st.number_input(
                "Son 5 Maç Toplam Kırmızı Kart",
                min_value=0,
                max_value=50,
                value=1,
                step=1,
                key=f"{prefix}_kk_top",
            )

        saha = {
            "ev_mac": ev_mac,
            "ev_ag": ev_ag,
            "ev_yg": ev_yg,
            "ev_yuzde": ev_yuzde,
            "dep_mac": dep_mac,
            "dep_ag": dep_ag,
            "dep_yg": dep_yg,
            "dep_yuzde": dep_yuzde,
        }
        ist = {
            "kor_l": toplam_korner / 5.0,
            "kor_toplam": toplam_korner,
            "sv_l": toplam_serbest_vurus / 5.0,
            "faul": toplam_faul / 5.0,
            "sk": toplam_sari_kart / 5.0,
            "kk": toplam_kirmizi_kart / 5.0,
            "kart_toplam": toplam_sari_kart + toplam_kirmizi_kart,
        }
        return takim_adi, int(toplam_ag), int(toplam_yg), saha, ist


sol, sag = st.columns(2, gap="large")

with sol:
    t1_ad, t1_ag, t1_yg, t1_saha, t1_ist = takim_veri_girisi(
        "🏠 1. Takım (Ev Sahibi)",
        "Ev Sahibi Takım",
        "t1",
        (("Ev", 2, 0), ("Dep", 1, 1), ("Ev", 3, 1), ("Dep", 0, 1), ("Ev", 2, 1)),
        30,
    )

with sag:
    t2_ad, t2_ag, t2_yg, t2_saha, t2_ist = takim_veri_girisi(
        "✈️ 2. Takım (Deplasman)",
        "Deplasman Takımı",
        "t2",
        (("Dep", 1, 2), ("Ev", 2, 0), ("Dep", 0, 1), ("Ev", 1, 1), ("Dep", 1, 3)),
        22,
    )


if st.button("📊 TAKIMLARI ANALİZ ET", type="primary", use_container_width=True):
    with st.spinner("Hesaplanıyor..."):
        time.sleep(0.3)

        t1_oz_a = (
            (t1_saha.get("ev_ag") / t1_saha.get("ev_mac"))
            if t1_saha.get("ev_mac") > 0
            else t1_ag / 5.0
        )
        t1_oz_y = (
            (t1_saha.get("ev_yg") / t1_saha.get("ev_mac"))
            if t1_saha.get("ev_mac") > 0
            else t1_yg / 5.0
        )
        t1_carp = (
            0.85 + (t1_saha.get("ev_yuzde") / 333.0) if t1_saha.get("ev_mac") > 0 else 1.0
        )

        t2_oz_a = (
            (t2_saha.get("dep_ag") / t2_saha.get("dep_mac"))
            if t2_saha.get("dep_mac") > 0
            else t2_ag / 5.0
        )
        t2_oz_y = (
            (t2_saha.get("dep_yg") / t2_saha.get("dep_mac"))
            if t2_saha.get("dep_mac") > 0
            else t2_yg / 5.0
        )
        t2_carp = (
            0.85 + (t2_saha.get("dep_yuzde") / 333.0) if t2_saha.get("dep_mac") > 0 else 1.0
        )

        t1_kor_etki = min(max(1.0 + ((t1_ist.get("kor_l") - 5.0) * 0.025), 0.90), 1.15)
        t2_kor_etki = min(max(1.0 + ((t2_ist.get("kor_l") - 5.0) * 0.025), 0.90), 1.15)

        t1_xg = max(
            (
                (
                    (t1_oz_a * 0.6 + (t1_ag / 5.0) * 0.4)
                    + (t2_oz_y * 0.6 + (t2_yg / 5.0) * 0.4)
                )
                / 2.0
            )
            * 1.08
            * t1_carp
            * t1_kor_etki,
            0.1,
        )
        t2_xg = max(
            (
                (
                    (t2_oz_a * 0.6 + (t2_ag / 5.0) * 0.4)
                    + (t1_oz_y * 0.6 + (t1_yg / 5.0) * 0.4)
                )
                / 2.0
            )
            * t2_carp
            * t2_kor_etki,
            0.1,
        )

        ms1, msx, ms2, ust25, kg_var = 0.0, 0.0, 0.0, 0.0, 0.0
        skor_sozluk = {}
        for g1 in range(7):
            for g2 in range(7):
                p = float(poisson.pmf(g1, t1_xg) * poisson.pmf(g2, t2_xg))
                skor_sozluk[f"{g1}-{g2}"] = p
                if g1 > g2:
                    ms1 += p
                elif g1 == g2:
                    msx += p
                else:
                    ms2 += p
                if (g1 + g2) > 2.5:
                    ust25 += p
                if g1 > 0 and g2 > 0:
                    kg_var += p

        skor1 = max(skor_sozluk, key=skor_sozluk.get)
        olas1 = skor_sozluk.pop(skor1)
        skor2 = max(skor_sozluk, key=skor_sozluk.get)
        olas2 = skor_sozluk.pop(skor2)
        skor3 = max(skor_sozluk, key=skor_sozluk.get)
        olas3 = skor_sozluk.pop(skor3)

        sapma_sozluk = {}
        for g1 in range(7):
            for g2 in range(7):
                if f"{g1}-{g2}" not in (skor1, skor2, skor3):
                    sapma_sozluk[f"{g1}-{g2}"] = float(
                        poisson.pmf(g1, t1_xg * 1.15) * poisson.pmf(g2, t2_xg * 1.15)
                    )
        ekstra_s = max(sapma_sozluk, key=sapma_sozluk.get)
        ekstra_p = sapma_sozluk.get(ekstra_s)

        alt25 = 1.0 - ust25
        kg_yok = 1.0 - kg_var
        ust_secim = "2.5 ÜST OLUR" if ust25 >= alt25 else "2.5 ALT OLUR"
        ust_guven = max(ust25, alt25) * 100
        kg_secim = "KG VAR OLUR" if kg_var >= kg_yok else "KG YOK OLUR"
        kg_guven = max(kg_var, kg_yok) * 100

        st.divider()
        st.header(f"📈 {t1_ad} vs {t2_ad} - ANALİZ RAPORU ({datetime.now().strftime('%H:%M:%S')})")

        st.success(
            f"""
            ### 🏆 TAHMİNİ SKORLAR & ÖNERİLER
            * **1. Tahmini Skor:** **{skor1}** *(İhtimal: %{olas1*100:.1f})*
            * **2. Tahmini Skor:** **{skor2}** *(İhtimal: %{olas2*100:.1f})*
            * **3. Tahmini Skor:** **{skor3}** *(İhtimal: %{olas3*100:.1f})*
            * **⚡ %15 Sapma Paylı Ekstra Skor:** **{ekstra_s}** *(Sapmalı İhtimal: %{ekstra_p*100:.1f})*
            ---
            * **⚽ Maç Sonucu:** MS 1: **%{ms1*100:.1f}** | MS X: **%{msx*100:.1f}** | MS 2: **%{ms2*100:.1f}**
            * **🔥 Gol Barajı Tahmini:** **{ust_secim}** *(Güven: %{ust_guven:.1f})*
            * **🎯 Karşılıklı Gol Tahmini:** **{kg_secim}** *(Güven: %{kg_guven:.1f})*
            * **📊 Beklenen İstatistikler:** xG: **{t1_xg:.2f} - {t2_xg:.2f}** | Korner: **{(t1_ist.get('kor_l') + t2_ist.get('kor_l')):.1f}** | Sarı Kart: **{t1_ist.get('sk') + t2_ist.get('sk'):.1f}**
            """
        )
