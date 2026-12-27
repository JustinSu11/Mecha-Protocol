"""The rock models of the first arena that every map uses, as one shape each, in studs, Blender's axes. -> rocks.npz, rocks.json"""
import re, json, base64, numpy as np, zstandard
T = '/tmp/wt14/tmp-map-look/'
s = open(T + 'MapLook_shared.rbxmx').read()
def text(name): 
    i = s.index(f'<Item class="Folder"><Properties><string name="Name">{name}</string>'); j = s.index('</Item></Item>', i); return ''.join(re.findall(r'CDATA\[(.*?)\]\]', s[i:j], re.S))
blob = zstandard.ZstdDecompressor().decompress(base64.b64decode(text('meshes')), max_output_size=1 << 30)
about = r'name = "([^"]+)", at = (\d+), corners = (\d+), triangles = (\d+), size = Vector3.new\(([^)]+)\)'
packed = {f[0]: f[1:] for f in re.findall(about, s)}
first = json.loads(zstandard.ZstdDecompressor().decompress(open(T + 'first.json.zst', 'rb').read(), max_output_size=1 << 30)); L = json.loads(first['list'])
print(list(L), len(L['models']), len(packed))
want = re.compile(r'^(Face\w+|CliffBlock\d|Boulder\d|Rubble\d|RubbleStrip\d|Spill|Stack\w*|Fin|Arch|Wall|Butte)$'); out, info = {}, {}
for m in L['models']:
    if not want.match(m['name']): continue
    V, F, parts = [], [], []
    for q in m['meshes']:
        if q['name'] not in packed: print('not packed', m['name'], q['name']); continue
        at, c, t, size = packed[q['name']]; at, c, t = int(at), int(c), int(t); size = np.array(size.split(','), float)
        p = (np.frombuffer(blob, '<u2', c * 3, at).reshape(3, c).T / 65535 - .5) * size; f = np.frombuffer(blob, '<u2', t * 3, at + c * 10).reshape(3, t).T
        F.append(f.astype(int) + sum(len(v) for v in V)); V.append(p + np.array(q['middle'])); parts.append((q['name'], q.get('material') or m.get('material'), q.get('color') or q.get('paint'), t, size.round(3).tolist(), q['middle']))
    if not V: continue
    v, f = np.concatenate(V), np.concatenate(F); out[m['name'] + '.v'] = np.c_[v[:, 0], -v[:, 2], v[:, 1]].astype('f4'); out[m['name'] + '.f'] = f; info[m['name']] = dict(group=m['group'], parts=parts)
    print(m['name'], m['group'], len(f), np.ptp(out[m['name'] + '.v'], axis=0).round(), out[m['name'] + '.v'].min(0).round(), [(q[0].split('_')[-1], q[1], q[2], q[3]) for q in parts])
np.savez_compressed('rocks.npz', **out); json.dump(info, open('rocks.json', 'w'))
