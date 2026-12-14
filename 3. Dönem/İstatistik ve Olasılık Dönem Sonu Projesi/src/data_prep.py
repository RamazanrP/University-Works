"""Veri yükleme ve ön işleme modülü (Lichess games.csv)."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "games.csv"


def load_data(path: Path = DATA_PATH):
    """Ham veriyi okur, tekrar eden maçları temizler ve türetilmiş sütunları ekler."""
    raw = pd.read_csv(path)
    n_raw = len(raw)

    df = raw.drop_duplicates(subset="id").reset_index(drop=True)
    n_dups = n_raw - len(df)

    df["avg_rating"] = (df["white_rating"] + df["black_rating"]) / 2.0
    df["min_rating"] = np.minimum(df["white_rating"], df["black_rating"])
    df["rating_diff"] = df["white_rating"] - df["black_rating"]
    df["base_min"] = df["increment_code"].str.split("+").str[0].astype(float)
    df["opening_family"] = (
        df["opening_name"].str.split(":").str[0].str.split("|").str[0].str.strip()
    )
    df["w_win"] = (df["winner"] == "white").astype(int)
    df["b_win"] = (df["winner"] == "black").astype(int)

    meta = {
        "n_raw": n_raw,
        "n_clean": len(df),
        "n_duplicates_removed": n_dups,
        "missing_values": int(raw.isna().sum().sum()),
        "n_columns_raw": raw.shape[1],
    }
    return df, meta


def build_paired_players(df: pd.DataFrame, min_games: int = 3) -> pd.DataFrame:
    """Hem beyaz hem siyah taşlarla en az `min_games` maç oynamış aynı oyuncuları eşleştirir."""
    w = df.groupby("white_id").agg(
        win_rate_w=("w_win", "mean"),
        turns_w=("turns", "mean"),
        n_w=("w_win", "size"),
    )
    b = df.groupby("black_id").agg(
        win_rate_b=("b_win", "mean"),
        turns_b=("turns", "mean"),
        n_b=("b_win", "size"),
    )
    paired = w.join(b, how="inner")
    paired = paired[(paired["n_w"] >= min_games) & (paired["n_b"] >= min_games)].copy()
    paired["diff_win_rate"] = paired["win_rate_b"] - paired["win_rate_w"]
    return paired
