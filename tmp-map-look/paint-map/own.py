"""own.py <map> <model> <size> <mesh=paint,...>: adds a map's own rock to <map>.npz/.json beside rocks.npz"""
import sys, json, os, re, numpy as np
m, name, size, how = sys.argv[1], sys.argv[2], float(sys.argv[3]), dict(q.split('=') for q in sys.argv[4].split(',')) if len(sys.argv) > 4 else {}
d = json.load(open(f'/tmp/arenas14/{m}/pieces.json')); z = np.load(f'/tmp/arenas14/{m}/meshes.npz'); model = next(x for x in d['models'] if x['name'] == name)
V, F, parts = [], [], []
for q in model['meshes']:
    p = z[q['name'] + '.places'].astype(float); p = p - (p.min(0) + p.max(0)) / 2; f = z[q['name'] + '.triangles'].reshape(-1, 3).astype(int); size_ = np.ptp(p, axis=0)
    F.append(f + sum(map(len, V))); V.append(p + np.array(q['middle'])); paint = next((v for k, v in how.items() if k in q['name']), None); parts.append((q['name'], q.get('material'), paint, len(f), size_.round(3).tolist(), q['middle']))
v, f = np.concatenate(V), np.concatenate(F); a = dict(np.load(f'{m}.npz')) if os.path.exists(f'{m}.npz') else {}; b = json.load(open(f'{m}.json')) if os.path.exists(f'{m}.json') and 'rock' not in json.load(open(f'{m}.json')) else {}
a[name + '.v'] = np.c_[v[:, 0], -v[:, 2], v[:, 1]].astype('f4'); a[name + '.f'] = f; b[name] = dict(group='fixed', parts=parts, size=size); np.savez_compressed(f'{m}.npz', **a); json.dump(b, open(f'{m}.json', 'w')); print(name, len(f), v.min(0).round(), v.max(0).round(), [(q[0], q[3]) for q in parts])
