# python stats.py out.txt [studio log] : with a log, takes its MELEE lines into out.txt first; then the tables
import re,sys,collections,statistics as st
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
    # Runs 11 to 14 are Buzzsaw's second round, with another blade damage
    B=A2 if int(m[4])>10 else A
    B[m[2].replace('Cloak',''),m[3],m[1]].append(dict(res=m[6],t=float(m[7]),me=g(r'left: itself ([\d.]+)%'),it=g(r'the other ([\d.]+)%'),hit=g(r'hitting for ([\d.]+) s'),end=g(r'ended ([\d.]+) s after'),at=g(r'with ([\d.]+)% of itself'),run=m[4],l=l))
M=lambda v,u='%':'-' if not v else f'{st.median(v):.0f}{u}'
C=lambda v:(lambda c:f"{c['WON']}/{c['lost']}/{c['nobody']}")(collections.Counter(x['res'] for x in v))
def cell(v):
    return f"{C(v)} | {M([x['me'] for x in v if x['res']=='WON'])} | {M([x['it'] for x in v if x['res']=='lost'])}"
print(sum(map(len,A.values())),'duels')
for lv in('good','medium'):
    print(f'\n**{lv}**\n\n| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost |\n|---|---|---|---|---|---|')
    for me,es in(('buzzsaw',('gunCarBig','gunWalkerBig')),('gorilla',('gunCar','gunWalker'))):
        for it in es:
            for s in('cloaked','350','700','1500'):
                print(f"| {me} | {it} | {s} | {cell(A[me,it,lv+'-'+s])} |")
print('\n**small-700, against `guns` (800 Power)**\n\n| | won/lost/nobody | seconds from first hit to the end | left when it won |\n|---|---|---|---|')
for me in('buzzsaw','gorilla'):
    v=A[me,'guns','small-700'];print(f"| {me} | {C(v)} | {', '.join(str(x['end']) for x in v)} | {M([x['me'] for x in v if x['res']=='WON'])} |")
print()
for lv in('good','medium'):
    for me in('buzzsaw','gorilla'):
        print('TOTAL',lv,me,C([x for k,v in A.items() if k[0]==me and k[2].startswith(lv) for x in v]),'by start',{s:C([x for k,v in A.items() if k[0]==me and k[2]==lv+'-'+s for x in v]) for s in('cloaked','350','700','1500')})
        v=[x for k,x_ in A.items() if k[0]==me and k[2].startswith(lv) for x in x_];h=[x for x in v if x['end']]
        print('   hits %.0f%% of the time, median length %.0f s'%(100*sum(x['hit'] for x in h)/sum(x['end'] for x in h),st.median(x['t'] for x in v)))
for k,v in A.items():
    for x in v:
        if x['t']>60:print('LONG',k,'run',x['run'],x['res'],x['t'],'left',x['me'],x['it'],re.search(r'longest.*?over 250 studs away \S+ s',x['l'])[0])
        if x['at'] is None:print('NEVER HIT',k,x['run'],x['res'],x['t'],x['me'],x['it'])
        if 'nobody left the floor' not in x['l']:print('FELL',k,x['run'])
if A2:
    print('\n**Second round, good**\n\n| | enemy | start | won/lost/nobody | left when it won | left of the enemy when it lost |\n|---|---|---|---|---|---|')
    for it in('gunCarBig','gunWalkerBig'):
        for s in('cloaked','350','700','1500'):print(f"| buzzsaw | {it} | {s} | {cell(A2['buzzsaw',it,'good-'+s])} |")
    print('TOTAL2',C([x for v in A2.values() for x in v]),{s:C([x for k,v in A2.items() if k[2]=='good-'+s for x in v]) for s in('cloaked','350','700','1500')})
