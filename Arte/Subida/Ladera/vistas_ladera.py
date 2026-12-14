"""Capturas de la copia autónoma. Recursos externos bloqueados, sin servidor HTTP."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,os,gzip,json,base64
R=Path(__file__).resolve().parent
S=R.parent
TMP=Path(os.environ['LADERA_TMP'])
MURO=Path(os.environ.get('MURO_GLB',S/'Margen_ensayo.glb'))
src=TMP/'Ladera.tmp.html'
dst=Path(os.environ.get('DESTINO',TMP/'Vistas'))
dst.mkdir(exist_ok=True)
def leer(f):return json.loads(Path(f).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def poses():
    estacion=lambda code,m,dir,eye,pitch,sol=9,**kwargs:dict(codigo=code,m=m,dir=dir,eye=eye,pitch=pitch,sol=sol,**kwargs)
    out=[estacion('P73',72.90,1,True,.120),estacion('P77',77.72,1,True,.225),estacion('P81',81.3,1,True,.116),estacion('P85',85.05,1,True,.225),estacion('P83',83.35,-1,True,.405,15),estacion('V83',83.35,-1,False,.305,15)]
    if (TMP/'Camaras_protegida.json.gz').exists():
        pos=json.load(gzip.open(TMP/'Camaras_protegida.json.gz'));d=leer(TMP/'Camaras_protegida.json')
        for name,j,item in [('G79',56,74),('G81',71,128),('G85',93,94)]:
            q=d['pruebas'][j];v=next(t for t in pos if t[0]==j and t[1]==item)
            an=dict(p=v[2:4],yaw=v[8],cam=dict(position=v[5:7],z=v[7],yaw=v[8],pitch=v[9],shoulder=bool(v[10])))
            out.append(estacion(name,q['s'],1,False,q['pitch'],9,giro=an))
    return out
def hacer():
    html=src.read_bytes();ref=leer(S/'medicion_desembarco.json')
    mani=leer(MURO.with_suffix('.json'))
    W=int(os.getenv('ANCHO',1152))
    casos=os.getenv('VISTAS','P77 P81 P83 V83 G79 G81').split()
    modos=os.getenv('CAPAS','Original Conjunto').split()
    url='http://127.0.0.1:7787/Ladera.html?qa=1&verificar=1'
    with sync_playwright()as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--renderer-process-limit=2','--num-raster-threads=1'])
        pg=b.new_page(viewport={'width':W,'height':W*9//16},device_scale_factor=1)
        errors=[]
        pg.on('pageerror',lambda e:(errors.append(str(e)[:400]),print('ERROR',str(e)[:400],flush=True)))
        pg.on('console',lambda e:print(e.type,e.text[:260],flush=True)if e.type=='error'else None)
        pg.route('**/*',lambda req:req.fulfill(body=html,content_type='text/html;charset=utf-8')if req.request.url==url else req.abort())
        pg.set_default_timeout(600_000)
        pg.goto(url,wait_until='load')
        print('cargado',flush=True)
        if errors:raise RuntimeError(errors)
        pg.wait_for_function('window.game&&window.sumasGLB&&Object.keys(sumasGLB).length===game.totalModelos&&window.arboladoLadera&&window.ampliarES')
        assert not errors
        q=pg.evaluate("""() => {
          Object.assign(game.opt,{eye:true,scale:1,eco:false,trees:true,cars:false,names:false,traces:false,gentle:false,light:true})
          game.stage.resize()
          const gl=game.stage.renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
          return {gl:info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),lotes:game.totalModelos,glb:sumasGLB.Margen,caras:rasanteLadera.caras}
        }""")
        print('activa',q,flush=True)
        assert q['glb']==sha(MURO.read_bytes())
        banco=leer(R/'Guardas.json')
        lecturas=pg.evaluate((R/'prueba_navegador.js').read_text(),banco)
        (dst/'Partidas_web.json').write_text(json.dumps(lecturas,ensure_ascii=False,indent=1)+'\n')
        print('partidas',len(lecturas),flush=True)
        resultados=dict(version=b.version,sha=sha(html),resolucion=[W,W*9//16],motor=q,origen=mani['creditos'],nota='Estudio temporal con la misma cámara de inspección y el mismo avance. Solo cambia la visibilidad del murete, la cobertura de la banda del firme y la presentación del follaje. Los giros reutilizan las posiciones ensayadas en Camaras_protegida.json.',vistas={})
        for esc in poses():
            nombre=esc['codigo']
            if nombre not in casos:continue
            registro=resultados['vistas'][nombre]={}
            opciones=modos+(['Margen']if nombre=='P77'and'Margen'not in modos else [])
            if os.getenv('SIMPLIFICAR')and nombre not in ('P77','P81'):opciones=['Conjunto']
            for modo in opciones:
                a=pg.evaluate((R/'vista_ladera.js').read_text(),[ref,esc,modo])
                png=base64.b64decode(a.pop('png').split(',')[1]);assert len(png)>12_000
                archivo=nombre+'_'+modo+'.png';a['nombre']=archivo;a['sha256']=sha(png)
                (dst/archivo).write_bytes(png)
                print(archivo,round(a['draw_ms']),a['pared'],a['copas'],a['es01'],a['erroresGL'],flush=True)
                if registro:
                    antes=next(iter(registro.values()))
                    for k in ('p','camera','hombro','sol','rumbo'):assert a[k]==antes[k],(nombre,k,a[k],antes[k])
                assert a['pared']==(modo!='Original')and a['erroresGL']==0
                registro[modo]=a
                (dst/'Lectura.json').write_text(json.dumps(resultados,ensure_ascii=False,indent=1)+'\n')
                if errors:raise RuntimeError(errors)
        b.close()
if __name__=='__main__':hacer()
