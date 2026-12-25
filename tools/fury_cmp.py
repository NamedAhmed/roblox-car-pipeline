"""python tools/fury_cmp.py   Fury One in this kit against the original, on the original's own test rig. Prints the rows that differ by more than 1."""
import re,subprocess,os
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T='launch,spin,corner,fps,weave,settle,bump,lift,drift,micro,brakeslide,tip,speeds,swing,town'
run=lambda m:subprocess.run([os.path.abspath('tools/bin/lune.exe'),'run','tools/fury_same.luau',m,T],capture_output=True,text=True).stdout.splitlines()
with ThreadPoolExecutor() as e: a,b=e.map(run,('drove','port'))
num=lambda s:[float(v) for v in re.findall(r'-?\d+\.?\d*',s)]
same=0;bad=[]
for x,y in zip(a,b):
    p,q=num(x),num(y); same+=x==y
    d=max([abs(abs(u)-abs(v)) for u,v in zip(p,q)] or [0]) if len(p)==len(q) else 99
    if d>1.01: bad.append((d,x,y))
print(len(a),'/',len(b),'rows,',same,'identical,',len(bad),'differ by more than 1')
for d,x,y in sorted(bad,key=lambda t:-t[0]): print('%.1f\n  was %s\n  now %s'%(d,x[:220],y[:220]))
