"""Fotogramas y rayos en la aplicación web real, con datos cargados de solo lectura."""
import sys,os,base64,json,hashlib,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'Pruebas'))
from browser import abrir,sync_playwright
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def motor(html,label,carpeta,version):
    assert html.is_file() and label.replace('_','').isalnum()
    # Raycaster de la versión de Three correspondiente, fuera del HTML de prueba.
    source="""import {Raycaster} from 'three'; window.pruebaRayos=Raycaster"""
    lib=subprocess.check_output(['node','--input-type=module','-e',"""import {buildSync} from 'esbuild';
    const js=buildSync({stdin:{contents:process.argv[1],resolveDir:process.cwd()},bundle:true,format:'iife',minify:true,write:false});
    process.stdout.write(js.outputFiles[0].text)""",source],cwd=R/'PrototipoWeb',text=True)
    t=Path(version)/'reproducir.js'
    js=t.read_text()
    assert 'game.tick(1/60,input)' in js and 'window.advance='in js
    report={'archivo':html.name,'sha256_html':sha(html),'sha256_reproducir':sha(t),'sha256_escaneo':sha(D/'rayos.js'),'paso_s':1/60,'fps_reproduccion':30,'pantalla':[1280,720],'fotogramas':{}}
    with sync_playwright() as pw:
        b,a=abrir(pw,1280,720,game=html.resolve())
        err=[]
        a.on('pageerror',lambda e:err.append(str(e)))
        try:
            a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=200000)
            a.evaluate("lib=>{(0,eval)(lib)}",lib)
            a.evaluate(js,dict(kind='ruta',debug=False,scale=1,sombras=True))
            report['navegador']=b.version
            report.update(a.evaluate("""()=>{const gl=game.stage.renderer.getContext();return {modelos:game.totalModelos,gpu:gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)}}"""))
            for n in [1350,2600]:
                r=a.evaluate((D/'rayos.js').read_text(),n)
                shot=carpeta/(label+str(n)+'.jpg')
                shot.write_bytes(base64.b64decode(r.pop('img')))
                r['sha256_jpeg']=sha(shot)
                report['fotogramas'][str(n)]=r
                print(label,n,r['p'],r['camara'],flush=True)
            if label=='Integrado':
                spec={'v':json.loads((D/'Pie0583.json').read_text())['vertices'],
                      'p':json.loads((R/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json').read_text())[583][1][0],
                      'z':json.loads((D/'Apoyo0583.json').read_text())['583']}
                report['sha256_cierre']=sha(D/'cierre.js')
                report['cierre']=a.evaluate((D/'cierre.js').read_text(),spec)
                print(report['cierre'])
            assert not err,err
        finally:
            b.close()
    (carpeta/(label+'.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':
    os.environ['MESA']='1'
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    motor(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]),sys.argv[4] if len(sys.argv)>4 else R/'Pruebas')
