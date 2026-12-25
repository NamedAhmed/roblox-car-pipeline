"""python tools/turn.py NAME "shell command"   one Studio, many agents: waits for its turn, runs the command (bash), then hands Studio on.
Put push + play + tests + stop of ONE test in one command. Keep it under 4 minutes."""
import sys,os,time,subprocess,json
L=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/.studio-turn'; me=sys.argv[1]; t0=time.time()
while True:
    try: fd=os.open(L,os.O_CREAT|os.O_EXCL|os.O_WRONLY); os.write(fd,json.dumps(dict(who=me,at=time.time())).encode()); os.close(fd); break
    except FileExistsError:
        try: d=json.load(open(L)); old=time.time()-d['at']>420
        except (OSError,ValueError): d,old={},False
        if old: # its owner died
            try: os.remove(L)
            except OSError: pass
            continue
        if time.time()-t0>540: print('NO TURN YET, held by',d.get('who'),'- run this again'); sys.exit(75)
        time.sleep(2)
print('waited %.0f s'%(time.time()-t0),flush=True)
try: r=subprocess.run(['C:/Program Files/Git/bin/bash.exe','-c',sys.argv[2]],timeout=400).returncode
except subprocess.TimeoutExpired: print('TOO LONG, stopped'); r=1
finally:
    try: os.remove(L)
    except OSError: pass
sys.exit(r)
