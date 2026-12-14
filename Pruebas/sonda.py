"""Identificación de los puntos que se ocultan en un encuadre real de la versión web.
Ejemplo desde la raíz del proyecto con MESA=1
python Pruebas/sonda.py 85 913,226 881,207 988,274 797,175 645,226
"""
from browser import abrir,sync_playwright,BASE
from pathlib import Path
import os,argparse,math,subprocess,hashlib,json
a=argparse.ArgumentParser(description=__doc__)
a.add_argument('segundo',type=float)
a.add_argument('puntos',nargs='+',metavar='X,Y')
a.add_argument('--destino',type=Path,default=BASE/'Web'/'Sondas')
a.add_argument('--subida',action='store_true')
a.add_argument('--cruces',action='store_true')
args=a.parse_args()
puntos=[list(map(int,k.split(','))) for k in args.puntos]
assert all(len(p)==2 and 0<=p[0]<1024 and 0<=p[1]<576 for p in puntos)
destino=args.destino
destino.mkdir(parents=True,exist_ok=True)
obra=BASE.parent/'PrototipoWeb'
codigo=Path(os.environ.get('JUEGO',obra/'Jugar.html')).resolve()
lote=json.loads((BASE.parent/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json').read_text(encoding='utf8'))
def distancia(p,a,b):
    u,v=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((p[0]-a[0])*u+(p[1]-a[1])*v)/max(u*u+v*v,1e-14)))
    return math.hypot(p[0]-a[0]-t*u,p[1]-a[1]-t*v)
def cercana(p):
    t,k,j,h=min((distancia(p,a,b),k,j,h) for k,(_,anillos) in enumerate(lote)for j,g in enumerate(anillos)
             for h,(a,b) in enumerate(zip(g,g[1:]+[g[0]])))
    return {'m':t,'tramo':f'F{k:04}-{j:02}-{h:03}'}
js=subprocess.check_output(['node','--input-type=module','-e',"""
import {build} from 'esbuild'
const r=await build({stdin:{contents:"import {Raycaster} from 'three'; globalThis.Sonda=Raycaster",resolveDir:process.cwd()},bundle:true,write:false,minify:true})
process.stdout.write(r.outputFiles[0].text)
"""],cwd=obra).decode()
tipo='subida' if args.subida else 'ruta'
nombre=tipo+('_cruces' if args.cruces else '')+'_%06.2f'%args.segundo
with sync_playwright() as pw:
    b,page=abrir(pw,1024,576,game=codigo)
    err=[];page.on('pageerror',lambda e:err.append(str(e)))
    page.wait_for_function('game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=180000)
    page.add_script_tag(content=js)
    if args.cruces:page.evaluate((BASE/'maniobra.js').read_text())
    page.evaluate((BASE/'reproducir.js').read_text(),dict(kind=tipo))
    tick=round(args.segundo*60)
    r=page.evaluate('j=>advance(j)',tick)
    assert r['i']==tick
    datos=page.evaluate("""puntos=>{
      let {cam,scene}=game.stage,traza=new Sonda(),geo=[]
      scene.traverseVisible(o=>{
        if(!o.isMesh||!o.material?.visible||!o.material.depthWrite||o.material.transparent)return
        if(!o.geometry.boundingBox)o.geometry.computeBoundingBox()
        geo.push(o)
      })
      const v=({x,y,z})=>[x,-z,y]
      return {camara:v(cam.position),lente:cam.fov,real:game.w.data.t,punto:game.w.data.p,objetos:geo.length,
        muestras:puntos.map(([x,y])=>{
          traza.setFromCamera({x:2*(x+.5)/1024-1,y:1-2*(y+.5)/576},cam)
          const q=traza.intersectObjects(geo,false)[0]
          if(!q)return {pixel:[x,y],cielo:true}
          const m=q.object
          let nombres=[];for(let p=m;p;p=p.parent)if(p.name)nombres.push(p.name)
          return {pixel:[x,y],local:v(q.point),distancia:q.distance,nombres,tipo:m.userData.fija,material:m.material.name,indice:q.faceIndex}
        })}
    }""",puntos)
    page.screenshot(path=str(destino/(nombre+'.jpg')),quality=95)
    b.close()
    assert not err,err
for m in datos['muestras']:
    if m.get('cielo'):continue
    m['utm']=[q+o for q,o in zip(m['local'],[437250,4572050,900])]
    m['arista_DGC_proxima']=cercana(m['local'])
    print(m['pixel'],m.get('tipo'),m['nombres'],m['material'],[round(v,3) for v in m['local']],m['arista_DGC_proxima'],flush=True)
datos.update(html_sha256=hashlib.sha256(codigo.read_bytes()).hexdigest(),procedimiento='Primera malla visible que escribe profundidad. La arista de Catastro más cercana se calcula en planta. Puede estar dentro de otro modelo o a otra cota.')
(destino/(nombre+'.json')).write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
