"""Makes art/review.html: every car in tools/cars plus Basalt, with a rating form.  python tools/review.py
Answers stay in the browser as they are typed. 'Copy my answers' gives text to paste to the agent, who saves it in notes."""
import os,glob,json,base64,subprocess
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
names=['basalt']+sorted(os.path.basename(p)[:-3] for p in glob.glob('tools/cars/*.py') if not os.path.basename(p).startswith('_'))
cars=[]
for n in names:
    p=f'art/{n}/'+('worn.png' if n=='basalt' else 'sheet.png')
    if not os.path.exists(p): print('no picture yet:',n); continue
    j=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf','scale=1600:-1','-q:v','4','-f','mjpeg','-'],capture_output=True,check=True).stdout
    cars.append((n,'data:image/jpeg;base64,'+base64.b64encode(j).decode()))
TAGS=['Shape','Stance','Wheels','Paint','Wear','Lights','Detail','Idea']
row=lambda n,k,label,opts:f'<fieldset><legend>{label}</legend>'+''.join(f'<label><input type="{"radio" if k in("score","call") else "checkbox"}" name="{n}.{k}" value="{o}"><span>{o}</span></label>' for o in opts)+'</fieldset>'
body=''.join(f'<section><h2>{n.capitalize()}</h2><img src="{src}" alt="{n}, four views">{row(n,"score","Score",range(1,11))}{row(n,"like","Liked",TAGS)}{row(n,"dislike","Disliked",TAGS)}{row(n,"call","Next",["Keep","Fix","Drop"])}<textarea name="{n}.note" rows="2" aria-label="Notes on {n}" placeholder="What would you change?"></textarea></section>' for n,src in cars)
open('art/review.html','w',encoding='utf8').write('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Car review</title><style>
body{margin:0;background:#161718;color:#e9e7e3;font:16px/1.45 "Segoe UI",system-ui,sans-serif}main{max-width:1080px;margin:auto;padding:32px 20px 120px}h1{font-size:28px;margin:0 0 32px}h2{font-size:22px;margin:0 0 12px}
section{margin-bottom:64px}img{width:100%;display:block;border-radius:6px;margin-bottom:16px}fieldset{border:0;padding:0;margin:0 0 12px;display:flex;flex-wrap:wrap;gap:6px}legend{float:left;width:84px;padding:7px 0;color:#a5a29c}
input{position:absolute;opacity:0}label span{display:block;min-width:20px;text-align:center;padding:7px 12px;background:#26282a;border-radius:6px;cursor:pointer}input:checked+span{background:#d9a441;color:#161718}input:focus-visible+span{background:#44474a}input:checked:focus-visible+span{background:#efbf62}
textarea{width:100%;box-sizing:border-box;background:#26282a;color:inherit;border:0;border-radius:6px;padding:12px;font:inherit;resize:vertical;outline:0}textarea:focus{background:#303336}
button{position:fixed;right:20px;bottom:20px;border:0;border-radius:6px;padding:14px 22px;font:600 16px "Segoe UI",system-ui,sans-serif;background:#d9a441;color:#161718;cursor:pointer}</style>
<main><h1>Car review</h1><form>'''+body+'''</form></main><button type="button">Copy my answers</button><script>
const f=document.forms[0],K='car-review',names='''+json.dumps([c[0] for c in cars])+''';
const read=()=>{const o={};for(const[k,v]of new FormData(f))if(v.trim())(o[k]??=[]).push(v.trim());return o};
let old={};try{old=JSON.parse(localStorage[K]||'{}')}catch{}
for(const e of f.elements)if(e.name&&old[e.name]){if(e.type==='textarea')e.value=old[e.name][0];else e.checked=old[e.name].includes(e.value)}
f.oninput=()=>{try{localStorage[K]=JSON.stringify(read())}catch{}};
const b=document.querySelector('button');b.onclick=async()=>{const o=read(),t='Car review\\n'+names.map(n=>n+': '+(['score','like','dislike','call','note'].filter(k=>o[n+'.'+k]).map(k=>k+' '+o[n+'.'+k].join(', ')).join('; ')||'no answer')).join('\\n');
try{await navigator.clipboard.writeText(t)}catch{const a=document.createElement('textarea');a.value=t;document.body.append(a);a.select();document.execCommand('copy');a.remove()}b.textContent='Copied, paste it in the chat';setTimeout(()=>b.textContent='Copy my answers',2500)}</script></html>''')
print('art/review.html',len(cars),'cars')
