# usage: pic.py CLI OUTDIR TAG
import json,subprocess,sys,os,re
cli,out,tag=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
def run(name,cmds,*extra):
    f=f'{out}/{name}.json'; json.dump({"commands":[{"command":c,"params":p} for c,p in cmds]},open(f,'w'))
    p=subprocess.run([cli,'run',f,'--results',*extra],capture_output=True,text=True,encoding='utf-8'); return p
sc=f'{out}/{tag}.sc'
p=run(tag+'-make',[("parameters.add",{"name":"Width","expression":"40 mm"}),("solid.box",{"length":40,"width":20,"height":5}),("drawing.create",{"name":"D"})],'--save',sc)
print(p.returncode,p.stderr[-300:])
p=run(tag+'-open',[("drawing.open",{"drawing":"D"})],'--in',sc)
sheet=re.search(r'"sheets"\s*:\s*\[\s*\{.*?"id"\s*:\s*"([^"]+)"',p.stdout,re.S)
if not sheet: print(p.stdout[:3000]); sys.exit('no sheet')
sheet=sheet.group(1); print('sheet',sheet)
ex=lambda n:("drawing.export",{"sheet":sheet,"format":"png","dpi":110,"path":os.path.abspath(f'{out}/{tag}-{n}.png').replace('\\','/')})
draw=[("drawing.open",{"drawing":"D"}),("drawing.sketch.create",{"owner":sheet}),("sketch.line",{"points":[[60,150],[140,150]],"ids":["l"]}),("sketch.dimension",{"entities":["l"],"value":"2 * Width"}),("sketch.finish",{})]
ren=("parameters.rename",{"name":"Width","new_name":"PlateWidth"})
for n,c in (('1-start',[ex('1-start')]),('2-renamed',[ren,ex('2-renamed')]),('3-wider',[ren,("parameters.change",{"name":"PlateWidth","expression":"60 mm"}),ex('3-wider')])):
    p=run(f'{tag}-{n}',draw+c,'--in',sc); print(tag,n,p.returncode,re.findall(r'"references_updated"\s*:\s*\d+',p.stdout),p.stderr[-400:])
