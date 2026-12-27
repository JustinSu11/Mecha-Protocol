"""effects.py <round json> <view>=<answer file> ...: what each choice of a look did to the grade"""

import sys, json, re, os, numpy as np

D = json.load(open(sys.argv[1]))
n = len(D)
G = []
L = []
for a in sys.argv[2:]:
    v, f = a.split("=")
    o = json.load(open(f"answers/{v}-order.json"))
    t = open(f).read()
    g = np.full(len(o), np.nan)
    l = [""] * len(o)
    for m in re.finditer(r"^\s*(\d+): *([\d.]+) *([A-Z\-]*)", t, re.M):
        i = o[int(m[1]) - 1]
        g[i] = float(m[2])
        l[i] = m[3]
    G.append(g)
    L.append(l)
G = np.array(G)
Z = G - np.nanmean(G, 1, keepdims=True)
m = Z.mean(0)
print("critics agree (correlation)", np.corrcoef(G)[0, 1].round(2) if len(G) > 1 else "-", "means", np.nanmean(G, 1).round(2))
names = [f"look{i}" for i in range(n)] + (["TODAY", "PAINTED"] if len(m) - n < 3 else ["TRIAL without tiles", "WINNER 2 without tiles", "TODAY"])[: len(m) - n]
for i in np.argsort(-m):
    print(names[i], G[:, i], [x[i] for x in L], {k: v for k, v in D[i].items()} if i < n and (np.argsort(-m).tolist().index(i) < 5) else "")
X = []
lab = []
for k in D[0]:
    vals = list(dict.fromkeys(json.dumps(d[k]) for d in D))
    vals.sort()
    for v in vals[1:]:
        X.append([json.dumps(d[k]) == v for d in D])
        lab.append(f"{k}: {v} instead of {vals[0]}")
X = np.column_stack([np.ones(n)] + [np.array(x, float) for x in X])
y = m[:n]
lam = np.eye(X.shape[1]) * 0.8
lam[0, 0] = 0
b = np.linalg.solve(X.T @ X + lam, X.T @ y)
res = y - X @ b
print("left over", res.std().round(2))
for i in np.argsort(-np.abs(b[1:])):
    print(f"{b[1:][i]:+.2f}  {lab[i]}")
