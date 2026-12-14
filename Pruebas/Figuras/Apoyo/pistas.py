"""Ver las pistas de la partida a la distancia de lectura y con cámara de detalle."""
from pathlib import Path
import base64,hashlib,json,sys,tempfile,os,zipfile,shutil
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from browser import abrir,sync_playwright
salida=Path(os.environ.get('DESTINO',D/'Partida'))
salida.mkdir(exist_ok=True,parents=True)
with tempfile.TemporaryDirectory() as carpeta,sync_playwright() as pw:
    ruta=Path(carpeta)/'Juego.html'
    if 'JUEGO' in os.environ:shutil.copyfile(Path(os.environ['JUEGO']),ruta)
    elif (D.parents[2]/'PrototipoWeb/Jugar.html').exists():shutil.copyfile(D.parents[2]/'PrototipoWeb/Jugar.html',ruta)
    else:
        with zipfile.ZipFile(D.parents[2]/'Jugar/Sepulveda.zip') as paquete:
            fuente=next(s for s in paquete.namelist()if s.endswith('Jugar.html'))
            ruta.write_bytes(paquete.read(fuente))
    huella=hashlib.sha256(ruta.read_bytes()).hexdigest()
    b,p=abrir(pw,width=1280,height=720,game=ruta)
    p.set_default_timeout(120000)
    error=[]
    p.on('pageerror',lambda e:error.append(str(e)))
    p.on('console',lambda a:error.append(a.text)if a.type=='error'else None)
    p.wait_for_function('typeof window.game!=="undefined"')
    print(huella[:10],flush=True)
    rep={'sha256Html':huella,'chromium':b.version,'vista':[1280,720],'capturas':{},'errores':error}
    for id,punto in [('grano',[22.49,-42.42]),('huellas',[49,-22.1])]:
        v=p.evaluate('''([id,punto])=>{
            const g=game,{stage:st}=g,r=st.renderer;
            g.close();
            const d=g.spawn(),a=g.main.at(g.main.near(punto).m-2.25);
            d.entry=-1;d.lab=true;d.p=a;d.a=d.yaw=Math.atan2(punto[0]-a[0],punto[1]-a[1]);
            d.pitch=id==='grano'?.847:.792;
            g.resume(d);g.opt.solar=540;
            const o=st.nodes[id],fotos={};
            const toma=k=>{
                const m=o.children[0].geometry;
                fotos[k]={camara:st.cam.position.toArray(),quaternion:st.cam.quaternion.toArray(),fov:st.cam.fov,
                    centro:o.position.toArray(),orientacion:o.rotation.toArray(),
                    vertices:m.attributes.position.count,triangulos:m.index.count/3,
                    jpg:r.domElement.toDataURL('image/jpeg',.965).split(',')[1]};
            };
            g.opt.eye=true;g.draw(1/60);
            toma(id+'_vista');
            const ang=id==='grano'?1.2:1.75,h=id==='grano'?.217:.942;
            st.cam.position.copy(o.position);
            st.cam.position.x-=h*Math.sin(ang)*.71;st.cam.position.y+=h;
            st.cam.position.z+=h*Math.cos(ang)*.71;
            st.cam.lookAt(o.position);st.cam.updateMatrixWorld();
            r.render(st.scene,st.cam);
            toma(id+'_detalle');
            g.opt.eye=false;g.draw(1/60);
            toma(id+'_calle');
            return fotos;
        }''',[id,punto])
        for nombre,foto in v.items():
            (salida/(nombre+'.jpg')).write_bytes(base64.b64decode(foto.pop('jpg')))
            rep['capturas'][nombre]=foto
        print(id,v[id+'_vista']['vertices'],v[id+'_vista']['triangulos'],flush=True)
    (salida/'pistas.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    assert not error,error
    b.close()
