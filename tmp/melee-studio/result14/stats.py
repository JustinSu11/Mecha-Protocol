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
D=[]
for l in open(out,encoding='utf8'):
    m=re.match(r'MELEE arm (\S+)-(\w+) (\w+) against (\w+) run (\d+), punch \d+: (\w+) after ([\d.]+) s',l)
    if not m:continue
    g=lambda p:(lambda r:float(r[1]) if r else None)(re.search(p,l))
    D.append(dict(set=m[1],start=m[2],it=m[4],run=int(m[5]),res=m[6],t=float(m[7]),first=g(r'first hit ([\d.]+) s'),dealt=g(r'half second, ([\d.]+) in all'),hit=g(r'hitting for ([\d.]+) s'),back=g(r'came back ([\d.]+) times'),end=g(r'ended ([\d.]+) s after'),fell='nobody left the floor' not in l))
STARTS=('cloaked','350','700','1500','3000')
C=lambda v:'-' if not v else (lambda c:f"{c['WON']}/{c['lost']}/{c['nobody']+c['FELL']}")(collections.Counter(x['res'] for x in v))
def share(v):return '-' if not v else '%.0f%%'%(100*sum(x['res']=='WON' for x in v)/len(v))
def row(n,v):
    h=[x for x in v if x['end']]
    a=(sum(x['hit'] for x in h),sum(x['end'] for x in h),sum(x['dealt'] for x in h)) if h else None
    return f"| {n} | {len(v)} | {C(v)} | {share(v)} | "+(f"{100*a[0]/a[1]:.0f}% | {st.mean(x['back'] for x in h):.1f} | {st.mean(x['hit'] for x in h):.1f} | {a[2]/a[1]:.0f}" if h else '- | - | - | -')+f" | {len(v)-len(h)} | {st.median(x['t'] for x in v):.0f} s |"
sets=sorted({x['set'] for x in D},key=lambda s:(s=='match',s=='medium',s))
print(len(D),'duels\n\n| | duels | won/lost/nobody | won | hits, share of the time after the first | came back | seconds of hits | damage a second after the first hit | never hit | median length |\n|---|---|---|---|---|---|---|---|---|---|')
for s in sets:print(row(s,[x for x in D if x['set']==s]))
print('\n| | enemy | cloaked | 350 studs | 700 | 1500 | 3000 | all |\n|---|---|---|---|---|---|---|---|')
for s in sets:
    if s=='match':continue
    for it in('gunCarBig','gunWalkerBig','both'):
        v=[x for x in D if x['set']==s and it in(x['it'],'both')]
        print(f"| {s} | {it} | "+' | '.join(C([x for x in v if x['start']==a]) for a in STARTS)+f" | {C(v)} |")
print('\n| match, against | 700 studs | 1500 | all | seconds from the first hit to the end |\n|---|---|---|---|---|')
for it in('starter','guns','botOne','botTwo'):
    v=[x for x in D if x['set']=='match' and x['it']==it]
    print(f"| {it} | {C([x for x in v if x['start']=='700'])} | {C([x for x in v if x['start']=='1500'])} | {C(v)} | "+', '.join('no hit' if x['end'] is None else f"{x['end']:.1f} ({x['res']})" for x in v)+' |')
f=[x for x in D if x['fell']];print('\nFELL',len(f),[(x['set'],x['start'],x['it'],x['run']) for x in f])
