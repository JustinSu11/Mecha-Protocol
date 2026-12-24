# python stats.py out.txt [studio log] : with a log, takes its MELEE lines into out.txt first; then the tables
import re,sys,collections,statistics as st
out=sys.argv[1]
if len(sys.argv)>2:
    L=[]
    for l in open(sys.argv[2],encoding='utf8',errors='replace'):
        m=re.search(r'(MELEE (?:\d+ duels|trace|gap|arm|RESULT).*?)\s*$',l)
        if m:L.append(m[1])
    open(out,'w',encoding='utf8',newline='\n').write('\n'.join(dict.fromkeys(L))+'\n')
L=open(out,encoding='utf8').read().split('\n')
A=collections.defaultdict(list)
for l in L:
    m=re.match(r'MELEE arm (\w+) (\w+) against (\w+) run (\d), punch 80: (\w+) after ([\d.]+) s',l)
    if not m:continue
    g=lambda p:(lambda r:float(r[1]) if r else None)(re.search(p,l))
    hit,end=g(r'hitting for ([\d.]+) s'),g(r'ended ([\d.]+) s after')
    d=dict(res=m[5],t=float(m[6]),me=g(r'left: itself ([\d.]+)%'),it=g(r'the other ([\d.]+)%'),hit=hit,end=end,at=g(r'with ([\d.]+)% of itself'),run=m[4],l=l)
    A[m[2],m[3],m[1]].append(d)
M=lambda v:'-' if not v else f'{st.median(v):.0f}%'
print(sum(map(len,A.values())),'duels')
for lv in('medium','good'):
    print(f'\n{lv}\n| | enemy | won/lost/nobody | left when it won | left of the enemy when it lost | hits | left at first hit |\n|---|---|---|---|---|---|---|')
    for me in('buzzsaw','buzzsawCloak','gorilla','gorillaCloak'):
        for it in('gunCar','gunWalker','full'):
            v=A.get((me,it,lv))
            if not v:continue
            c=collections.Counter(x['res'] for x in v);h=[x for x in v if x['end']]
            sh=f"{100*sum(x['hit'] for x in h)/sum(x['end'] for x in h):.0f}%" if h else '-'
            print(f"| {me} | {it} | {c['WON']}/{c['lost']}/{c['nobody']} | {M([x['me'] for x in v if x['res']=='WON'])} | {M([x['it'] for x in v if x['res']=='lost'])} | {sh} | {M([x['at'] for x in v if x['at'] is not None])} |")
print()
for me in('buzzsaw','buzzsawCloak','gorilla','gorillaCloak'):
    for lv in('medium','good'):
        c=collections.Counter(x['res'] for it in('gunCar','gunWalker') for x in A.get((me,it,lv),[]))
        print('equal Power',me,lv,f"{c['WON']}/{c['lost']}/{c['nobody']}")
for k,v in A.items():
    for x in v:
        if x['t']>80:print('LONG',k,'run',x['run'],x['res'],x['t'],'left',x['me'],x['it'],re.search(r'longest.*?least energy \S+',x['l'])[0])
        if x['at'] is None:print('NEVER HIT',k,x['l'][:200])
