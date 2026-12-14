"""5 hipotez testinin ders formülleriyle elle kodlanmış çekirdeği.
Dağılım fonksiyonları (cdf/ppf) için scipy.stats kullanılır; test istatistikleri formülden hesaplanır.
tail: 'two' (H1: !=), 'greater' (H1: >), 'less' (H1: <)
"""
import numpy as np
from scipy import stats

ALPHAS = (0.01, 0.05, 0.10)


def _p_and_crit(stat, dist, tail, alphas=ALPHAS):
    """dist: stats.norm veya stats.t(df) donmuş dağılımı."""
    if tail == "two":
        p = 2 * dist.sf(abs(stat))
        crit = {a: (-dist.ppf(1 - a / 2), dist.ppf(1 - a / 2)) for a in alphas}
        reject = {a: abs(stat) > crit[a][1] for a in alphas}
    elif tail == "greater":
        p = dist.sf(stat)
        crit = {a: dist.ppf(1 - a) for a in alphas}
        reject = {a: stat > crit[a] for a in alphas}
    elif tail == "less":
        p = dist.cdf(stat)
        crit = {a: dist.ppf(a) for a in alphas}
        reject = {a: stat < crit[a] for a in alphas}
    else:
        raise ValueError("tail: two / greater / less")
    return p, crit, reject


def _pack(name, stat, df, dist, tail, extra):
    p, crit, reject = _p_and_crit(stat, dist, tail)
    return dict(test=name, tail=tail, stat=stat, df=df, p=p, crit=crit,
                reject=reject, **extra)


def one_sample_t(x, mu0, tail="two"):
    x = np.asarray(x, float); n = len(x)
    xbar, s = x.mean(), x.std(ddof=1)
    t = (xbar - mu0) / (s / np.sqrt(n))
    return _pack("One-Sample t", t, n - 1, stats.t(n - 1), tail,
                 dict(n=n, xbar=xbar, s=s, mu0=mu0))


def one_prop_z(successes, n, p0, tail="two"):
    phat = successes / n
    se = np.sqrt(p0 * (1 - p0) / n)          # H0 altında p0 kullanılır
    z = (phat - p0) / se
    cond = (n * p0 >= 5) and (n * (1 - p0) >= 5)
    return _pack("One-Proportion z", z, None, stats.norm, tail,
                 dict(n=n, phat=phat, p0=p0, se=se, normal_cond=cond))


def welch_t(x1, x2, tail="two"):
    x1, x2 = np.asarray(x1, float), np.asarray(x2, float)
    n1, n2 = len(x1), len(x2)
    v1, v2 = x1.var(ddof=1), x2.var(ddof=1)
    se = np.sqrt(v1 / n1 + v2 / n2)
    t = (x1.mean() - x2.mean()) / se
    df = (v1 / n1 + v2 / n2) ** 2 / ((v1 / n1) ** 2 / (n1 - 1) + (v2 / n2) ** 2 / (n2 - 1))
    # Ders notu: df ondalıklıysa tablo için aşağı yuvarlanır; p-değeri için tam df kullanılır.
    return _pack("Independent (Welch) t", t, df, stats.t(df), tail,
                 dict(n1=n1, n2=n2, m1=x1.mean(), m2=x2.mean(), se=se, df_table=int(np.floor(df))))


def paired_t(before, after, tail="two"):
    d = np.asarray(after, float) - np.asarray(before, float)
    n = len(d)
    dbar, sd = d.mean(), d.std(ddof=1)
    t = dbar / (sd / np.sqrt(n))
    return _pack("Paired t", t, n - 1, stats.t(n - 1), tail,
                 dict(n=n, dbar=dbar, sd=sd))


def two_prop_z(x1, n1, x2, n2, tail="two"):
    p1, p2 = x1 / n1, x2 / n2
    pp = (x1 + x2) / (n1 + n2)               # H0: p1=p2 -> havuzlanmış oran
    se = np.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se
    cond = all(v >= 5 for v in (n1 * pp, n1 * (1 - pp), n2 * pp, n2 * (1 - pp)))
    return _pack("Two-Proportion z", z, None, stats.norm, tail,
                 dict(p1=p1, p2=p2, pooled=pp, se=se, normal_cond=cond))


def summary(r):
    dec = ", ".join(f"α={a}: {'RET' if r['reject'][a] else 'reddedilemez'}" for a in ALPHAS)
    df = "" if r["df"] is None else f" df={r['df']:.2f}"
    return f"{r['test']} [{r['tail']}] stat={r['stat']:.4f}{df} p={r['p']:.6f} | {dec}"
