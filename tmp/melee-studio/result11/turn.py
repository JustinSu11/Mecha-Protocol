import re,sys,math,statistics as st,collections
# run 1 traces: how each mech turns while it drives. Both enemies share a name, so take the pairs whose time step is one trace
for f in sys.argv[1:]:
    L=collections.defaultdict(list)
    for l in open(f,encoding='utf8'):
        m=re.match(r'MELEE trace (\S+) (\w+) 1 ([\d.]+) me (\S+) (\S+) turned (\S+) up (\S+) speed (\S+) it (\S+) (\S+) speed (\S+)',l)
        if m:L[m[1],m[2]].append([float(x) for x in m.groups()[2:]])
    R=collections.defaultdict(list);T=collections.defaultdict(list);U=collections.defaultdict(list)
    for (arm,me),v in L.items():
        for i,x in enumerate(v):
            for y in v[i+1:i+7]:
                dt=y[0]-x[0]
                if .4<dt<.75 and math.hypot(y[1]-x[1],y[2]-x[2])<=1.3*max(x[5],y[5])*dt+5:
                    w=abs((y[3]-x[3]+180)%360-180)/dt; s=(x[5]+y[5])/2
                    k=me.replace('Cloak','')
                    if w>20 and s>40:R[k].append(s/math.radians(w));T[k].append(w);U[k].append((x[4]+y[4])/2)
                    break
    for k in R:print(f[-26:],k,'while turning: %.0f deg/s, circle of %.0f studs (radius), nose up %.0f (median)'%(st.median(T[k]),st.median(R[k]),st.median(U[k])),len(R[k]))
