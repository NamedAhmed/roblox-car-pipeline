"""python tools/skins.py [body ...] [kinds=Twin,Single,Sides]   Edit mode: makes the mud and snow skins for the named bodies, or for every car. Once per new or changed body"""
import sys,os; from studio import Studio
s=Studio(); s.limit=100; code=open(os.path.dirname(os.path.abspath(__file__))+'/skins.luau',encoding='utf8').read(); want=[a for a in sys.argv[1:] if "=" not in a]; kinds=next((a[6:] for a in sys.argv if a.startswith("kinds=")),""); K=",{"+",".join('"'+k+'"' for k in kinds.split(","))+"}" if kinds else ""
if not want: want=s.lua('local o={} for _,c in require(game.ReplicatedStorage.CarKit:Clone().Config).cars do table.insert(o,c.body) end return table.concat(o," ")').split()
for b in want: print(s.lua('local make=(function() '+code+' end)() local cfg=require(game.ReplicatedStorage.CarKit.Config:Clone() and game.ReplicatedStorage.CarKit:Clone().Config) for _,c in cfg.cars do if c.body=="'+b+'" then return make(c,game.ReplicatedStorage.CarBodies[c.body]'+K+') end end return "no car wears '+b+'"')[:600],flush=True)
s.close()
