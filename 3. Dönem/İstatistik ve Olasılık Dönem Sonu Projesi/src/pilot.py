"""Pilot: önerilen 5 araştırma sorusunun veride neye benzediğine hızlı bakış (arayüzden önce)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import hypothesis as h

ROOT = pathlib.Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "games.csv")
n0 = len(df)
df = df.drop_duplicates(subset="id").reset_index(drop=True)   # aynı maç birden fazla kez girilmiş
print(f"Ön işleme: {n0} -> {len(df)} maç ({n0 - len(df)} tekrar silindi)\n")

# Q1 tek örneklem t (çift yönlü): ortalama beyaz reyting 1500'den farklı mı?
print("Q1", h.summary(h.one_sample_t(df.white_rating, 1500, "two")))

# Q2 tek oran z (sağ): beraberlik dışı maçlarda beyaz oranı > 0.5 mi?
dec = df[df.winner != "draw"]
print("Q2", h.summary(h.one_prop_z((dec.winner == "white").sum(), len(dec), 0.5, "greater")),
      f"| beyaz oranı={(dec.winner=='white').mean():.4f}, n={len(dec)}")

# Q3 bağımsız t (çift yönlü): dereceli vs derecesiz maçların hamle sayısı
r = h.welch_t(df[df.rated].turns, df[~df.rated].turns, "two")
print("Q3", h.summary(r), f"| ort dereceli={r['m1']:.2f}, derecesiz={r['m2']:.2f}")

# Q4 iki oran z (sağ): yüksek reytingli maçlarda terk oranı > düşük reytingli maçlarda mı?
avg = (df.white_rating + df.black_rating) / 2
hi, lo = df[avg >= 1800], df[avg < 1500]
r = h.two_prop_z((hi.victory_status == "resign").sum(), len(hi), (lo.victory_status == "resign").sum(), len(lo), "greater")
print("Q4", h.summary(r), f"| yüksek={r['p1']:.4f} (n={len(hi)}), düşük={r['p2']:.4f} (n={len(lo)})")

# Q5 bağımlı t (çift yönlü): aynı oyuncunun beyaz vs siyah maçlarında ortalama hamle sayısı
w = df.groupby("white_id").turns.agg(["mean", "size"])
b = df.groupby("black_id").turns.agg(["mean", "size"])
both = w.join(b, how="inner", suffixes=("_w", "_b"))
both = both[(both.size_w >= 3) & (both.size_b >= 3)]
r = h.paired_t(both.mean_w, both.mean_b, "two")
print("Q5", h.summary(r), f"| oyuncu sayısı={r['n']}, ort fark (siyah-beyaz)={r['dbar']:.3f}")
