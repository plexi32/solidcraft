# usage: pic.py CLI OUTDIR TAG
import json,math,subprocess,sys,os
cli,out,tag=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
def run(name,cmds,*extra):
    f=f'{out}/{name}.json'; json.dump({"commands":cmds},open(f,'w')); r=f'{out}/{name}-r.json'
    if os.path.exists(r): os.remove(r)
    p=subprocess.run([cli,'run',f,'--json-out',r,'--results',*extra],capture_output=True,text=True,encoding='utf-8')
    try: d=json.load(open(r,encoding='utf-8'))
    except Exception: d=None
    return p,d
def find(d,k):
    if isinstance(d,dict):
        if k in d: return d[k]
        d=list(d.values())
    if isinstance(d,list):
        for x in d:
            v=find(x,k)
            if v is not None: return v
sc=f'{out}/{tag}.sc'
p,d=run(tag+'-make',[{"command":"solid.cylinder","params":{"base":[0,0,0],"radius":50,"height":10,"axis":[0,0,1],"operation":"new","body_name":"D"}},
 {"command":"drawing.create","params":{"name":"D1"}},
 {"command":"drawing.view.base","params":{"sheet":"Sheet 1","view":"top","scale":"1:1","position_mm":[150,100]}}],'--save',sc)
print(p.returncode,p.stderr[-400:],json.dumps(d)[:700]); view=find(d,'view') or find(d,'id'); print('view',view)
def dim(a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    return {"command":"drawing.dimension.add","params":{"view":view,"kind":{"linear":{"a":[-50*c,-50*s,10],"b":[50*c,50*s,10],"direction":{"along":[c,s]}}}}}
op={"command":"drawing.open","params":{"drawing":"D1"}}
for a in (34.8,35,35.1,35.2,35.3,215):
    p,d=run(f'{tag}-{a}',[op,dim(a)],'--in',sc); print(tag,a,p.returncode,(d['results'] if isinstance(d,dict) and 'results' in d else d)[-1].get('value') if p.returncode==0 else '',find(d,'error') or p.stderr[-300:])
ex=lambda n:{"command":"drawing.export","params":{"sheet":"Sheet 1","format":"png","dpi":110,"path":os.path.abspath(f'{out}/{tag}-{n}.png').replace('\\','/')}}
p,d=run(tag+'-pic35',[op,dim(35),ex('with')],'--in',sc); print(p.returncode,p.stderr[-300:],json.dumps(d)[-300:])
if p.returncode: p,d=run(tag+'-pic',[op,ex('without')],'--in',sc); print(p.returncode,p.stderr[-500:])
