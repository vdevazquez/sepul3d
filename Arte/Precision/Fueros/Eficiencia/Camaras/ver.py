"""Jugar el mismo tramo de dos HTML y comparar el framebuffer antes de comprimir la evidencia."""
from pathlib import Path
import sys,os,json,base64,hashlib,tempfile
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MESA']='1';os.environ['LP_NUM_THREADS']='1'
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent
R=D.parents[4]
sys.path.insert(0,str(R/'Pruebas'))
from browser import abrir,sync_playwright
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# paso, orientación en planta, inclinación de control. En ES01 se mira adelante en el eje.
tomas={'curva':[('01_LosFueros',None,[13.,-48.1],.85),('02_Juntas',None,[10.5,-47.7],.76)],
 'ruta':[('03_Empalme',172,[25.66,-44.32],.75),('04_Trigo',585,[34.7,-40.05],.79),
         ('05_Barbacana',2230,[46.4,7.62],.85),('06_Transicion',2905,[39.9,13.66],.82),
         ('07_Asfalto',3460,[32.4,25.6],.91),('08_Puerta',5580,None,None),
         ('09_Adoquin',5770,[-3.8,77.38],.89),('10_Jardin',6120,[-11,80.6],.83),
         ('11_Verja',6270,[-13.45,84.3],.72),('12_Museo',6447,None,None)],
 'subida':[('13_Comienzo',455,1.72,.89),('14_Canal',1290,1.67,.87),('15_Giro',2215,1.74,.85),('16_Cumbre',3010,1.96,.89)]}
def tomar(html,version,destino):
    datos={'html':html.name,'archivo_sha256':sha(html),'sesion':{},'capturas':{}}
    with sync_playwright()as pw:
        b,p=abrir(pw,960,540,qs='?qa=1&inicio=1',game=html.resolve())
        errores=[]
        p.on('pageerror',lambda e:errores.append(str(e)))
        try:
            p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=215000)
            p.evaluate("()=>{game.opt.sound=false;game.audio.enabled=false;game.opt.solar=540}")
            datos['sesion']=p.evaluate("""()=>{const g=game.stage.renderer.getContext()
             return {gpu:g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),modelos:game.totalModelos,resolucion:[g.drawingBufferWidth,g.drawingBufferHeight],opciones:game.opt}}""")
            datos['sesion']['navegador']=b.version
            for clase,lote in tomas.items():
                if clase!='curva':
                    p.evaluate("()=>game.resume(game.spawn())")
                    p.evaluate((R/'Pruebas/reproducir.js').read_text(),dict(kind=clase,scale=1,sombras=True))
                for nombre,paso,mirar,inclinacion in lote:
                    cfg=dict(paso=paso,mirar=mirar,inclinacion=inclinacion)
                    r=p.evaluate((D/'capturar.js').read_text(),cfg)
                    jpg=D/(version+'_'+nombre+'.jpg')
                    jpg.write_bytes(base64.b64decode(r.pop('foto')))
                    png=destino/(version+'_'+nombre+'.png')
                    png.write_bytes(base64.b64decode(r.pop('png')))
                    datos['capturas'][nombre]=dict(**r,entrada=cfg,sha256=sha(jpg),framebuffer=sha(png),clase=clase)
                    print(version,nombre,[round(a,2)for a in r['p']],round(r['t'],4),flush=True)
            assert not errores,errores
        finally:b.close()
    (D/(version+'.json')).write_text(json.dumps(datos,ensure_ascii=False,indent=1)+'\n')
    return datos
def contrastar(d,a,b):
    assert a['sesion']==b['sesion']
    informe={'compilaciones':[a['archivo_sha256'],b['archivo_sha256']],
        'fuentes':{p.name:sha(p)for p in [D/'ver.py',D/'capturar.js',R/'Pruebas/reproducir.js',R/'Pruebas/browser.py']},
        'metodo':'Diferencia absoluta en cada píxel del canvas RGB8 sin HUD. Cálculo antes de la compresión de los JPEG. Misma posición, orientación, sol y segundo de simulación.',
        'tomas':{}}
    for nombre,u in a['capturas'].items():
        v=b['capturas'][nombre]
        for k in ['t','p','camara','fov','entrada']:assert u[k]==v[k],(nombre,k,u[k],v[k])
        datos=[np.asarray(Image.open(d/(l+'_'+nombre+'.png')),dtype=np.int16)[:,:,:3]for l in ['AO3','AO4']]
        delta=np.abs(datos[0]-datos[1])
        y=delta.max(axis=2)
        xx,yy=np.unravel_index(y.argmax(),y.shape)
        resumen={'media_rgb':float(delta.mean()),'max':int(y.max()),'p95':float(np.percentile(y,95)),
           'p99':float(np.percentile(y,99)),'pixel_mayor_cambio':[int(yy),int(xx)],'sobre8':float((y>8).mean()),
           'sobre32':float((y>32).mean()),'sobre64':float((y>64).mean())}
        informe['tomas'][nombre]=resumen
        print(nombre,round(resumen['media_rgb'],4),resumen['p99'],round(resumen['sobre32'],6),flush=True)
    (D/'Diferencias.json').write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    with tempfile.TemporaryDirectory()as folder:
        d=Path(folder)
        a=tomar(Path(sys.argv[1]),'AO3',d)
        b=tomar(Path(sys.argv[2]),'AO4',d)
        contrastar(d,a,b)
