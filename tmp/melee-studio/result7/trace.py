# python trace.py arms.txt : means over the 4 traced duels of each version, by seconds since the start
import re,sys,math,collections
P=re.compile(r'MELEE trace (\S+) (\w+) (\d) ([\d.]+) me (\S+) (\S+) turned (\S+) up (\S+) speed (\S+) it (\S+) (\S+) speed (\S+) dealt (\S+) blades (\d+)')
D=collections.defaultdict(list)
for l in open(sys.argv[1],encoding='utf8'):
    m=P.match(l)
    if m:
        t,x,z,turn,up,v,a,b,w,d,n=map(float,m.groups()[3:]); 
        off=abs((math.degrees(math.atan2(-(a-x),-(b-z)))-turn+180)%360-180)
        D[m[1],m[2],m[3]].append((t,math.hypot(a-x,b-z),off,v,w,d,n))
for k in ('before','fixed','before-nolead','fixed-nolead','fifth-turn'):
    for lo,hi in((10,15),(15,20),(20,25),(25,30)):
        q=[s for K,v in D.items() if K[0]==k for s in v if lo<=s[0]<hi]
        e=[max((s for s in v if s[0]<hi),key=lambda s:s[0]) for K,v in D.items() if K[0]==k]
        f=lambda i:sum(s[i] for s in q)/len(q)
        print(f'{k:14} {lo}-{hi}s n{len(q):3} apart {f(1):4.0f} off {f(2):3.0f} speed {f(3):4.0f} full speed {f(4):3.0f} | at end dealt {sum(s[5] for s in e)/len(e):5.0f} blades',[int(s[6]) for s in e])
