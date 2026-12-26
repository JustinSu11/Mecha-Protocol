import sys; sys.path.insert(0,'/tmp/look3')
from glb import every,key
import json,re,collections
ids=json.load(open('/tmp/every/models/assets.json'))
a={k:key(v) for k,v in every('/tmp/out30').items()}; new=every('/tmp/out33'); b={k:key(v) for k,v in new.items()}
same=[k for k in b if a.get(k)==b[k]]; ch=[k for k in b if k in a and a[k]!=b[k]]; add=[k for k in b if k not in a]
print(len(a),len(b),'same',len(same),'changed',len(ch),'new',len(add),'no id though same',[k for k in same if k not in ids][:20])
g=lambda l: collections.Counter(re.split('[_0-9]',k)[0] for k in l).most_common(60)
print(g(ch)); print(g(add))
json.dump({'changed':ch,'new':add},open('/tmp/look3/diff.json','w'))
print('triangles',sum(len(new[k][3]) for k in ch+add))
