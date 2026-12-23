"""python tools/save.py   save the place to Roblox (never publishes). Edit mode, inside your turn. Lead only."""
from studio import Studio
s=Studio(); print(s.lua('return game.PlaceId.." "..game.CreatorId.." "..tostring(game:GetService("RunService"):IsRunning())')); print(s.call('save_place')[:400]); s.close()
