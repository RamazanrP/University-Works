"""Sentetik verilerle elle kodlanan formülleri scipy'ın hazır fonksiyonlarına karşı doğrular."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
import numpy as np
from scipy import stats
import hypothesis as h

rng = np.random.default_rng(0)
x = rng.normal(1600, 250, 2000)
y = rng.normal(1590, 260, 1500)
b = rng.normal(60, 30, 800); a = b + rng.normal(1.5, 8, 800)

def cmp(name, mine, ref):
    ok = np.isclose(mine, ref, rtol=1e-8, atol=1e-12)
    print(f"{'OK ' if ok else 'FARK'} {name}: elle={mine:.8f} scipy={ref:.8f}")

for tail, alt in (("two", "two-sided"), ("greater", "greater"), ("less", "less")):
    r = h.one_sample_t(x, 1500, tail); s = stats.ttest_1samp(x, 1500, alternative=alt)
    cmp(f"1-örneklem t {tail} stat", r["stat"], s.statistic); cmp(f"1-örneklem t {tail} p", r["p"], s.pvalue)
    r = h.welch_t(x, y, tail); s = stats.ttest_ind(x, y, equal_var=False, alternative=alt)
    cmp(f"Welch {tail} stat", r["stat"], s.statistic); cmp(f"Welch {tail} p", r["p"], s.pvalue)
    r = h.paired_t(b, a, tail); s = stats.ttest_rel(a, b, alternative=alt)
    cmp(f"Paired {tail} stat", r["stat"], s.statistic); cmp(f"Paired {tail} p", r["p"], s.pvalue)

# oran testleri: statsmodels yok, binom/normal ile bağımsız kontrol
r = h.one_prop_z(10300, 20000, 0.5, "greater")
z = (10300 / 20000 - 0.5) / np.sqrt(0.25 / 20000)
cmp("1-oran z stat", r["stat"], z); cmp("1-oran z p", r["p"], stats.norm.sf(z))
r = h.two_prop_z(900, 3000, 700, 3000, "two")
pp = 1600 / 6000; z2 = (0.3 - 700 / 3000) / np.sqrt(pp * (1 - pp) * (2 / 3000))
cmp("2-oran z stat", r["stat"], z2); cmp("2-oran z p", r["p"], 2 * stats.norm.sf(abs(z2)))

print(); print(h.summary(h.one_sample_t(x, 1500, "two")))
print(h.summary(h.one_prop_z(10300, 20000, 0.5, "greater")))
