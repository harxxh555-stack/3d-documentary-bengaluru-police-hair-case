import sys; pct=sys.argv[1]; out=sys.argv[2]; tr=float(sys.argv[3]) if len(sys.argv)>3 else 1.0; sys.argv=['x']; import fogpass as F
c,D,m=F.unpack('../thumb/raw%s/T/0001.raw'%pct)
for L in m['lights']:
    if L['type']=='glow': L['I']*=tr
m['fog']['amb']=[a*k for a,k in zip(m['fog']['amb'],(.35,.55,.85))]
F.save(F.fogged(c,D,m),out,m)
