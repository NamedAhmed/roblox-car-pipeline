# sh tools/restart.sh   stop Play, send what changed, start Play, print errors. About 30 seconds
python - <<'P'
import sys,time; sys.path.insert(0,'tools')
from studio import Studio
s=Studio(); s.limit=25
if 'Edit' not in s.call('get_studio_state').splitlines()[0]:
    s.lua('game:GetService("StudioTestService"):EndTest("stop") return 1','Server')
    for _ in range(10):
        time.sleep(1)
        if 'Mode: Edit' in s.call('get_studio_state'): break
    else: s.call('start_stop_play',is_start=False)
s.close()
P
python tools/push.py && timeout 80 python tools/play.py start sleep=5 log state
