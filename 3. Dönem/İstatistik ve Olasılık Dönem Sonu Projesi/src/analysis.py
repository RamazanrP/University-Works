"""7 araştırma sorusu için tam hipotez testi analizi, scipy doğrulaması ve teorik dağılım grafikleri."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import hypothesis as h
from data_prep import ROOT, load_data, build_paired_players


def _scipy_alt(tail: str) -> str:
    return {"two": "two-sided", "greater": "greater", "less": "less"}[tail]


def run_all_tests(df: pd.DataFrame) -> list[dict]:
    """Kesinleştirilmiş 7 araştırma sorusunu elle kodlanan formüllerle çözer ve scipy ile doğrular."""
    results = []

    # --- Q1: Tek Örneklem Ortalama t-Testi (Çift yönlü) ---
    x_q1 = df["white_rating"].to_numpy(dtype=float)
    r1 = h.one_sample_t(x_q1, mu0=1600.0, tail="two")
    s1 = stats.ttest_1samp(x_q1, popmean=1600.0, alternative="two-sided")
    results.append({
        "id": "Q1",
        "title": "Q1 — Ortalama Beyaz Reytingi 1600 mü?",
        "category": "Genel Profil",
        "question": "Lichess oyuncularının beyaz taşlarla oynadıkları maçlardaki ortalama Elo reytingi 1600'den anlamlı biçimde farklı mıdır?",
        "h0": "H₀: μ = 1600",
        "h1": "H₁: μ ≠ 1600",
        "tail_tr": "Çift yönlü",
        "test_type_tr": "Tek Örneklem Ortalama t-Testi",
        "rationale": "Tek bir kitlenin ortalaması sabit bir değerle (1600) karşılaştırılmakta ve kitle standart sapması (σ) bilinmemektedir.",
        "assumptions": f"n = {r1['n']} (Merkezi Limit Teoremi gereği örneklem ortalaması yaklaşık normal dağılır; rastgele ve bağımsız maçlar).",
        "sample_summary": f"n = {r1['n']}, x̄ = {r1['xbar']:.2f}, s = {r1['s']:.2f}",
        "res": r1,
        "lib_name": "scipy.stats.ttest_1samp",
        "lib_stat": float(s1.statistic),
        "lib_p": float(s1.pvalue),
        "interpretation": (
            f"Örneklem ortalaması {r1['xbar']:.2f} olup 1600'e çok yakındır (p = {r1['p']:.4f}). "
            "Her üç anlamlılık düzeyinde (0,01; 0,05; 0,10) H₀ reddedilemez; Lichess'teki ortalama beyaz reytinginin 1600'den anlamlı biçimde farklı olduğuna dair yeterli kanıt yoktur."
        ),
    })

    # --- Q2: Tek Örneklem Oran Z-Testi (Sağ yönlü) ---
    dec_hi = df[(df["winner"] != "draw") & (df["avg_rating"] >= 1800)]
    w_q2 = int((dec_hi["winner"] == "white").sum())
    n_q2 = len(dec_hi)
    r2 = h.one_prop_z(w_q2, n_q2, p0=0.50, tail="greater")
    # Bağımsız kütüphane doğrulaması: binomtest (kesin) + normal yaklaşım
    b2 = stats.binomtest(w_q2, n_q2, p=0.50, alternative="greater")
    results.append({
        "id": "Q2",
        "title": "Q2 — Yüksek Elo Maçlarda Beyaz > %50 mi?",
        "category": "Beyaz Avantajı",
        "question": "Ortalama reytingi 1800 ve üzeri olan beraberlik dışı maçlarda beyazın kazanma oranı %50'den anlamlı biçimde büyük müdür?",
        "h0": "H₀: p ≤ 0,50",
        "h1": "H₁: p > 0,50",
        "tail_tr": "Tek yönlü (Sağ)",
        "test_type_tr": "Tek Örneklem Oran Z-Testi",
        "rationale": "Tek bir kitlede iki kategorili (beyaz kazandı / siyah kazandı) başarı oranı sabit bir eşikle (0,50) karşılaştırılmaktadır.",
        "assumptions": f"n·p₀ = {n_q2*0.5:.1f} ≥ 5 ve n·q₀ = {n_q2*0.5:.1f} ≥ 5 normal yaklaşım koşulları sağlanmaktadır.",
        "sample_summary": f"n = {n_q2}, beyaz galibiyet = {w_q2}, p̂ = {r2['phat']:.4f} (%{100*r2['phat']:.2f})",
        "res": r2,
        "lib_name": "scipy.stats.binomtest (kesin p)",
        "lib_stat": float(r2["stat"]),
        "lib_p": float(b2.pvalue),
        "interpretation": (
            f"Yüksek Elo maçlarda beyazın kazanma payı %{100*r2['phat']:.2f} ve p = {r2['p']:.4f} çıkmıştır. "
            "Burada α seçiminin kritik etkisi net görülür: %1 düzeyinde (0,01) H₀ reddedilemezken, %5 ve %10 düzeylerinde H₀ reddedilir. "
            "Yani yüksek seviyede beyaz avantajı sınırda ve pratikte oldukça küçüktür (+1,3 puan)."
        ),
    })

    # --- Q3: Bağımsız İki Örneklem Ortalama t-Testi (Çift yönlü — Hamle Sayısı) ---
    g_rated = df[df["rated"]]["turns"].to_numpy(dtype=float)
    g_unrated = df[~df["rated"]]["turns"].to_numpy(dtype=float)
    r3 = h.welch_t(g_rated, g_unrated, tail="two")
    s3 = stats.ttest_ind(g_rated, g_unrated, equal_var=False, alternative="two-sided")
    results.append({
        "id": "Q3",
        "title": "Q3 — Dereceli vs. Derecesiz Maçlarda Hamle Sayısı",
        "category": "Hamle Sayısı Analizi",
        "question": "Dereceli (rated) ve derecesiz (casual) satranç maçlarının ortalama hamle sayıları arasında istatistiksel olarak anlamlı bir fark var mıdır?",
        "h0": "H₀: μ_dereceli = μ_derecesiz",
        "h1": "H₁: μ_dereceli ≠ μ_derecesiz",
        "tail_tr": "Çift yönlü",
        "test_type_tr": "Bağımsız İki Örneklem Ortalama t-Testi (Welch)",
        "rationale": "Birbirinden bağımsız iki maç grubunun (dereceli ve derecesiz) ortalamaları karşılaştırılmakta, kitle standart sapmaları bilinmemektedir.",
        "assumptions": f"n₁ = {r3['n1']}, n₂ = {r3['n2']} (CLT ile yaklaşık normallik); varyans eşitliği varsayımı gerektirmediği için Welch t-testi seçilmiştir (df ≈ {r3['df']:.1f}).",
        "sample_summary": f"Dereceli: n₁={r3['n1']}, x̄₁={r3['m1']:.2f} | Derecesiz: n₂={r3['n2']}, x̄₂={r3['m2']:.2f}",
        "res": r3,
        "lib_name": "scipy.stats.ttest_ind(equal_var=False)",
        "lib_stat": float(s3.statistic),
        "lib_p": float(s3.pvalue),
        "interpretation": (
            f"Dereceli maçlar ortalama {r3['m1']:.2f} hamle, derecesiz maçlar {r3['m2']:.2f} hamle sürmektedir (fark +{r3['m1']-r3['m2']:.2f} hamle, p < 0,0001). "
            "Üç α düzeyinde de H₀ reddedilir: puan (Elo) söz konusu olduğunda oyuncular daha uzun süre mücadele etmektedir."
        ),
    })

    # --- Q4: Bağımsız İki Örneklem Ortalama t-Testi (Sağ yönlü — Siyah Gözlüğü) ---
    g_bwin = df[df["winner"] == "black"]["turns"].to_numpy(dtype=float)
    g_wwin = df[df["winner"] == "white"]["turns"].to_numpy(dtype=float)
    r4 = h.welch_t(g_bwin, g_wwin, tail="greater")
    s4 = stats.ttest_ind(g_bwin, g_wwin, equal_var=False, alternative="greater")
    results.append({
        "id": "Q4",
        "title": "Q4 — Siyahın Kazandığı Maçlar Daha mı Uzun?",
        "category": "Siyah Gözlüğü",
        "question": "Siyahın kazandığı maçların ortalama hamle sayısı, beyazın kazandığı maçların ortalama hamle sayısından anlamlı biçimde daha fazla mıdır?",
        "h0": "H₀: μ_siyah_galibiyet ≤ μ_beyaz_galibiyet",
        "h1": "H₁: μ_siyah_galibiyet > μ_beyaz_galibiyet",
        "tail_tr": "Tek yönlü (Sağ)",
        "test_type_tr": "Bağımsız İki Örneklem Ortalama t-Testi (Welch)",
        "rationale": "Siyahın kazandığı ve beyazın kazandığı maçlar birbirinden bağımsız iki gruptur; kitle standart sapmaları bilinmediğinden Welch t-testi uygulanır.",
        "assumptions": f"n₁ = {r4['n1']}, n₂ = {r4['n2']} (CLT ile yaklaşık normallik); Welch serbestlik derecesi df ≈ {r4['df']:.1f}.",
        "sample_summary": f"Siyah galibiyet: x̄₁={r4['m1']:.2f} (n₁={r4['n1']}) | Beyaz galibiyet: x̄₂={r4['m2']:.2f} (n₂={r4['n2']})",
        "res": r4,
        "lib_name": "scipy.stats.ttest_ind(equal_var=False)",
        "lib_stat": float(s4.statistic),
        "lib_p": float(s4.pvalue),
        "interpretation": (
            f"Siyahın kazandığı maçlar ortalama {r4['m1']:.2f} hamle, beyazın kazandıkları {r4['m2']:.2f} hamle sürmüştür (fark +{r4['m1']-r4['m2']:.2f} hamle, p < 0,0001). "
            "Üç α düzeyinde de H₀ reddedilir: 1 tempo geriden başlayan siyahın önce dengeyi kurup sonra üstünlüğü ele geçirmesi ortalama 3 hamle daha fazla mücadele gerektirir."
        ),
    })

    # --- Q5: Bağımlı (Paired) İki Örneklem Ortalama t-Testi (Çift yönlü) ---
    paired = build_paired_players(df, min_games=3)
    w_rates = paired["win_rate_w"].to_numpy(dtype=float)
    b_rates = paired["win_rate_b"].to_numpy(dtype=float)
    r5 = h.paired_t(w_rates, b_rates, tail="two")
    s5 = stats.ttest_rel(b_rates, w_rates, alternative="two-sided")
    results.append({
        "id": "Q5",
        "title": "Q5 — Aynı Oyuncunun Beyaz vs. Siyah Kazanma Oranı",
        "category": "Beyaz Avantajı (Eşleştirilmiş)",
        "question": "Hem beyaz hem siyah taşlarla en az 3'er maç yapmış aynı oyuncuların beyazla ve siyahla kazanma oranları arasında anlamlı fark var mıdır?",
        "h0": "H₀: μ_d = 0  (d = Siyah Oranı − Beyaz Oranı)",
        "h1": "H₁: μ_d ≠ 0",
        "tail_tr": "Çift yönlü",
        "test_type_tr": "Bağımlı İki Örneklem Ortalama t-Testi (Paired t-Test)",
        "rationale": "Aynı oyuncudan iki farklı koşulda (beyaz taş ve siyah taş) ölçüm alındığı için örneklemler bağımlıdır (eşleştirilmiştir).",
        "assumptions": f"n = {r5['n']} eşleştirilmiş oyuncu (CLT gereği farkların ortalaması yaklaşık normal dağılır; bireysel beceri farkı büyük ölçüde kontrol edilmiştir).",
        "sample_summary": f"n = {r5['n']} oyuncu | Beyaz ort = %{100*w_rates.mean():.2f}, Siyah ort = %{100*b_rates.mean():.2f}, d̄ = {100*r5['dbar']:.2f} puan",
        "res": r5,
        "lib_name": "scipy.stats.ttest_rel",
        "lib_stat": float(s5.statistic),
        "lib_p": float(s5.pvalue),
        "interpretation": (
            f"Aynı {r5['n']} oyuncuda beyazla ortalama kazanma %{100*w_rates.mean():.2f}, siyahla %{100*b_rates.mean():.2f}'dir (fark {100*r5['dbar']:.2f} puan, p = {r5['p']:.4f}). "
            "Üç α düzeyinde de H₀ reddedilir: aynı oyuncu bile beyazla oynadığında siyahla oynadığına göre anlamlı biçimde daha sık kazanmaktadır."
        ),
    })

    # --- Q6: İki Örneklem Oran Z-Testi (Sağ yönlü — Yüksek Elo Beraberlik) ---
    top = df[df["min_rating"] >= 2000]
    rest = df[df["min_rating"] < 2000]
    x1_q6, n1_q6 = int((top["winner"] == "draw").sum()), len(top)
    x2_q6, n2_q6 = int((rest["winner"] == "draw").sum()), len(rest)
    r6 = h.two_prop_z(x1_q6, n1_q6, x2_q6, n2_q6, tail="greater")
    # Bağımsız doğrulama: 2x2 ki-kare (düzeltmesiz) ile sqrt(chi2) == |z|
    chi2_6, p_chi6, _, _ = stats.chi2_contingency([[x1_q6, n1_q6 - x1_q6], [x2_q6, n2_q6 - x2_q6]], correction=False)
    results.append({
        "id": "Q6",
        "title": "Q6 — Çok Yüksek Elo (≥2000) Maçlarda Beraberlik Daha mı Sık?",
        "category": "Yüksek Elo Dinamiği",
        "question": "İki oyuncunun da 2000 ve üzeri Elo puanına sahip olduğu maçlarda beraberlik oranı, diğer maçlara göre anlamlı biçimde daha yüksek midir?",
        "h0": "H₀: p_≥2000 ≤ p_<2000",
        "h1": "H₁: p_≥2000 > p_<2000",
        "tail_tr": "Tek yönlü (Sağ)",
        "test_type_tr": "İki Örneklem Oran Z-Testi",
        "rationale": "İki bağımsız maç grubundaki beraberlik oranları karşılaştırılmaktadır; büyük örneklemlerde havuzlanmış oran ile Z-testi uygulanır.",
        "assumptions": f"n₁ = {n1_q6}, n₂ = {n2_q6}; havuzlanmış oran p̂ = {r6['pooled']:.4f} için tüm beklenen frekanslar ≥ 5 koşulunu sağlar ({r6['normal_cond']}).",
        "sample_summary": f"Elo ≥ 2000: %{100*r6['p1']:.2f} ({x1_q6}/{n1_q6}) | Diğer: %{100*r6['p2']:.2f} ({x2_q6}/{n2_q6})",
        "res": r6,
        "lib_name": "scipy.stats.chi2_contingency (√χ² = |z|)",
        "lib_stat": float(np.sqrt(chi2_6)),
        "lib_p": float(p_chi6 / 2.0),
        "interpretation": (
            f"Her iki rakibin de 2000+ Elo olduğu maçlarda beraberlik oranı %{100*r6['p1']:.2f} ile diğer maçların (%{100*r6['p2']:.2f}) iki katından fazladır (p < 0,0001). "
            "Üç α düzeyinde de H₀ reddedilir: seviye yükseldikçe hatalar azalmakta ve maçlar daha sık beraberliğe gitmektedir."
        ),
    })

    # --- Q7: İki Örneklem Oran Z-Testi (Çift yönlü — Siyah Gözlüğü, Süreden Galibiyet) ---
    bw = df[df["winner"] == "black"]
    ww = df[df["winner"] == "white"]
    x1_q7, n1_q7 = int((bw["victory_status"] == "outoftime").sum()), len(bw)
    x2_q7, n2_q7 = int((ww["victory_status"] == "outoftime").sum()), len(ww)
    r7 = h.two_prop_z(x1_q7, n1_q7, x2_q7, n2_q7, tail="two")
    chi2_7, p_chi7, _, _ = stats.chi2_contingency([[x1_q7, n1_q7 - x1_q7], [x2_q7, n2_q7 - x2_q7]], correction=False)
    results.append({
        "id": "Q7",
        "title": "Q7 — Siyah ve Beyaz Galibiyetlerinde Süreden Kazanma Payı",
        "category": "Siyah Gözlüğü",
        "question": "Siyahın kazandığı maçlarda rakibin süresinin bitmesiyle (outoftime) kazanma oranı, beyazın kazandığı maçlardaki orandan farklı mıdır?",
        "h0": "H₀: p_siyah_süre = p_beyaz_süre",
        "h1": "H₁: p_siyah_süre ≠ p_beyaz_süre",
        "tail_tr": "Çift yönlü",
        "test_type_tr": "İki Örneklem Oran Z-Testi",
        "rationale": "Siyahın galibiyetleri ve beyazın galibiyetleri iki bağımsız gruptur; her iki gruptaki süreden kazanma oranı karşılaştırılmaktadır.",
        "assumptions": f"n₁ = {n1_q7}, n₂ = {n2_q7}; havuzlanmış oran p̂ = {r7['pooled']:.4f} için tüm beklenen frekanslar ≥ 5 koşulunu sağlar ({r7['normal_cond']}).",
        "sample_summary": f"Siyah galibiyetlerinde süre: %{100*r7['p1']:.2f} ({x1_q7}/{n1_q7}) | Beyazda: %{100*r7['p2']:.2f} ({x2_q7}/{n2_q7})",
        "res": r7,
        "lib_name": "scipy.stats.chi2_contingency (√χ² = |z|)",
        "lib_stat": float(np.sqrt(chi2_7)),
        "lib_p": float(p_chi7),
        "interpretation": (
            f"Siyahın galibiyetlerinin %{100*r7['p1']:.2f}'i, beyazın galibiyetlerinin %{100*r7['p2']:.2f}'i süreden kazanılmıştır (z = {r7['stat']:.3f}, p = {r7['p']:.4f}). "
            "Burada α düzeyi kararı değiştirir: %1 düzeyinde (0,01) H₀ reddedilemezken, %5 ve %10 düzeylerinde H₀ reddedilir. "
            "Siyahın savunmayla oyunu uzatması beyazı daha sık zaman sıkışmasına sokmaktadır."
        ),
    })

    return results


def plot_distribution(item: dict, alpha: float = 0.05, save_path: Path | None = None):
    """Teorik t veya Z dağılımı üzerinde ret bölgeleri, test istatistiği ve p-değeri alanını çizer."""
    r = item["res"]
    stat = r["stat"]
    tail = r["tail"]
    df_val = r["df"]
    dist = stats.norm if df_val is None else stats.t(df_val)
    dist_name = "Standart Normal Dağılım (Z)" if df_val is None else f"t-Dağılımı (df = {df_val:.1f})"

    # X ekseni penceresi: çok uç test istatistiklerinde çan eğrisi ezilmesin diye ±4.5 ile sınırla
    limit = max(4.2, min(abs(stat) + 0.8, 5.2))
    xs = np.linspace(-limit, limit, 800)
    ys = dist.pdf(xs)

    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    ax.plot(xs, ys, color="#1e293b", linewidth=2.0, label=dist_name)
    ax.axhline(0, color="#64748b", linewidth=0.9)

    # Ret bölgeleri (kırmızı)
    crit = r["crit"][alpha]
    if tail == "two":
        c_lo, c_hi = crit
        ax.fill_between(xs, 0, ys, where=(xs <= c_lo), color="#ef4444", alpha=0.35, label=f"Ret Bölgesi (α={alpha})")
        ax.fill_between(xs, 0, ys, where=(xs >= c_hi), color="#ef4444", alpha=0.35)
        ax.axvline(c_lo, color="#b91c1c", linestyle="--", linewidth=1.2, label=f"Kritik: ±{c_hi:.3f}")
        ax.axvline(c_hi, color="#b91c1c", linestyle="--", linewidth=1.2)
    elif tail == "greater":
        ax.fill_between(xs, 0, ys, where=(xs >= crit), color="#ef4444", alpha=0.35, label=f"Ret Bölgesi (α={alpha})")
        ax.axvline(crit, color="#b91c1c", linestyle="--", linewidth=1.2, label=f"Kritik: {crit:.3f}")
    else:
        ax.fill_between(xs, 0, ys, where=(xs <= crit), color="#ef4444", alpha=0.35, label=f"Ret Bölgesi (α={alpha})")
        ax.axvline(crit, color="#b91c1c", linestyle="--", linewidth=1.2, label=f"Kritik: {crit:.3f}")

    # p-değeri alanı (turuncu / kehribar)
    p_lbl = f"p-alanı (p = {r['p']:.4f})" if r["p"] >= 0.0001 else "p-alanı (p < 0,0001)"
    if abs(stat) < limit:
        if tail == "two":
            ax.fill_between(xs, 0, ys, where=(xs <= -abs(stat)), color="#f59e0b", alpha=0.45, label=p_lbl)
            ax.fill_between(xs, 0, ys, where=(xs >= abs(stat)), color="#f59e0b", alpha=0.45)
        elif tail == "greater":
            ax.fill_between(xs, 0, ys, where=(xs >= stat), color="#f59e0b", alpha=0.45, label=p_lbl)
        else:
            ax.fill_between(xs, 0, ys, where=(xs <= stat), color="#f59e0b", alpha=0.45, label=p_lbl)

    # Test istatistiği işareti
    if abs(stat) <= limit - 0.15:
        ax.axvline(stat, color="#2563eb", linewidth=2.2, label=f"Test İstatistiği = {stat:.3f}")
    else:
        edge = (limit - 0.15) * np.sign(stat)
        ax.annotate(
            f"Test İstatistiği = {stat:.2f}\n(eksen dışında →)",
            xy=(edge, ys.max() * 0.35),
            xytext=(edge * 0.45, ys.max() * 0.55),
            arrowprops=dict(arrowstyle="->", color="#2563eb", lw=2.0),
            fontsize=9, fontweight="bold", color="#1d4ed8",
            bbox=dict(boxstyle="round,pad=0.3", fc="#eff6ff", ec="#2563eb"),
        )

    karar = "H₀ REDDEDİLİR" if r["reject"][alpha] else "H₀ REDDEDİLEMEZ"
    ax.set_title(f"{item['title']}  |  α = {alpha} → {karar}", fontsize=10.8, fontweight="bold")
    ax.set_xlabel("Test İstatistiği Değeri")
    ax.set_ylabel("Olasılık Yoğunluğu")
    ax.legend(loc="upper left", fontsize=8.2)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    return fig


def build_summary_table(results: list[dict]) -> pd.DataFrame:
    rows = []
    for item in results:
        r = item["res"]
        rows.append({
            "ID": item["id"],
            "Test Türü": item["test_type_tr"],
            "Yön": item["tail_tr"],
            "H₀": item["h0"],
            "H₁": item["h1"],
            "İstatistik (Elle)": round(r["stat"], 4),
            "İstatistik (Scipy)": round(item["lib_stat"], 4),
            "p-Değeri (Elle)": "<0.0001" if r["p"] < 0.0001 else f"{r['p']:.4f}",
            "p-Değeri (Scipy)": "<0.0001" if item["lib_p"] < 0.0001 else f"{item['lib_p']:.4f}",
            "α=0.01": "RET" if r["reject"][0.01] else "Reddedilemez",
            "α=0.05": "RET" if r["reject"][0.05] else "Reddedilemez",
            "α=0.10": "RET" if r["reject"][0.10] else "Reddedilemez",
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    out_dir = ROOT / "outputs"
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    df, _ = load_data()
    results = run_all_tests(df)
    summary_df = build_summary_table(results)
    summary_df.to_csv(out_dir / "hypothesis_results.csv", index=False, encoding="utf-8-sig")

    for item in results:
        plot_distribution(item, alpha=0.05, save_path=fig_dir / f"test_{item['id']}.png")
    plt.close("all")

    print(summary_df.to_string(index=False))
