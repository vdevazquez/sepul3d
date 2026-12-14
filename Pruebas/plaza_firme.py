"""Luz, escala UV y movimiento sobre los dos paños oscuros de la Plaza de España.
    MESA=1 JUEGO=/tmp/JuegoAF.html python Pruebas/plaza_firme.py AF
"""
from browser import *
import math,sys,hashlib
from PIL import Image,ImageChops
dest=BASE/'Web'/'Plaza'
version=sys.argv[1]
folder=dest/version
folder.mkdir(parents=True,exist_ok=True)
baldosas=BASE.parent/'Arte/Plaza'
datos=json.loads((baldosas/'Modulos.json').read_text(encoding='utf-8'))
texturas=json.loads((baldosas/'Texturas.json').read_text(encoding='utf-8'))
juego=os.getenv('JUEGO','Jugar.html')
estado={'juego_sha256':hashlib.sha256((BASE.parent/'PrototipoWeb'/juego).read_bytes()).hexdigest(),'tomas':[]}
def xy(s,d):return [datos['A'][k]+s*datos['T'][k]+d*datos['N'][k] for k in (0,1)]
def apuntar(a,b):return math.atan2(b[0]-a[0],b[1]-a[1])
def firma(raw):return hashlib.sha256(raw).hexdigest()
FOTOS=[
  ('Bancos',15.8,-7.42,5.5,-9.6,.623,650,True),
  ('Centro',14.1,-3.69,4.7,-8.4,.899,650,True),
  ('Adoquines',17.2,-4.52,10,-4.52,.849,728,True),
  ('Regidor',13.5,-5.7,-10,-3.7,.164,712,True),
  ('Quiosco',9.2,-4.42,22.4,-12,.165,716,True),
  ('Solana',28.63,5.53,12.4,1.12,.816,857,True),
  ('Frente',25.41,4.54,16,-6,.36,658,False)]
def prueba(pw):
    b,p=abrir(pw,1344,756,game=juego)
    errores=[]
    p.on('pageerror',lambda e: errores.append(str(e)))
    p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=200000)
    p.evaluate("()=>{const {w,applyLayers,opt}=game;w.data.lab=true;w.data.entry=-1;w.data.t=22;opt.eye=true;opt.names=false;applyLayers();game.press('hide')}")
    datosM=p.evaluate("""async ([datos,t])=>{
      const o={}
      const sha=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),d=>d.toString(16).padStart(2,'0')).join('')
      for(const id of ['P01','P05']){
        const m=game.stage.scene.getObjectByName('Firme_'+id),g=m.geometry
        const {map,bumpMap}=m.material,a=g.attributes.position.array,k=g.attributes.uv.array
        const z=map.image
        let err=0
        for(let l=0;l<a.length/3;l++){
          const x=a[3*l]-datos.A[0],y=-a[3*l+2]-datos.A[1]
          const u=(x*datos.T[0]+y*datos.T[1])/t[id].ancho_m,v=1-(x*datos.N[0]+y*datos.N[1])/t[id].fondo_m
          err=Math.max(err,Math.abs(u-k[2*l]),Math.abs(v-k[2*l+1]))
        }
        o[id]={mapa:[z.width,z.height],uv_max_px:err*z.width,vertices:a.length/3,tris:g.index.count/3,
           posicion:await sha(a),indices:await sha(g.index.array),version:map.version,
           rgba:z.data?await sha(z.data):null,alto:bumpMap.image.data?await sha(bumpMap.image.data):null}
      }
      return o
    }""",[datos,texturas])
    estado['materiales']=datosM
    if version!='AE':
        color=Image.open(baldosas/'Color.png').convert('RGBA')
        h=Image.open(baldosas/'Altura.png').convert('L')
        r=Image.open(baldosas/'Rugosidad.png').convert('L')
        alto=Image.merge('RGBA',(h,r,Image.new('L',color.size,0),Image.new('L',color.size,255)))
        for k,r in datosM.items():
            assert r['uv_max_px']<.01 and r['mapa']==[1024,1024],r
            assert firma(color.tobytes())==r['rgba'] and firma(alto.tobytes())==r['alto'],(k,r)
    for nombre,s,d,t,b2,pitch,hora,primera in FOTOS:
        punto=xy(s,d)
        rot=apuntar(punto,xy(t,b2))
        info=p.evaluate("""([p,a,f,v,h])=>{
          const {w,opt,stage,draw}=game,d=w.data
          d.p=p;d.a=d.yaw=a;d.pitch=f;opt.eye=v;opt.solar=d.s.minuto=h
          w.updateNPCs();draw()
          return {camara:stage.cam.position.toArray(),direccion:stage.cam.rotation.toArray(),triangulos:stage.renderer.info.render.triangles}
        }""",[punto,rot,pitch,primera,hora])
        p.screenshot(path=str(folder/(nombre+'.jpg')),quality=95)
        estado['tomas'].append(dict(vista=nombre,pos=punto,hora_minutos=hora,**info))
        print(version,nombre,info['triangulos'],flush=True)
    b.close()
    assert not errores,errores
    if version!='AE' and (dest/'AE/control.json').exists():
        previo=json.loads((dest/'AE/control.json').read_text(encoding='utf-8'))
        assert {k:d['posicion']for k,d in datosM.items()}=={k:d['posicion']for k,d in previo['materiales'].items()}
        assert {k:d['indices']for k,d in datosM.items()}=={k:d['indices']for k,d in previo['materiales'].items()}
        for p,q in zip(previo['tomas'],estado['tomas']):
            assert p['camara']==q['camara'] and p['direccion']==q['direccion']
            nom=p['vista']+'.jpg'
            a,b=(Image.open(dest/r/nom)for r in ['AE',version])
            f=ImageChops.difference(a,b).convert('L').histogram()
            q['dif_8_255_pct']=round(sum(f[9:])/sum(f)*100,3)
            assert q['dif_8_255_pct']>0
    (folder/'control.json').write_text(json.dumps(estado,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with sync_playwright()as pw:prueba(pw)
