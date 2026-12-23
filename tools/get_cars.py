"""python tools/get_cars.py <uid prefix> ...   fetch licensed models found by find_cars.py into art/src/<prefix>.glb"""
import json,sys,os,urllib.request
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/art/'; F=json.load(open(A+'search/found.json'))
for p in sys.argv[1:]:
    k,v=next((k,v) for k,v in F.items() if k.startswith(p)); f=A+f'src/{p}.glb'
    if not os.path.exists(f): urllib.request.urlretrieve('https://huggingface.co/datasets/allenai/objaverse/resolve/main/'+v['path'],f)
    print(p,os.path.getsize(f)//1000000,'MB',v['name'].encode('ascii','ignore').decode())
