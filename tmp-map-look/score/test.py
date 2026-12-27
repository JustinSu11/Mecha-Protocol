import json, numpy as np
from scipy.stats import rankdata
R = json.load(open('/tmp/lab/score/rows.json')); R = [r for r in R if None not in r['grades']]
G = np.array([r['grades'] for r in R], float); K = list(R[0]['f']); F = np.array([[r['f'][k] for k in K] for r in R])
F = np.where(np.isnan(F), np.nanmean(F, 0), F); M = np.array([r['map'] for r in R]); Q = np.array([r['round'] for r in R])
T = {'average': G.mean(1), 'ground': G[:, 0], 'rocks': G[:, 1], 'light': G[:, 4]}
print(len(R), 'sets; average grade', G.mean().round(2), 'spread between sets', G.mean(1).std().round(2), 'min/max', G.mean(1).min(), G.mean(1).max())
rng = np.random.default_rng(0)
def inside(x): return x - np.array([x[M == m].mean(0) for m in M])
def rho(X, y): X = np.apply_along_axis(rankdata, 0, X); y = rankdata(y); X = (X - X.mean(0)) / X.std(0); y = (y - y.mean()) / y.std(); return (X * y[:, None]).mean(0)
for name, y in T.items():
    for how in ('all', 'inside a map'):
        X, t = (F, y) if how == 'all' else (inside(F), inside(y)); r = rho(X, t)
        def shuffled():
            i = np.arange(len(t))
            for m in np.unique(M):
                w = np.flatnonzero(M == m); i[w] = rng.permutation(w)
            return t[i] if how != 'all' else rng.permutation(t)
        top = np.array([abs(rho(X, shuffled())).max() for _ in range(400)]); o = np.argsort(-abs(r))[:4]
        print(f'{name:8s} {how:13s} chance alone reaches {np.quantile(top, .95):.2f} | ' + ', '.join(f'{K[i]} {r[i]:+.2f} (p {(top >= abs(r[i])).mean():.2f})' for i in o))
# does a model of the best measures foresee grades of rounds it never saw?
def ridge(A, b, l): A1 = np.c_[A, np.ones(len(A))]; return np.linalg.solve(A1.T @ A1 + l * np.diag([1] * A.shape[1] + [0]), A1.T @ b)
Z = (F - F.mean(0)) / F.std(0)
for name, y in T.items():
    for l in (10, 100):
        out = np.zeros(len(y)); base = np.zeros(len(y))
        for q in np.unique(Q):
            a = Q != q; w = ridge(Z[a], y[a], l); out[~a] = np.c_[Z[~a], np.ones((~a).sum())] @ w; base[~a] = [y[a & (M == m)].mean() for m in M[~a]]
        print(name, 'penalty', l, 'error of the script', abs(out - y).mean().round(2), 'of just guessing the map\'s mean', abs(base - y).mean().round(2), 'rank agreement', rho(out[:, None], y)[0].round(2), 'inside a map', rho(inside(out)[:, None], inside(y))[0].round(2))
