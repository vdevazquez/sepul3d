"""Cuatro miradas y una marcha perpendicular sobre el paño T01 en navegadores de escritorio."""
from browser import *
import math,sys,hashlib
game=os.getenv('JUEGO','Jugar.html')
nombre=sys.argv[1]
carpeta=BASE/'Web'/'T01'/nombre
carpeta.mkdir(exist_ok=True,parents=True)
datos=json.loads((BASE.parent/'Arte/Trigo/Firme/Losas.json').read_text())
def puesto(u,v):
 return [datos['A'][i]+u*datos['T'][i]+v*datos['N'][i] for i in [0,1]]
rumbo=math.atan2(-datos['N'][0],-datos['N'][1])
salida={'juego_sha256':hashlib.sha256((BASE.parent/'PrototipoWeb'/game).read_bytes()).hexdigest(),'tomas':[]}
with sync_playwright() as pw:
 b,a=abrir(pw,1440,810,game=game)
 errores=[];a.on('pageerror',lambda e: errores.append(str(e)))
 a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=180000)
 a.evaluate("()=>{const {w,applyLayers,opt}=game;w.data.lab=true;w.data.entry=-1;w.data.t=22;opt.eye=true;opt.names=false;applyLayers();game.press('hide')}")
 for name,u,v,giro,pitch,t in [
   ('Puerta',7.29,3.55,0,.79,649),('Banco',6.26,4.24,.816,.765,649),('Rasante',12,4.35,-1.34,.53,779),('Frente',7.41,6.73,-.009,.448,558)]:
  info=a.evaluate('''([p,ang,pitch,t])=>{
   const {w,draw,opt,stage}=game,d=w.data
   d.p=p;d.a=d.yaw=ang;d.pitch=pitch;opt.solar=d.s.minuto=t
   w.updateNPCs();draw()
   const paño=stage.scene.getObjectByName('Firme_T01')
   if(!paño?.parent.visible)throw Error('Paño T01 oculto')
   return {camara:stage.cam.position.toArray(),direccion:stage.cam.rotation.toArray(),tris:stage.renderer.info.render.triangles,mapa:[paño.material.map.image.width,paño.material.map.image.height]}
  }''',[puesto(u,v),rumbo+giro,pitch,t])
  a.screenshot(path=str(carpeta/(name+'.jpg')),quality=95)
  salida['tomas'].append(dict(vista=name,s=u,d=v,minuto=t,**info))
  print(name,info['mapa'],flush=True)
 a.evaluate('''([p,ang])=>{
   const {w,draw,opt}=game,d=w.data
   d.p=p;d.a=d.yaw=ang;d.pitch=.39;w.stop();opt.eye=false;w.updateNPCs();draw()
  }''',[puesto(7.5,6.34),rumbo])
 for i in range(4):
  tr=a.evaluate('''() => {
   let {w,run}=game
   run(33,{y:1})
   return {pos:w.data.p,camara:game.stage.cam.position.toArray()}
  }''')
  a.screenshot(path=str(carpeta/('Paso_'+str(i+1)+'.jpg')),quality=94)
  salida['tomas'].append(dict(vista='Paso_'+str(i+1),**tr))
 assert math.dist(tr['pos'],puesto(7.5,6.34))>3
 b.close()
 assert not errores,errores
 (carpeta/'control.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n')
