-- tools/bin/lune.exe run tools/cost.luau    time and remembered numbers per car step, style by style
for _,l in {"Simcade","Fury","Arcade","Sim","Cinematic"} do local w=require("./world")("Skyline",l) local c=w.car(w.flat,0,0,30)
local C,sp=w.Core,w.spec local V=vector.create local t0=os.clock() local N=60000 local out={}
for i=1,N do C.step(sp,w.style,c.s,{right=c.R,up=c.U,look=vector.cross(c.U,c.R),pos=c.pos,vel=V(0,0,-30),ang=c.ang},{throttle=.6,brake=0,steer=.4},function(o,d,len) return o.y,V(0,1,0),w.DRY end,1/60,out) end
print(l,("%.1f us a step, %d numbers in %d attributes"):format((os.clock()-t0)/N*1e6,#C.FIELDS+(function() local n=0 for _ in w.style.state or {} do n+=1 end return n end)(),math.ceil((#C.FIELDS+(function() local n=0 for _ in w.style.state or {} do n+=1 end return n end)())/3))) end
