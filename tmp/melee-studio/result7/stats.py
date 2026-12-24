import re,sys,collections,statistics as st
src,out=sys.argv[1:3]
L=[]
for l in open(src,encoding='utf8',errors='replace'):
    m=re.search(r'(MELEE (?:\d+ duels|trace|gap|arm|RESULT).*?)\s*$',l)
    if m:L.append(m[1])
D=list(dict.fromkeys(L)); print('raw',len(L),'unique',len(D)); L=D
open(out,'w',encoding='utf8',newline='\n').write('\n'.join(L)+'\n')
A=collections.defaultdict(list)
for l in L:
    m=re.match(r'MELEE arm (\S+) (\w+) against full run (\d), punch 80: (\w+) after ([\d.]+) s',l)
    if m:
        g=lambda p:float(re.search(p,l)[1])
        hit=g(r'hitting for ([\d.]+) s'); end=g(r'ended ([\d.]+) s after')
        off=re.search(r'first weapon off after (\S+) s',l)[1]
        a,b=re.search(r'straight ahead (\d+) and (\d+)',l).groups()
        A[m[1]].append((m[2],m[4],hit/end*100,int(a),int(b),off,g(r'in the first half second, ([\d.]+) in all'),g(r'least energy ([\d.]+)'),g(r'stood still ([\d.]+)'),float(m[5]),hit,end))
for k in ('before','fixed','before-nolead','fixed-nolead','fifth-turn'):
    v=A[k];w=collections.Counter(x[1] for x in v)
    print(k,len(v),dict(w),'share pooled %.0f med %.0f (%.0f-%.0f)'%(100*sum(x[10] for x in v)/sum(x[11] for x in v),st.median(x[2] for x in v),min(x[2] for x in v),max(x[2] for x in v)),'ahead',sum(x[3] for x in v),sum(x[4] for x in v),'gun off',sum(x[5]!='-' for x in v),'dmg med',st.median(x[6] for x in v),'energy',sorted(x[7] for x in v),'still',[x[8] for x in v if x[8]>5])
