"""Dos lecturas de la misma cámara. Se apagan solo las dos capas BA."""
from browser import *
import hashlib,math,sys
from PIL import Image, ImageChops
sys.path.insert(0,str(BASE.parent/'Arte'/'Calzada'))
from lectura import xy
version=sys.argv[1]
juego=os.getenv('JUEGO','Jugar.html')
dest=BASE/'Web'/'Barbacana'/version
dest.mkdir(exist_ok=True,parents=True)
def sha(x):return hashlib.sha256(x).hexdigest()
def capturar(pw):
 b,p=abrir(pw,1280,720,game=juego)
 errores=[]
 p.on('pageerror',lambda e:errores.append(str(e)))
 p.on('console',lambda msg:errores.append(msg.text[:500]) if msg.type=='error' else None)
 p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=180000)
 p.evaluate("""()=>{
  const {w,opt,applyLayers,press}=game
  w.data.lab=true;w.data.entry=-1;w.data.t=22;opt.eye=true;opt.names=false;applyLayers();press('hide')
 }""")
 model=p.evaluate("""async ()=>{
  const h=async a=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',a)),d=>d.toString(16).padStart(2,'0')).join('')
  const o={}
  for(let id of ['BA01','BA02']){
    const {geometry:g,material:m}=game.stage.scene.getObjectByName('Firme_'+id)
    const a=g.attributes.position.array,k=g.attributes.uv.array,c=g.attributes.color.array
    let max=0,tr=0,sol=0
    for(let i=0;i<a.length/3;i++){
     const u=a[3*i]/1.82,v=-a[3*i+2]/1.82
     max=Math.max(max,Math.abs(k[2*i]-u),Math.abs(k[2*i+1]-v))
     if(c[4*i+3]>.001&&c[4*i+3]<.999)tr++
     if(c[4*i+3]>=.999)sol++
    }
    o[id]={...g.userData,uv_error_mm:max*1820,transicion:tr,nucleo:sol,vertices:a.length/3,tris:g.index.count/3,
     posiciones:await h(a),mapa:await h(m.map.image.data),alturas:await h(m.bumpMap.image.data)}
  }
  return o
 }""")
 for k,info in model.items():
  a=BASE.parent/'Arte'/'Calzada'
  pa=json.loads((a/(k+'.json')).read_text())
  assert abs(info['area']-pa['superficie_m2'])<.0001 and info['vertical']==0
  assert info['uv_error_mm']<.006 and min(info['nucleo'],info['transicion'])>1
  if k=='BA02':a=BASE.parent/'Arte'/'Precision'/'Fueros'/'Tono'
  color=Image.open(a/'Color.png').convert('RGBA')
  rg=[Image.open(a/(s+'.png')).convert('L')for s in ['Altura','Rugosidad']]
  alto=Image.merge('RGBA',[*rg,Image.new('L',color.size,0),Image.new('L',color.size,255)])
  assert info['mapa']==sha(color.tobytes())and info['alturas']==sha(alto.tobytes())
 vistas=[]
 for nom,s,v,a,bv,h,sol in [
 ('01_Desde_la_plaza',12,1.3,24,0,.30,646),
 ('02_Paso',20.6,.5,32,.2,.42,635),
 ('03_Contraste',31,-.8,35.5,2.25,.679,696),
 ('04_Puesta',44,.1,28,0,.32,952),
 ('05_Muralla',55,-1.02,72,-1,.28,690),
 ('06_Hacia_el_Azogue',77,-.5,92,.5,.25,698),
 ('07_Regreso',83,0,68,-.6,.36,754),
 ('08_Suelo',30,0,32,1.9,1.05,691)]:
  o=xy(s,v).tolist();al=xy(a,bv)
  giro=math.atan2(al[0]-o[0],al[1]-o[1])
  camaras=[];muestras=[]
  for visible in [False,True]:
   info=p.evaluate("""([pos,giro,h,sol,visible])=>{
     const {w,opt,stage,draw}=game,d=w.data
     for(let id of ['BA01','BA02']){
       const m=stage.scene.getObjectByName('Firme_'+id)
       m.visible=visible
     }
     d.p=pos;d.a=d.yaw=giro;d.pitch=h;opt.eye=true;opt.solar=d.s.minuto=sol
     w.updateNPCs();draw()
     return {camara:stage.cam.position.toArray(),rotacion:stage.cam.rotation.toArray(),tri:stage.renderer.info.render.triangles}
   }""",[o,giro,h,sol,visible])
   camaras.append(info)
   png=p.screenshot(type='png')
   import io
   img=Image.open(io.BytesIO(png)).convert('RGB')
   muestras.append(img)
   img.save(dest/(nom+('_B' if visible else '_A')+'.jpg'),quality=94)
  assert all(camaras[0][k]==camaras[1][k]for k in ['camara','rotacion'])
  f=ImageChops.difference(*muestras).convert('L').histogram()
  cambio=round(sum(f[5:])/sum(f)*100,3)
  r=dict(archivo=nom,cambio_5_de_255_porcentaje=cambio,s=s,v=v,hora=sol,camaras=camaras)
  print(nom,cambio,camaras[1]['tri']-camaras[0]['tri'],flush=True)
  assert cambio>.02,(nom,camaras)
  vistas.append(r)
 b.close()
 assert not errores,errores
 resultado=dict(juego=sha((BASE.parent/'PrototipoWeb'/juego).read_bytes()),metodo='Una vista con y sin BA01 y BA02, comparada antes de comprimir. Se conserva la hora en minutos, la misma posición y la misma orientación. La métrica de cambio mide diferencia visual, no precisión cartográfica.',materiales=model,tomas=vistas,errores=errores)
 (dest/'prueba.json').write_text(json.dumps(resultado,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
with sync_playwright() as pw:capturar(pw)

