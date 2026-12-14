"""BLM2011 Dönem Projesi — Lichess Satranç Verisi Hipotez Testleri Arayüzü (Streamlit)."""
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from data_prep import load_data, build_paired_players
from descriptive import (
    compute_descriptive_stats,
    compute_covariance,
    plot_numeric_distributions,
    plot_categorical_distributions,
    plot_elo_draw_and_white_adv,
    plot_black_openings,
)
from analysis import run_all_tests, build_summary_table, plot_distribution

st.set_page_config(page_title="BLM2011 — Lichess Hipotez Testleri", layout="wide")


@st.cache_data
def get_all():
    df, meta = load_data()
    desc = compute_descriptive_stats(df)
    cov = compute_covariance(df)
    results = run_all_tests(df)
    summary = build_summary_table(results)
    paired = build_paired_players(df, min_games=3)
    return df, meta, desc, cov, results, summary, paired


df, meta, desc, cov, results, summary, paired = get_all()

st.title("♟️ BLM2011 — Lichess Satranç Verisi Üzerinde Hipotez Testleri")
st.caption("Ana Tema: Satrançta Beyaz Avantajı Gerçek mi, Siyah Nasıl Cevap Veriyor? | Veri: Kaggle Lichess (games.csv)")

page = st.sidebar.radio(
    "Bölüm Seçin",
    [
        "1. Veri Seti ve Ön İşleme",
        "2. Betimsel İstatistikler ve Grafikler",
        "3. Hipotez Testleri (Q1–Q7)",
        "4. Özel Bulgular (Yüksek Elo & Siyah Gözlüğü)",
    ],
)

if page == "1. Veri Seti ve Ön İşleme":
    st.subheader("Veri Seti Özeti")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ham Gözlem", f"{meta['n_raw']:,}")
    c2.metric("Silinen Tekrar (id)", f"{meta['n_duplicates_removed']:,}")
    c3.metric("Temiz Maç Sayısı", f"{meta['n_clean']:,}")
    c4.metric("Eşleştirilmiş Oyuncu (Q5)", f"{len(paired):,}")

    st.markdown(
        """
        **Kaynak:** [Kaggle — Chess Game Dataset (Lichess)](https://www.kaggle.com/datasets/datasnaek/chess)  
        **Ön İşleme Adımları:**
        1. Eksik değer kontrolü yapıldı (ham veride `0` eksik değer).
        2. Aynı `id` ile birden fazla kez kaydedilmiş **945 tekrar satırı** temizlendi (`20.058 → 19.113` tekil maç).
        3. Analizler için `avg_rating`, `min_rating`, `rating_diff`, `opening_family` türetilmiş sütunları oluşturuldu.
        4. Bağımlı örneklem testi (**Q5**) için `white_id` ve `black_id` sütunları eşleştirilerek her iki renkte en az 3'er maçı bulunan **820 ortak oyuncu** tablosu türetildi.
        """
    )
    st.subheader("Temizlenmiş Veri Önizlemesi (İlk 10 Satır)")
    st.dataframe(
        df[["id", "rated", "turns", "victory_status", "winner", "white_rating", "black_rating", "opening_family", "opening_ply"]].head(10),
        use_container_width=True,
    )

elif page == "2. Betimsel İstatistikler ve Grafikler":
    st.subheader("Nicel Değişkenler — Betimsel İstatistikler ve Aykırı Değerler (1,5 × IQR)")
    st.dataframe(desc, use_container_width=True, hide_index=True)

    st.subheader("Nicel Değişkenler Arası Kovaryans Matrisi")
    st.dataframe(cov, use_container_width=True)
    st.info(
        "**Kovaryans Yorumu:** `white_rating` ve `black_rating` arasındaki çok yüksek pozitif kovaryans "
        f"(**{cov.loc['white_rating', 'black_rating']:,.1f}**), Lichess eşleştirme sisteminin birbirine yakın reytingli oyuncuları eşleştirdiğini doğrulamaktadır."
    )

    st.subheader("Histogram ve Kutu Grafikleri (Boxplot)")
    fig_num = plot_numeric_distributions(df)
    st.pyplot(fig_num)
    plt.close(fig_num)

    st.subheader("Kategorik Değişken Dağılımları")
    fig_cat = plot_categorical_distributions(df)
    st.pyplot(fig_cat)
    plt.close(fig_cat)

elif page == "3. Hipotez Testleri (Q1–Q7)":
    st.subheader("Tüm Testlerin Özet ve Doğrulama Tablosu (α = 0,01 / 0,05 / 0,10)")
    st.dataframe(summary, use_container_width=True, hide_index=True)

    st.divider()
    col_sel, col_a = st.columns([3, 1])
    titles = [r["title"] for r in results]
    chosen_title = col_sel.selectbox("Detaylı İncelemek İstediğiniz Testi Seçin:", titles)
    alpha = col_a.select_slider("Anlamlılık Düzeyi (α)", options=[0.01, 0.05, 0.10], value=0.05)

    item = next(r for r in results if r["title"] == chosen_title)
    r = item["res"]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Test İstatistiği (Elle)", f"{r['stat']:.4f}")
    m2.metric("p-Değeri (Elle)", "< 0.0001" if r["p"] < 0.0001 else f"{r['p']:.4f}")
    m3.metric("Kütüphane Doğrulama", f"{item['lib_stat']:.4f}")
    karar = "H₀ REDDEDİLİR" if r["reject"][alpha] else "H₀ REDDEDİLEMEZ"
    m4.metric(f"Karar (α = {alpha})", karar)

    fig_dist = plot_distribution(item, alpha=alpha)
    st.pyplot(fig_dist)
    plt.close(fig_dist)

    left, right = st.columns(2)
    with left:
        st.markdown(
            f"""
            - **Araştırma Sorusu:** {item['question']}
            - **Hipotezler:** `{item['h0']}` &nbsp;|&nbsp; `{item['h1']}`
            - **Test Türü & Yönü:** {item['test_type_tr']} — *{item['tail_tr']}*
            - **Seçim Gerekçesi:** {item['rationale']}
            - **Varsayımlar:** {item['assumptions']}
            - **Örneklem Özeti:** {item['sample_summary']}
            """
        )
    with right:
        crit_rows = []
        for a in (0.01, 0.05, 0.10):
            c = r["crit"][a]
            c_str = f"±{c[1]:.4f}" if isinstance(c, tuple) else f"{c:.4f}"
            crit_rows.append({
                "α": a,
                "Kritik Değer": c_str,
                "Karar": "H₀ Reddedilir" if r["reject"][a] else "H₀ Reddedilemez",
            })
        st.markdown("**α Düzeylerine Göre Karşılaştırma**")
        st.dataframe(pd.DataFrame(crit_rows), use_container_width=True, hide_index=True)
        st.caption(f"Doğrulama kütüphanesi: `{item['lib_name']}` (p = {item['lib_p']:.6f})")

    st.success(f"**İstatistiksel Yorum:** {item['interpretation']}")

else:
    st.subheader("1. Yüksek Elo'da Beraberlik Artışı ve Beyaz Avantajının Erimesi (Q6 Destek Grafiği)")
    fig_elo = plot_elo_draw_and_white_adv(df)
    st.pyplot(fig_elo)
    plt.close(fig_elo)
    st.markdown(
        "İki oyuncunun da reytingi yükseldikçe beraberlik oranı **%3,6'dan %13,5'e** (yaklaşık 4 katına) çıkmakta, "
        "aynı anda beyazın beraberlik dışı kazanma payı **%54,7'den %47,8'e** gerilemektedir."
    )

    st.subheader("2. Siyahın Açılış İntikamı (n ≥ 150 Maç)")
    fig_op = plot_black_openings(df)
    st.pyplot(fig_op)
    plt.close(fig_op)
    st.markdown(
        "Genel veride beyaz avantajlı görünse de **Sicilian Defense** (*n = 2.473*), **Indian Game** ve **Van't Kruijs Opening** gibi açılışlarda "
        "siyah avantajı tamamen tersine çevirip %52–%64 bandında kazanmaktadır."
    )
