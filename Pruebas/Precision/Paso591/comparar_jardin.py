"""AM sin cambios. Dos capas independientes en memoria, activadas tras avanzar cada paso."""
from escanear import *
Q=R/'Arte/Precision/Paso591'
def prueba(html):
    os.environ['MESA']='1'
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    source="""import * as T from 'three'
    import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
    import {sueloJardin} from '../Arte/Precision/Paso591/jardin.js'
    import {superficie} from './tramado.js'
    window.pruebaRayos=T.Raycaster
    window.ensayoJ=async(data)=>{
     const {scene,renderer}=game.stage
     const material=scene.getObjectByName('Firme_A04')?.material
     if(!material)throw Error('Falta el paño de control')
     const suelo=sueloJardin(T,superficie,material.aoMap)
     const raw=Uint8Array.from(atob(data),s=>s.charCodeAt(0))
     const gltf=await new GLTFLoader().parseAsync(raw.buffer,'')
     const modelo=gltf.scene
     modelo.name='Jardin (prueba aislada)'
     modelo.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true;m.userData.fija='pared'}})
     scene.add(suelo);scene.add(modelo)
     window.variante=(index)=>{
      suelo.visible=index>0;modelo.visible=index>1
      renderer.shadowMap.needsUpdate=true
     }
     window.variante(0)
     return {area:suelo.geometry.userData,triangulos:(suelo.geometry.index?.count??suelo.geometry.attributes.position.count)/3,vertices:suelo.geometry.attributes.position.count}
    }"""
    lib=subprocess.check_output(['node','--input-type=module','-e',"""import {buildSync} from 'esbuild'
    const js=buildSync({stdin:{contents:process.argv[1],resolveDir:process.cwd()},bundle:true,format:'iife',minify:true,write:false})
    process.stdout.write(js.outputFiles[0].text)""",source],cwd=R/'PrototipoWeb',text=True)
    t=R/'Pruebas/reproducir.js'
    js=t.read_text()
    inputs=[t,D/'comparar_jardin.py',D/'rayos.js',Q/'Jardin_ensayo.glb',Q/'jardin.js',Q/'J01.json',R/'PrototipoWeb/tramado.js']
    report={'archivo':html.name,'sha256_html':sha(html),'sha256':{str(p.relative_to(R)):sha(p)for p in inputs},'paso_s':1/60,'pantalla':[1024,576],'fotogramas':{}}
    with sync_playwright()as pw:
        b,a=abrir(pw,1024,576,game=html.resolve())
        err=[]
        a.on('pageerror',lambda e:err.append(str(e)))
        try:
            a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=200000)
            a.evaluate("lib=>{(0,eval)(lib)}",lib)
            a.evaluate(js,dict(kind='ruta',debug=False,scale=1,sombras=True))
            report['navegador']=b.version
            report.update(a.evaluate("""()=>{const gl=game.stage.renderer.getContext();return {modelos:game.totalModelos,gpu:gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)}}"""))
            report['material']=a.evaluate("d=>ensayoJ(d)",base64.b64encode((Q/'Jardin_ensayo.glb').read_bytes()).decode('ascii'))
            for n in [5580,6000,6270,6447]:
                serie={}
                for j,label in enumerate(['AM','Suelo','Zocalo']):
                    if n==5580 and j>0:continue
                    a.evaluate('j=>variante(j)',j)
                    r=a.evaluate((D/'rayos.js').read_text(),n)
                    shot=D/(label+str(n)+'.jpg')
                    shot.write_bytes(base64.b64decode(r.pop('img')))
                    r['sha256_jpeg']=sha(shot)
                    if n not in (5580,6447):r.pop('lecturas')
                    if j>0:
                        for key in ('p','pk','camara','i'):assert r[key]==serie['AM'][key],(key,serie['AM'][key],r[key])
                    serie[label]=r
                    print(label,n,r['p'],r['sha256_jpeg'][:12],flush=True)
                report['fotogramas'][str(n)]=serie
            assert not err,err
        finally:b.close()
    (D/'Jardin.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
if __name__=='__main__':prueba(Path(sys.argv[1]).resolve())
