"""python tools/lua.py file.luau|- [Edit|Client|Server]   run Luau in the open Studio place"""
import sys
from studio import Studio
s=Studio(); print(s.lua(sys.stdin.read() if sys.argv[1]=='-' else open(sys.argv[1],encoding='utf8').read(),*(sys.argv[2:3]))[:4000]); s.close()
