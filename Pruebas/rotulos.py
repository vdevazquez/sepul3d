"""Línea de visión desde la lente bajo la Puerta del Azogue. Sin medir FPS."""
from browser import abrir,sync_playwright,BASE
import subprocess,sys,json,hashlib,os
from pathlib import Path
src=Path(os.environ.get('JUEGO',BASE.parent/'PrototipoWeb/Jugar.html'))
etiqueta=sys.argv[1]
output=BASE/'Web'/'Rotulos'/etiqueta
output.mkdir(exist_ok=True,parents=True)
ensayo=(BASE/'reproducir.js').read_text()
# El control independiente importa un trazador completo. El juego examina
# intervalos de triángulos por sectores y no llama a THREE.Raycaster.
js=subprocess.check_output(['node','--input-type=module','-e',"""
import {build} from 'esbuild'
const r=await build({stdin:{contents:"import {Raycaster} from 'three'; globalThis.Sonda=Raycaster",resolveDir:process.cwd()},bundle:true,write:false,minify:true})
process.stdout.write(r.outputFiles[0].text)
"""],cwd=BASE.parent/'PrototipoWeb').decode()
registro={'html':hashlib.sha256(src.read_bytes()).hexdigest(),'inicio':93,'paso_s':1/60,'errores':[]}
with sync_playwright() as pw:
 b,a=abrir(pw,1024,576,game=src.resolve())
 a.on('pageerror',lambda e:registro['errores'].append(str(e)))
 a.wait_for_function('game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=200000)
 a.add_script_tag(content=js)
 a.evaluate(ensayo,dict(kind='ruta'))
 a.evaluate('advance(5579)')
 a.evaluate("""()=>{
  const {stage}=game,{cam,scene,filtro}=stage
  const elementos=[],observaciones=[],errores=[],traza=new Sonda()
  let rayos=0,bloqueados=0
  scene.traverseVisible(m=>{
   const mat=m.material
   if(m.userData.fija&&mat.visible&&mat.depthWrite&&!mat.transparent&&!mat.alphaTest){
     if(!m.geometry.boundingBox)m.geometry.computeBoundingBox()
     elementos.push(m)
   }
  })
  const anterior=filtro.linea,dibujar=stage.renderizar
  if(!anterior)throw Error('Falta el ensayo de visibilidad')
  filtro.linea=objetivo=>{
   const dictamen=anterior(objetivo)
   const sentido=objetivo.clone().sub(cam.position)
   traza.near=cam.near;traza.far=sentido.length()-.018
   traza.set(cam.position,sentido.normalize())
   const toques=traza.intersectObjects(elementos,false)
   rayos++
   if(!dictamen)bloqueados++
   if(dictamen!==(toques.length===0))errores.push({i,dictamen,objetivo:objetivo.toArray(),toques:toques.length})
   return dictamen
  }
  window.tramo=(fin,foto=false)=>{
   while(i<fin&&legs){
    stage.renderizar=foto&&i===fin-1?dibujar:()=>{}
    advance(i+1)
    const etiquetas=Object.entries(stage.labels).filter(([k,l])=>!l.hidden).map(([k])=>k)
    observaciones.push([i,...etiquetas])
   }
   return {i,rayos,bloqueados,errores}
  }
  window.finRotulos=()=>({observaciones,elementos:elementos.length,rayos,bloqueados,errores})
 }""")
 for j in (5640,5760,5820,5850,5880,5940,6000,6120,6240,6360,6447):
  foto=j in (5760,5850,5880,5940,6120,6360,6447)
  resultado=a.evaluate('([j,f])=>tramo(j,f)',[j,foto])
  print(resultado['i'],resultado['rayos'],resultado['bloqueados'],len(resultado['errores']),flush=True)
  if foto:a.screenshot(path=output/('Ruta_%04d.jpg'%j),quality=94,timeout=140000)
 registro['control']=a.evaluate('finRotulos()')
 b.close()
(output/'control.json').write_text(json.dumps(registro,ensure_ascii=False)+'\n')
r=registro['control']
assert not registro['errores'] and not r['errores']
m=dict((s,q) for s,*q in r['observaciones'])
assert len(m)==6447-5580+1 and 'cuenta' not in m[5850]
assert any('cuenta'in v for k,v in m.items() if k>5900)
print('Correcto',len(m),'instantes. Primer rótulo de la cuenta en',min(k for k,v in m.items() if 'cuenta'in v)/60)
