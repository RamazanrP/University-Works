"""Betimsel istatistikler, kovaryans matrisi, aykırı değer analizi ve keşif grafikleri."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data_prep import ROOT, load_data

NUMERIC_COLS = ["white_rating", "black_rating", "turns", "opening_ply"]
COL_LABELS = {
    "white_rating": "Beyaz Reyting (Elo)",
    "black_rating": "Siyah Reyting (Elo)",
    "turns": "Hamle Sayısı (turns)",
    "opening_ply": "Açılış Hamle Sayısı (opening_ply)",
}


def compute_descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Ödevin istediği tüm betimsel istatistikleri ve IQR aykırı değer sayılarını hesaplar."""
    rows = []
    for col in NUMERIC_COLS:
        s = df[col].dropna().astype(float)
        q1, q2, q3 = s.quantile([0.25, 0.50, 0.75])
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = int(((s < lower) | (s > upper)).sum())
        skew = float(s.skew())
        if abs(skew) < 0.2:
            shape = "Yaklaşık simetrik"
        elif skew > 0:
            shape = "Sağa çarpık"
        else:
            shape = "Sola çarpık"

        rows.append(
            {
                "Değişken": COL_LABELS[col],
                "Sütun": col,
                "n": len(s),
                "Ortalama": round(float(s.mean()), 2),
                "Medyan (Q2)": round(float(q2), 2),
                "Varyans": round(float(s.var(ddof=1)), 2),
                "Std. Sapma": round(float(s.std(ddof=1)), 2),
                "Min": round(float(s.min()), 2),
                "Q1": round(float(q1), 2),
                "Q3": round(float(q3), 2),
                "Max": round(float(s.max()), 2),
                "IQR": round(float(iqr), 2),
                "Alt Sınır": round(float(lower), 2),
                "Üst Sınır": round(float(upper), 2),
                "Aykırı Sayısı": outliers,
                "Aykırı (%)": round(100.0 * outliers / len(s), 2),
                "Çarpıklık": round(skew, 3),
                "Dağılım": shape,
            }
        )
    return pd.DataFrame(rows)


def compute_covariance(df: pd.DataFrame) -> pd.DataFrame:
    """Nicel değişkenler arası örneklem kovaryans matrisini döndürür."""
    return df[NUMERIC_COLS].cov().round(2)


def plot_numeric_distributions(df: pd.DataFrame, save_path: Path | None = None):
    """Nicel değişkenler için yan yana histogram ve boxplot grafiği üretir."""
    cols = ["white_rating", "turns", "opening_ply"]
    fig, axes = plt.subplots(len(cols), 2, figsize=(11, 8.5), gridspec_kw={"width_ratios": [2.2, 1]})
    fig.suptitle("Nicel Değişkenlerin Dağılımı (Histogram ve Kutu Grafiği)", fontsize=13, fontweight="bold")

    colors = ["#2563eb", "#0f766e", "#7c3aed"]
    for i, (col, c) in enumerate(zip(cols, colors)):
        s = df[col].dropna()
        ax_h, ax_b = axes[i, 0], axes[i, 1]

        ax_h.hist(s, bins=35, color=c, alpha=0.75, edgecolor="white")
        ax_h.axvline(s.mean(), color="#dc2626", linestyle="--", linewidth=1.4, label=f"Ort: {s.mean():.1f}")
        ax_h.axvline(s.median(), color="#111827", linestyle=":", linewidth=1.4, label=f"Medyan: {s.median():.1f}")
        ax_h.set_title(COL_LABELS[col], fontsize=10.5, fontweight="bold")
        ax_h.set_ylabel("Frekans")
        ax_h.legend(fontsize=8.5)
        ax_h.grid(alpha=0.25)

        ax_b.boxplot(s, orientation="horizontal", patch_artist=True,
                     boxprops=dict(facecolor=c, alpha=0.45),
                     medianprops=dict(color="#111827", linewidth=1.6),
                     flierprops=dict(marker="o", markersize=2.5, alpha=0.35, markerfacecolor=c))
        ax_b.set_title("Kutu Grafiği (Aykırılar)", fontsize=10)
        ax_b.set_yticks([])
        ax_b.grid(alpha=0.25, axis="x")

    fig.tight_layout(rect=[0, 0, 1, 0.96])
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    return fig


def plot_categorical_distributions(df: pd.DataFrame, save_path: Path | None = None):
    """Kategorik değişkenler (winner, victory_status, rated) için sütun grafikleri üretir."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    fig.suptitle("Kategorik Değişkenlerin Dağılımı", fontsize=13, fontweight="bold")

    specs = [
        ("winner", "Kazanan Taraf", {"white": "Beyaz", "black": "Siyah", "draw": "Beraberlik"}, ["#3b82f6", "#1e293b", "#94a3b8"]),
        ("victory_status", "Bitiş Şekli", {"resign": "Terk", "mate": "Mat", "outoftime": "Süre", "draw": "Beraberlik"}, ["#0f766e", "#2563eb", "#d97706", "#94a3b8"]),
        ("rated", "Maç Türü", {True: "Dereceli", False: "Derecesiz"}, ["#16a34a", "#64748b"]),
    ]
    for ax, (col, title, mapping, cols_c) in zip(axes, specs):
        vc = df[col].value_counts()
        labels = [mapping.get(k, str(k)) for k in vc.index]
        vals = vc.values
        bars = ax.bar(labels, vals, color=cols_c[:len(vals)], alpha=0.88)
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_ylabel("Maç Sayısı")
        ax.grid(alpha=0.25, axis="y")
        total = vals.sum()
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + total * 0.015, f"%{100*v/total:.1f}",
                    ha="center", va="bottom", fontsize=8.5, fontweight="bold")
        ax.set_ylim(0, max(vals) * 1.16)

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    return fig


def plot_elo_draw_and_white_adv(df: pd.DataFrame, save_path: Path | None = None):
    """Videoluk özel grafik: Elo yükseldikçe beraberlik artışı ve beyaz avantajının erimesi."""
    bins = [0, 1200, 1500, 1800, 2000, 2200, 9999]
    labels = ["<1200", "1200-1500", "1500-1800", "1800-2000", "2000-2200", ">2200"]
    tmp = df.copy()
    tmp["band"] = pd.cut(tmp["min_rating"], bins=bins, labels=labels)

    grp = tmp.groupby("band", observed=True).apply(
        lambda g: pd.Series({
            "n": len(g),
            "draw_pct": 100.0 * (g["winner"] == "draw").mean(),
            "white_share": 100.0 * (g["winner"] == "white").sum() / max(1, (g["winner"] != "draw").sum()),
        }),
        include_groups=False,
    )

    fig, ax1 = plt.subplots(figsize=(9.5, 4.4))
    x = np.arange(len(grp))

    bars = ax1.bar(x, grp["draw_pct"], width=0.52, color="#2563eb", alpha=0.72, label="Beraberlik Oranı (%)")
    ax1.set_ylabel("Beraberlik Oranı (%)", color="#1d4ed8", fontweight="bold")
    ax1.tick_params(axis="y", labelcolor="#1d4ed8")
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"{lb}\n(n={int(n)})" for lb, n in zip(grp.index, grp["n"])], fontsize=9)
    ax1.set_xlabel("İki Oyuncunun Minimum Elo Bandı")
    ax1.set_ylim(0, 16.5)
    ax1.grid(alpha=0.25, axis="y")
    for b, v in zip(bars, grp["draw_pct"]):
        ax1.text(b.get_x() + b.get_width() / 2, v - 1.1 if v > 5 else v + 0.35,
                 f"%{v:.1f}", ha="center", fontsize=8.5, fontweight="bold",
                 color="white" if v > 5 else "#1e3a8a")

    ax2 = ax1.twinx()
    ax2.plot(x, grp["white_share"], color="#dc2626", marker="o", linewidth=2.2, label="Beyaz Kazanma Payı (Beraberlik Hariç %)")
    ax2.axhline(50.0, color="#64748b", linestyle="--", linewidth=1.1, label="%50 Eşitlik Çizgisi")
    ax2.set_ylabel("Beyaz Kazanma Payı (%)", color="#b91c1c", fontweight="bold")
    ax2.tick_params(axis="y", labelcolor="#b91c1c")
    ax2.set_ylim(44, 58)
    for xi, v in zip(x, grp["white_share"]):
        ax2.text(xi, v + 0.55, f"%{v:.1f}", ha="center", fontsize=8.3, color="#b91c1c", fontweight="bold")

    fig.suptitle("Elo Yükseldikçe Beraberlik Artıyor, Beyaz Avantajı Eriyor", fontsize=12, fontweight="bold", y=0.99)
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, frameon=False, fontsize=8.5)
    fig.tight_layout(rect=[0, 0, 1, 0.91])
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    return fig


def plot_black_openings(df: pd.DataFrame, save_path: Path | None = None):
    """Siyahın açılış intikamı: En az 150 maç oynanan açılışlarda siyahın en güçlü olduğu ilk 6."""
    dec = df[df["winner"] != "draw"]
    g = dec.groupby("opening_family").agg(
        n=("winner", "size"),
        black_pct=("winner", lambda s: 100.0 * (s == "black").mean()),
    )
    top = g[g["n"] >= 150].sort_values("black_pct", ascending=False).head(6).iloc[::-1]

    fig, ax = plt.subplots(figsize=(8.8, 3.8))
    bars = ax.barh(top.index, top["black_pct"], color="#1e293b", alpha=0.86)
    ax.axvline(50.0, color="#dc2626", linestyle="--", linewidth=1.3, label="%50 Eşiği")
    ax.set_xlim(40, 70)
    ax.set_xlabel("Siyahın Kazanma Payı (Beraberlik Hariç, %)")
    ax.set_title("Siyahın Avantajı Tersine Çevirdiği Açılışlar (n ≥ 150)", fontsize=11.5, fontweight="bold")
    ax.grid(alpha=0.25, axis="x")
    for b, (idx, row) in zip(bars, top.iterrows()):
        ax.text(row["black_pct"] + 0.5, b.get_y() + b.get_height() / 2,
                f"%{row['black_pct']:.1f} (n={int(row['n'])})", va="center", fontsize=8.8, fontweight="bold")
    ax.legend(loc="lower right", fontsize=8.5)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    return fig


if __name__ == "__main__":
    out_dir = ROOT / "outputs"
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    df, meta = load_data()
    desc = compute_descriptive_stats(df)
    cov = compute_covariance(df)

    desc.to_csv(out_dir / "descriptive_stats.csv", index=False, encoding="utf-8-sig")
    cov.to_csv(out_dir / "covariance_matrix.csv", encoding="utf-8-sig")

    plot_numeric_distributions(df, fig_dir / "hist_box_numeric.png")
    plot_categorical_distributions(df, fig_dir / "categorical_charts.png")
    plot_elo_draw_and_white_adv(df, fig_dir / "elo_draw_and_white_adv.png")
    plot_black_openings(df, fig_dir / "black_openings.png")
    plt.close("all")
    print("Betimsel istatistikler ve grafikler kaydedildi.")
