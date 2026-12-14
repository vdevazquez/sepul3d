"""Inspección por rayos del encuentro con el suelo en la entrada desde Los Fueros."""
from browser import *
import base64,subprocess,sys,hashlib
f=Path(sys.argv[1]).resolve()
out=BASE/'Web'/'Origen'/sys.argv[2]
out.mkdir(exist_ok=True,parents=True)
lib=subprocess.check_output(['node','--input-type=module','-e',"""
import {buildSync} from 'esbuild'
process.stdout.write(buildSync({stdin:{contents:"import {Raycaster,Box3} from 'three';window.Sonda=Raycaster;window.Caja=Box3",resolveDir:process.cwd()},bundle:true,minify:true,write:false}).outputFiles[0].text)
"""],cwd=BASE.parent/'PrototipoWeb',text=True)
sonda="""([ticks,zoom])=>{
 const {stage,w,opt}=game,{scene,cam}=stage
 for(let i=0;i<ticks;i++){game.tick(1/60,{});w.camera(1/60,opt.eye,opt.gentle)}
 if(zoom)w.camera(zoom,opt.eye,opt.gentle)
 game.draw(1/60,true)
 const activos=[]
 scene.traverseVisible(o=>{
  if(o.isMesh&&o.material.visible!==false&&o.userData.fija){
   if(!o.geometry.boundingBox)o.geometry.computeBoundingBox()
   const box=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld)
   if(box.distanceToPoint(cam.position)<55)activos.push([o,box])
  }
 })
 const cast=new Sonda(),v=q=>[q.x,-q.z,q.y].map(v=>+v.toFixed(4))
 const w0=innerWidth,h0=innerHeight
 const filas=[],contactos={}
 const img=activos.map(([o])=>o.userData.fija==='suelo'&&o.material.aoMap?.image).find(i=>i?.getContext)
 if(img){
   const n=img.width,s=img.getContext('2d')
   for(const [k,x,y] of [['interior',10.31,-35.49],['cerca',10.46,-35.73],['centro',9.07,-38.42],['pie',11.90,-41.04],['cubierto',10.88,-34.41],['calle',9.22,-43.38]]){
     const i=Math.floor((.5+x/305)*n),j=Math.floor((.5-y/305)*n)
     contactos[k]={x,y,pos:[i,j],luz:s.getImageData(i,j,1,1).data[0]}
   }
 }
 for(let x=8;x<830;x+=9)for(let y=149;y<=287;y+=7){
  cast.setFromCamera({x:x/415-1,y:1-y/(415*9/16)},cam)
  const hits=cast.intersectObjects(activos.filter(([o,b])=>cast.ray.intersectsBox(b)).map(([o])=>o),false)
  const h=hits[0]
  if(!h)continue
  const o=h.object,ids=[]
  for(let n=o;n;n=n.parent)if(n.name)ids.push(n.name)
  const triangle=['a','b','c'].map(i=>v(h.point.clone().fromBufferAttribute(o.geometry.attributes.position,h.face[i]).applyMatrix4(o.matrixWorld)))
  filas.push({x,y,id:ids.join('/'),tipo:o.userData.fija,p:v(h.point),normal:v(h.face.normal.clone().transformDirection(o.matrixWorld)),face:h.faceIndex,tri:triangle})
 }
 return {camara:stage.view,anchura:w0,altura:h0,ticks,rayos:filas,contactos,
         imagen:stage.renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]}
}"""
r=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),error=[],referencia='Coordenadas de imagen proporcionales a ancho de 830 px y aspecto 16 a 9. Coordenadas XYZ en metros locales, EPSG 25830.',series=[])
with sync_playwright()as pw:
 b,a=abrir(pw,1152,648,game=f,qs='?qa=1&inicio=1')
 a.set_default_timeout(200000)
 a.on('pageerror',lambda e:r['error'].append(str(e)))
 a.wait_for_function('game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos')
 a.add_script_tag(content=lib)
 for name,t,z in [('Inicial',0,0),('Esquina',180,0),('Entrada',300,0)]:
  q=a.evaluate(sonda,[t,z])
  jpg=base64.b64decode(q.pop('imagen'))
  (out/(name+'.jpg')).write_bytes(jpg)
  q['imagen']=name+'.jpg';q['sha256']=hashlib.sha256(jpg).hexdigest()
  r['series'].append(q)
  (out/'rayos.json').write_text(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
  print(name,len(q['rayos']),q['camara'],flush=True)
 b.close()
 assert not r['error']
