# python stats.py out.txt [studio log] : with a log, takes its MELEE lines into out.txt first; then the tables
import re,sys,collections,statistics as st
sys.stdout.reconfigure(encoding='utf8')
out=sys.argv[1]
if len(sys.argv)>2:
    L=[]
    for l in open(sys.argv[2],encoding='utf8',errors='replace'):
        m=re.search(r'(MELEE (?:\d+ duels|trace|gap|arm|tally|RESULT).*?)\s*$',l)
        if m:L.append(m[1])
    open(out,'w',encoding='utf8',newline='\n').write('\n'.join(dict.fromkeys(L))+'\n')
A=collections.defaultdict(list)
A2=collections.defaultdict(list)
for l in open(out,encoding='utf8').read().split('\n'):
    m=re.match(r'MELEE arm (\S+) (\w+) against (\w+) run (\d+), punch (\d+): (\w+) after ([\d.]+) s',l)
    if not m:continue
    g=lambda p:(lambda r:float(r[1]) if r else None)(re.search(p,l))
    # Runs 11 to 14 are the second round of a mech, with another damage
    B=A2 if int(m[4])>10 else A
    B[m[2].replace('Cloak',''),m[3],m[1]].append(dict(res=m[6],t=float(m[7]),me=g(r'left: itself ([\d.]+)%'),it=g(r'the other ([\d.]+)%'),hit=g(r'hitting for ([\d.]+) s'),end=g(r'ended ([\d.]+) s after'),at=g(r'with ([\d.]+)% of itself'),first=g(r'first hit ([\d.]+) s'),back=g(r'came back ([\d.]+) times'),run=m[4],l=l))
STARTS=('cloaked','350','700','1500','3000')
ENEMIES=(('buzzsaw',('gunCarBig','gunWalkerBig')),('gorilla',('gunCar','gunWalker')))
M=lambda v,u='%':'-' if not v else f'{st.median(v):.0f}{u}'
C=lambda v:'-' if not v else (lambda c:f"{c['WON']}/{c['lost']}/{c['nobody']+c['FELL']}")(collections.Counter(x['res'] for x in v))
def table(A,lv):
    print(f'\n| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost | first hit after | came back | seconds of hits |\n|---|---|---|---|---|---|---|---|---|')
    for me,es in ENEMIES:
        for it in es:
            for s in STARTS:
                v=A.get((me,it,lv+'-'+s))
                if not v:continue
                h=[x for x in v if x['end'] is not None]
                print(f"| {me} | {it} | {s} | {C(v)} | {M([x['me'] for x in v if x['res']=='WON'])} | {M([x['it'] for x in v if x['res']=='lost'])} | {M([x['first'] for x in h],' s')} | {M([x['back'] for x in h],'x')} | {M([x['hit'] for x in h],' s')} |")
def totals(A,lv):
    for me,es in ENEMIES:
        P=[(k,x) for k,v in A.items() if k[0]==me and k[2].startswith(lv) for x in v]
        if not P:continue
        v=[x for _,x in P];h=[x for x in v if x['end']]
        print('TOTAL',lv,me,C(v),'by start',{s:C([x for k,x in P if k[2]==lv+'-'+s]) for s in STARTS},'by enemy',{e:C([x for k,x in P if k[1]==e]) for e in es})
        print('   hits %.0f%% of the time after the first, median length %.0f s, came back %.1f times, %.1f s of hits on average, never hit %d'%(100*sum(x['hit'] for x in h)/max(1,sum(x['end'] for x in h)),st.median(x['t'] for x in v),st.mean(x['back'] for x in h) if h else 0,st.mean(x['hit'] for x in h) if h else 0,len([x for x in v if x['at'] is None])))
print(sum(map(len,A.values())),'duels, second round',sum(map(len,A2.values())))
for lv in('good','medium'):
    print(f'\n**{lv}**');table(A,lv)
print('\n**small-700, against `guns` (800 Power)**\n\n| | won/lost/nobody | seconds from first hit to the end | left when it won |\n|---|---|---|---|')
for me in('buzzsaw','gorilla'):
    v=A[me,'guns','small-700'];print(f"| {me} | {C(v)} | {', '.join(str(x['end']) for x in v)} | {M([x['me'] for x in v if x['res']=='WON'])} |")
if A2:
    print('\n**Second round, good**');table(A2,'good')
print()
for lv in('good','medium'):totals(A,lv)
if A2:print('SECOND ROUND');totals(A2,'good')
for B in(A,A2):
    for k,v in B.items():
        for x in v:
            if x['t']>60:print('LONG',k,'run',x['run'],x['res'],x['t'],'left',x['me'],x['it'],re.search(r'longest.*?over \d+ studs away \S+ s',x['l'])[0])
            if x['at'] is None:print('NEVER HIT',k,x['run'],x['res'],x['t'],x['me'],x['it'])
            if 'nobody left the floor' not in x['l']:print('FELL',k,x['run'])
