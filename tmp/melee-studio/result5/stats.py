import re,sys,statistics as st
med=lambda v:round(st.median(v),1) if v else None
W=[];
for f in sys.argv[1:]:
    d={}
    for l in open(f,encoding='utf8'):
        m=re.match(r'MELEE duel (\w+) against (\w+) run (\d), punch (\d+): (\w+) after ([\d.]+)',l)
        if not m:continue
        def g(p):
            x=re.search(p,l); return float(x[1]) if x else None
        r=dict(o=m[2],run=m[3],res=m[5],t=float(m[6]),hit=g(r'first hit ([\d.]+) s'),gap=g(r'longest ([\d.]+)'),still=g(r'stood still ([\d.]+)'),away=g(r'studs away ([\d.]+) s \|'),end=g(r'ended ([\d.]+)'),first=g(r'weapon off after ([\d.]+) s'),last=g(r'its last after ([\d.]+) s'),me=g(r'itself ([\d.]+)%, the'),ot=g(r'the other ([\d.]+)%'),pun=g(r'threw (\d+)'),dmg=g(r'second, ([\d.]+) in all'))
        d.setdefault((m[4],m[1]),[]).append(r); W.append((m[4],m[1],m[2],m[5]))
    print('==',f)
    for k,v in sorted(d.items(),key=lambda x:(-int(x[0][0]=='80'),x[0][1])):
        w=[r['end'] for r in v if r['res']=='WON']
        print(k,'/'.join(str(sum(r['res']==x for r in v)) for x in('WON','lost','nobody')),'| hit',min(r['hit'] or 999 for r in v),max(r['hit'] or 999 for r in v),'| gap',med([r['gap'] for r in v]),max(r['gap'] for r in v),'| wonend',med(w),min(w or [0]),max(w or [0]),'| still',round(sum(r['still'] for r in v),1),'away',round(sum(r['away'] for r in v),1),{o:''.join(r['res'][0] for r in v if r['o']==o) for o in('guns','lopsided','starter','full')})
        F=[r['first'] for r in v if r['first']];L=[r['last'] for r in v if r['last']]
        print('    first off n',len(F),'med',med(F),'last off n',len(L),'med',med(L),'| dmg/punch-ish',[(r['o'],r['run'],r['first'],r['last'],r['pun'],r['me'],r['ot']) for r in v])
        for r in v:
            if r['gap']>15:print('    GAP',r['o'],r['run'],r['res'],r['gap'],'still',r['still'],'away',r['away'])
print('== wins by enemy, all files')
for p in('80','100'):
    for k in('buzzsaw','buzzsawCloak','gorilla','gorillaCloak'):
        print(p,k,{o:f"{sum(x==(p,k,o,'WON') for x in W)}/{sum(x[:3]==(p,k,o) for x in W)}" for o in('guns','lopsided','starter','full')})
