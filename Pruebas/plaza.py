"""Fotogramas de lectura de la Plaza de España. Misma óptica y escena en todas las iteraciones."""
from browser import *
import sys,hashlib
game=os.getenv('JUEGO','Jugar.html')
dest=BASE/'Web'/'Lectura'/(sys.argv[1] if len(sys.argv)>1 else 'Actual')
dest.mkdir(exist_ok=True,parents=True)
datos={'juego_sha256':hashlib.sha256((BASE.parent/'PrototipoWeb'/game).read_bytes()).hexdigest(),'optica':'Primera persona, 1,65 m respecto al suelo jugable, FOV vertical 56 grados','tomas':[]}
with sync_playwright() as pw:
 b,a=abrir(pw,1440,810,game=game)
 errores=[];a.on('pageerror',lambda e: errores.append(str(e)))
 a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=90000)
 a.evaluate("()=>{const {w,applyLayers,opt}=game;w.data.lab=true;w.data.entry=-1;w.data.t=22;opt.eye=true;opt.names=false;applyLayers();game.press('hide')}")
 vistas=[
 ('Banco_este',86.25,-28.44,-1.05,.035,578),
 ('Banco_norte',59.85,-16.77,1.52,.04,629),
 ('Puestos',64,-28,-.35,-.18,643),
 ('Castillo',69,-22,-1.228,-.216,690),
 ('Mirada',65,-24,-.184,-.055,749),
 ('Frentes',68,-33,.078,-.163,585),
 ('Ayuntamiento',33,-39,2.964,-.054,585),
 ('Banco_carcel',21.1,-35.70,.286,.22,578),
 ('Portal',21.12,-42.33,1.74,-.08,558),
 ('Calle',37.94,-37.32,.66,-.039,563),
 ('Azogue',6.73,71.05,-1.2,-.174,578)]
 for name,x,y,a0,pitch,t in vistas:
  if len(sys.argv)>2 and name not in sys.argv[2:]:continue
  info=a.evaluate('''([x,y,a,pitch,t])=>{
   const {w,draw,opt,stage}=game,d=w.data
   d.p=[x,y];d.a=d.yaw=a;d.pitch=pitch;opt.solar=d.s.minuto=t
   w.updateNPCs();draw()
   return {camara:stage.cam.position.toArray(),direccion:stage.cam.rotation.toArray(),tris:stage.renderer.info.render.triangles}
  }''',[x,y,a0,pitch,t])
  a.screenshot(path=str(dest/(name+'.jpg')),quality=95)
  datos['tomas'].append(dict(vista=name,p=[x,y],minuto=t,**info))
  print(name,info['tris'],flush=True)
 b.close()
 assert not errores,errores
 (dest/'tomas.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n')
