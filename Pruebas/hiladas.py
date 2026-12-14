"""Comparar dos lecturas del suelo con la misma óptica del estudio de Blender."""
from pathlib import Path
import base64,sys,os,json,hashlib,math,io
import numpy as np
from PIL import Image,ImageChops
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from browser import abrir,sync_playwright
fuente=Path(os.environ.get('JUEGO',base.parent/'PrototipoWeb'/'Jugar.html'))
cam=Path(os.environ.get('OPTICAS',base.parent/'Arte/Geometria/Opticas.json'))
xs=json.loads(cam.read_text(encoding='utf-8'))
guardar=base/sys.argv[1]
guardar.mkdir(exist_ok=True,parents=True)
def sha(b):return hashlib.sha256(b).hexdigest()
informe={'pagina':sha(fuente.read_bytes()),'metodo':'Three.js a 1440 × 810. Comparativa entre la superficie anterior, ensayo y textura ligera. Misma óptica y terreno. Personajes apagados. El cambio entre versiones mide el efecto y no la exactitud.','camaras':{},'series':{},'diferencias':[]}
def verificar(tabla,modo):
 for id,a in tabla.items():
    carpeta=base.parent/'Arte'
    if id=='T02':
        if modo=='A':continue
        carpeta=carpeta/'Referencias/Pavimentos'
        if modo=='L':carpeta/='Ligero'
    else:
        carpeta=carpeta/'Calzada'
        if modo=='L':continue
        if modo=='B':carpeta/='Adoquin'
    tex=Image.open(carpeta/'Color.png').convert('RGBA')
    r,g=(Image.open(carpeta/(k+'.png')).convert('L') for k in ['Altura','Rugosidad'])
    d=Image.merge('RGBA',[r,g,Image.new('L',r.size,0),Image.new('L',r.size,255)])
    assert sha(tex.tobytes())==a['color'] and sha(d.tobytes())==a['detalle'],(modo,id)
def serie(pw,k,cadena):
 b,p=abrir(pw,1440,810,qs='?qa=1&inicio=1'+cadena,game=fuente)
 p.set_default_timeout(210000)
 errores=[];p.on('pageerror',lambda e:errores.append(str(e)))
 p.wait_for_function('()=>game.totalModelos>0&&game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos')
 p.wait_for_selector('#load',state='hidden')
 informe['navegador']=b.version
 superficies=p.evaluate("""async ()=>{
    const {w,opt,stage}=game,{nodes,shadows,cord,marker,scene}=stage
    opt.names=false
    const h=async a=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',a)),x=>x.toString(16).padStart(2,'0')).join('')
    for(const o of [...Object.values(nodes),...Object.values(shadows),...cord,marker])o.visible=false
    const superficies={}
    for(const id of ['BA01','T02']){
     const {geometry:g,material:m}=scene.getObjectByName('Firme_'+id)
     const a=g.attributes
     superficies[id]={area:g.userData.area,vert:a.position.count,tris:g.index.count/3,
       indices:await h(g.index.array),posiciones:await h(a.position.array),uv:await h(a.uv.array),ao:await h(a.uv2.array),
       peso:a.color?await h(a.color.array):null,pixeles:m.map.image.width,color:m.map.image.data?await h(m.map.image.data):null,
       detalle:m.bumpMap?.image.data?await h(m.bumpMap.image.data):null}
    }
    return superficies
 }""")
 verificar(superficies,k)
 info=informe['series'][k]={'capas':superficies,'imagenes':[]}
 for n,t in [('C110',646),('C111',698),('C112',641),('C113',753),('C112',940),('C110',910)]:
    v=xs[n]
    informe['camaras'][n]=v
    a=p.evaluate("""([v,t])=>{
     const {cam,renderer,scene,light,flight}=game.stage
     const [x,y,z]=v.xyz,[e,n,u]=v.frente
     const p=[x,y]
     cam.fov=360/Math.PI*Math.atan(v.alto_px*.5/v.focal_px)
     cam.position.set(x,z,-y);cam.up.set(v.arriba[0],v.arriba[2],-v.arriba[1])
     cam.lookAt(x+e,z+u,-y-n);cam.updateProjectionMatrix();cam.updateMatrixWorld()
     flight(false,true);light(p,t,true,false,false,false,true)
     renderer.render(scene,cam)
     const r=renderer.info.render
     return {camara:cam.position.toArray(),quaternion:cam.quaternion.toArray(),fov:cam.fov,
        tris:r.triangles,llamadas:r.calls,url:renderer.domElement.toDataURL('image/png').split(',')[1]}
    }""",[v,t])
    assert math.dist(a['camara'],[v['xyz'][0],v['xyz'][2],-v['xyz'][1]])<.00001
    nom=n+'_'+str(t)
    f=guardar/(nom+'_'+k+'.jpg')
    img=Image.open(io.BytesIO(base64.b64decode(a.pop('url')))).convert('RGB')
    assert img.size==(1440,810)
    img.save(f,quality=95,subsampling=0)
    a.update(foto=f.name,sha=sha(f.read_bytes()),minuto=t,toma=n)
    info['imagenes'].append(a)
    if k=='A':anteriores[nom]=img
    if k in ('B','L'):
        f0=anteriores[nom]
        dif=ImageChops.difference(img,f0).convert('L')
        cambio=round(float((np.asarray(dif)>=5).mean())*100,3)
        media=round(float(np.asarray(dif).mean()),3)
        if k=='B':assert cambio>.02
        if k=='B':anteriores[nom]=img
        informe['diferencias'].append(dict(desde='A' if k=='B' else 'B',hasta=k,imagen=nom,porcentaje_5sobre255=cambio,cambio_medio=media))
    print(k,n,t,a['tris'],a['llamadas'],flush=True)
 assert not errores,errores
 b.close()
anteriores={}
with sync_playwright() as pw:
 for k,cadena in [('A','&asfalto&trigoUniforme'),('B',''),('L','&texturasLigeras')]:
    serie(pw,k,cadena)
    a=informe['series'][k];origen=informe['series']['A']
    for id in ['BA01','T02']:
      for campo in ['indices','posiciones','ao','peso','area','vert','tris']:
        assert a['capas'][id][campo]==origen['capas'][id][campo],(k,id,campo)
    for t,u in zip(a['imagenes'],origen['imagenes']):
      for campo in ['camara','quaternion','fov','tris','llamadas']:assert t[campo]==u[campo],(campo,t,u)
    (guardar/'prueba.json').write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
print('OK. Comparadas cámaras, geometría, dibujo y mapas. Tomadas 18 imágenes.')
