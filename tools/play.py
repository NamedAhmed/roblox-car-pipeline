"""Small helpers for play tests. python tools/play.py start|stop|log|state|lua "<client luau>"|keys "W:2000 +D:400 -D ..." """
import sys,time
from studio import Studio
LOG='local o={} for _,l in game:GetService("LogService"):GetLogHistory() do if l.messageType==Enum.MessageType.MessageError or l.messageType==Enum.MessageType.MessageWarning then local m=l.message:sub(1,260) if not table.find(o,m) then table.insert(o,m) end end end return table.concat(o,"\\n",math.max(1,#o-11),#o)'
STATE='return game.ReplicatedStorage.Probe:Invoke()'
def keys(s,txt):
    a=[]
    for t in txt.split():
        k,_,ms=t.partition(':')
        if k[0] in '+-': a.append(dict(action='keyDown' if k[0]=='+' else 'keyUp',key_code=k[1:]))
        elif k!='wait': a+= [dict(action='keyDown',key_code=k)]
        if ms: a.append(dict(action='wait',wait_time_ms=int(ms)))
        if k[0] not in '+-' and k!='wait': a.append(dict(action='keyUp',key_code=k))
    return s.call('user_keyboard_input',datamodel_type='Client',actions=a)
if __name__=='__main__':
    s=Studio(); s.limit=100
    for c in sys.argv[1:]:
        k,_,v=c.partition('=')
        if k=='start': # Studio's own play command can hang for good, the test service does not
            s.limit=20; live=lambda dm: s.lua('return game:IsLoaded() and "up" or "up"',dm).strip()=='up'
            s.lua('game:GetService("ScriptDebuggerService"):SetExceptionBreakMode(Enum.DebugBreakModeType.Never)','Edit') # else one error freezes the whole game without a word
            s.lua('task.spawn(function() game:GetService("StudioTestService"):ExecutePlayModeAsync("t") end)','Edit'); ok=False
            for _ in range(30):
                time.sleep(2)
                try:
                    if live('Client') and live('Server'): ok=True; break
                except TimeoutError: pass
            s.limit=100; print('Game Started' if ok else 'PLAY DID NOT START')
        elif k=='stop':
            r=s.lua('game:GetService("StudioTestService"):EndTest("stop") return "Game Stopped"','Server'); time.sleep(4); print(r[:60])
        elif k=='log': print('CLIENT',s.lua(LOG,'Client')[:1800]); print('SERVER',s.lua(LOG,'Server')[:1800])
        elif k=='state': print(s.lua(STATE,'Client')[:500])
        elif k=='lua': print(s.lua(v,'Client')[:6000])
        elif k=='server': print(s.lua(v,'Server')[:6000])
        elif k=='keys': r=keys(s,v); print('' if 'uccess' in r else r[:200],end='')
        elif k=='sleep': time.sleep(float(v))
    s.close()
