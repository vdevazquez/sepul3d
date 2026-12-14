"""Comparación del mismo instante en la página AN2, con posturas locales de ensayo."""
from pathlib import Path
import sys,json,hashlib,os,base64
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]))
from browser import abrir,sync_playwright
firma=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
propuesta=D/'ajuste.mjs'
partida=D.parent/'Carga/05.json'
preparar=propuesta.read_text().replace('export function ','function ')
# Las versiones se dibujan sucesivamente dentro de la misma llamada, de modo
# que comparten hora, óptica, locomoción a 60 Hz, luz, terreno y arquitectura.
guion="""(partida)=>{
 PREPARAR
 const g=window.game,s=g.stage,renderizar=s.renderizar.bind(s)
 Object.assign(g.opt,{eye:false,gentle:false,names:false,lab:true,cars:false,trees:true,scale:1,light:true,solar:540,eco:false})
 s.resize()
 window.real=false
 window.imagenes=[]
 window.modos=''
 const o=s.nodes.mula,pares=medirCarpo(o)
 s.renderizar=(...args)=>{
  const d=g.w.data
  if(!modos)return
  window.real=true
  const copia=pares.flatMap(({a,b})=>[a,b]).map(n=>[n,n.position.clone(),n.quaternion.clone()])
  const restaurar=()=>{for(const [obj,p,q] of copia){obj.position.copy(p);obj.quaternion.copy(q)}}
  for(const m of modos){
   restaurar()
   contrasteCarpo(o,g.w.state.carga,m,pares)
   o.updateMatrixWorld(true)
   renderizar(...args)
   const foto=s.renderer.domElement.toDataURL('image/jpeg',.947).split(',')[1]
   imagenes.push({m,foto,manos:pares.map(({a,b,p})=>({angulo:(a.rotation.x-b.rotation.x)*180/Math.PI,
    casco:p.getWorldPosition(p.position.clone()).toArray(),carpo:b.getWorldPosition(p.position.clone()).toArray()}))})
  }
  restaurar()
  window.real=false
 }
 const dt=1/60
 window.serieCarpo=(nombre)=>{
  window.modos=''
  s.pisadas.soltar()
  g.resume(partida);g.applyLayers();g.draw(dt,false)
  const w=g.w,d=w.data
  const andar=nombre==='Marcha'
  if(andar)w.startWalk(g.main,-1,1.65,21)
  let i=-1
  window.pasoCarpo=(n,grupo)=>{
   window.imagenes=[]
   while(i<n){
    ++i
    if(!andar&&i===90&&!w.act('mula','soltar').ok)throw Error('No se pudo soltar')
    if(nombre==='Reposo'&&i===0)d.zoom=3.11
    g.tick(dt,!andar&&i<73?{look:true,turn:-2.12}:{})
    w.camera(dt,false,false)
    window.modos=i===n?grupo:''
    g.draw(dt,true)
   }
   return {imagenes,i,atada:d.s.ramal,carga:w.state.carga,yaw:d.yaw,camara:s.cam.position.toArray(),p:d.p,m:d.m}
  }
 }
}""".replace(' PREPARAR',preparar)
def capturar(p,pagina,salida=D/'Vista'):
 salida.mkdir(exist_ok=True)
 registro={'pagina':firma(pagina),'partida':firma(partida),'propuesta':firma(propuesta),'casos':[]}
 casos=json.loads(os.environ.get('CASOS_CARPO','{"Reposo":{"129":"ABC"},"Marcha":{"194":"AB","208":"AB"}}'))
 p.evaluate(guion,json.loads(partida.read_text()))
 for nombre,pasos in casos.items():
  p.evaluate('nombre=>serieCarpo(nombre)',nombre)
  for i,modos in pasos.items():
   r=p.evaluate('arg=>pasoCarpo(...arg)',[int(i),modos])
   control=r['imagenes'][0]['manos']
   for img in r['imagenes']:
    assert [q['casco']for q in control]==[q['casco']for q in img['manos']]
    f=salida/f'{nombre}_{int(i):03}_{img["m"]}.jpg'
    f.write_bytes(base64.b64decode(img.pop('foto')))
    img.update(archivo=f.name,sha256=firma(f))
    print(f.name,flush=True)
   registro['casos'].append(r)
   (salida/'tomas.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
 pagina=Path(os.environ['JUEGO']).resolve()
 with sync_playwright()as pw:
  b,p=abrir(pw,1280,720,game=pagina)
  p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=420000)
  capturar(p,pagina)
  b.close()
