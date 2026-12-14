"""Control en el HTML original, con la propuesta conectada al dibujado en memoria."""
from pathlib import Path
import sys,os,json,hashlib,base64
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[2]))
from browser import abrir,sync_playwright
pagina=Path(os.environ['JUEGO']).resolve()
salida=d/os.environ.get('SERIE','Vista')
salida.mkdir(exist_ok=True)
partida=d/'05.json'
ramal=d/'ramal.mjs'
firma=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if firma(pagina)!=json.loads((d/'../AM/registro.json').read_text())['pagina']:
 raise RuntimeError('Esta prueba inyecta el ramal en la página AM original. La página indicada corresponde a otra compilación.')
registro={'pagina':firma(pagina),'partida':firma(partida),'ramal':firma(ramal),'fotos':[],'errores':[]}
def guardar():
 (salida/'tomas.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
bruto=ramal.read_text().replace('export function actualizarRamal','function actualizarRamal')
inicio="""(partida)=>{
 const g=window.game,s=g.stage,renderizar=s.renderizar.bind(s),imagen=()=>s.renderer.domElement.toDataURL('image/jpeg',.941).split(',')[1]
 window.foto=null
 window.toma=''
 window.activo=false
 window.fijas=[]
 g.resume(partida)
 Object.assign(g.opt,{eye:false,gentle:false,cars:false,trees:true,names:false,scale:1,eco:false,light:true,solar:540})
 s.resize()
 g.applyLayers()
 s.renderizar=(...args)=>{
  const medidas=()=>{
   const cuerda=s.cord.filter(o=>o.visible)
   return {n:cuerda.length,largo:cuerda.reduce((v,o)=>v+o.scale.y-.003,0)}
  }
  if(toma.includes('A')){renderizar(...args);fijas.push({id:'A',imagen:imagen(),...medidas()})}
  const w=g.w,d=w.data
  if(activo){
   const terreno=s.pisadas.vigente(w,'mula',d.m,d.ma,w.ms,w.state.carga)
   const co=Math.cos(d.ma),si=Math.sin(d.ma)
   actualizarRamal(s,w,terreno?pt=>{
    const dx=pt[0]-d.m[0],dy=pt[1]-d.m[1]
    return s.nodes.mula.position.y+terreno(dx*co-dy*si,-dx*si-dy*co)
   }:null)
  }
  if(toma.includes('B')){renderizar(...args);fijas.push({id:'B',imagen:imagen(),...medidas()})}
 }
 const dt=1/60
 window.serieCarga=(nombre)=>{
  activo=false;toma=''
  g.resume(partida);s.pisadas.soltar();g.draw(dt,false)
  const w=g.w,d=w.data
  const andar=nombre==='Marcha'
  if(andar)w.startWalk(g.main,-1,1.65,21)
  const soltar=andar?195:90,retomar=andar?-1:150
  let i=-1
  window.pasoCarga=(n,modo)=>{
   window.fijas=[]
   while(i<n){
    ++i
    const accion=i===soltar?'soltar':i===retomar?'tomar':null
    if(accion&&!w.act('mula',accion).ok)throw Error('Falló '+accion)
    const u=nombre==='Derecha'&&i<73?{look:true,turn:-2.12}:{}
    g.tick(dt,u);w.camera(dt,false,false)
    window.toma=i===n?modo:''
    window.activo=true
    g.draw(dt,true)
   }
   const cuerda=s.cord.filter(o=>o.visible),s2=s.nodes.mula.getObjectByName('Saco 2')
   return {fijas,i,relativo:(i-soltar)/60,atada:d.s.ramal,carga:w.state.carga,n:cuerda.length,
    largo:cuerda.reduce((v,o)=>v+o.scale.y-.003,0),s2:s2?.visible,yaw:d.yaw,camara:s.cam.position.toArray(),p:d.p,m:d.m}
  }
 }
}"""
guion=inicio.replace(' const g=window.game',bruto+'\n const g=window.game')
casos=json.loads(os.environ.get('CASOS','{"Derecha":{"88":"B","90":"AB","106":"B","129":"AB","149":"B","150":"B","159":"B","172":"B"},"Marcha":{"194":"B","195":"AB","212":"B","224":"B"}}'))
with sync_playwright() as pw:
 b,p=abrir(pw,1280,720,game=pagina)
 p.set_default_timeout(220000)
 p.on('pageerror',lambda e:registro['errores'].append(str(e)))
 p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos')
 print('Página lista',registro['pagina'][:10],flush=True)
 p.evaluate(guion,json.loads(partida.read_text()))
 for nombre,pasos in casos.items():
  p.evaluate('nombre=>serieCarga(nombre)',nombre)
  for i,modo in pasos.items():
   r=p.evaluate('arg=>pasoCarga(...arg)',[int(i),modo])
   assert r['s2'] and r['carga']==1
   for clip in r.pop('fijas'):
    f=salida/f'{nombre}_{int(i):03}_{clip["id"]}.jpg'
    f.write_bytes(base64.b64decode(clip['imagen']))
    registro['fotos'].append({**r,'n':clip['n'],'largo':clip['largo'],'archivo':f.name,'sha256':firma(f),'propuesta':clip['id']=='B'})
    guardar()
    print(f.name,flush=True)
 b.close()
 assert not registro['errores']
