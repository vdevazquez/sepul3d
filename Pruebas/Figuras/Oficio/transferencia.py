"""Traslado en el HTML íntegro y con la interfaz de la misión. Usa una copia efímera."""
import base64,hashlib,json,os,sys,shutil,tempfile,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[1]))
from browser import abrir
destino=Path(os.environ.get('DESTINO',d/'Calle'))
destino.mkdir(parents=True,exist_ok=True)
casos=sys.argv[1:] or ['cargarS1','cargarS2','descargarS1','descargarS2']
with tempfile.TemporaryDirectory() as carpeta,sync_playwright() as pw:
    ruta=Path(carpeta)/'Juego.html'
    if 'JUEGO' in os.environ:shutil.copyfile(Path(os.environ['JUEGO']),ruta)
    elif (d.parents[2]/'PrototipoWeb/Jugar.html').exists():shutil.copyfile(d.parents[2]/'PrototipoWeb/Jugar.html',ruta)
    else:
        with zipfile.ZipFile(d.parents[2]/'Jugar/Sepulveda.zip') as paquete:
            fuente=next(s for s in paquete.namelist()if s.endswith('Jugar.html'))
            ruta.write_bytes(paquete.read(fuente))
    huella=hashlib.sha256(ruta.read_bytes()).hexdigest()
    b,p=abrir(pw,width=1280,height=720,game=ruta)
    p.set_default_timeout(120000)
    err=[]
    p.on('pageerror',lambda e:err.append(str(e)))
    p.on('console',lambda a:err.append(a.text)if a.type=='error'else None)
    p.wait_for_function('()=>!!window.game')
    gpu=p.evaluate("""()=>{const gl=game.stage.renderer.getContext(),e=gl.getExtension('WEBGL_debug_renderer_info');
        return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)}""")
    print('Chromium',b.version,gpu,flush=True)
    registro={'sha256Html':huella,'chromium':b.version,'motorGrafico':gpu,'vista':[1280,720],'casos':{},'errores':err}
    for caso in casos:
        carga=caso.startswith('cargar')
        origen='05' if carga else '06'
        copia=json.loads(next((d.parents[1]/'Mision'/'Partidas').glob(origen+'*json')).read_text())
        n=int(caso[-1])
        copia['s']['sacos']['S'+str(n)]='corral' if carga else 'mula'
        copia['s']['sacos']['S'+str(3-n)]=('corral' if n==1 else 'mula') if carga else ('mula' if n==1 else 'horno')
        p.evaluate('s=>{game.close();game.resume(s);game.draw()}',copia)
        assert p.evaluate('game.w.data.s.sacos')==copia['s']['sacos']
        p.keyboard.press('e')
        if p.evaluate('game.menu')=='pick':
            p.locator('#sheet button').filter(has_text='Corral' if carga else 'Inés').first.click()
        opcion=('Cargar' if carga else 'Entregar')+' el saco de la '+('izquierda' if n==1 else 'derecha')
        p.locator('#sheet button').filter(has_text=opcion).first.click(timeout=20000)
        p.wait_for_function('()=>!!game.stage.porte')
        ms=p.evaluate('({...game.stage.porte.inspeccion.marcas,duracion:game.stage.porte.duracion})')
        fases={'toma':ms['toma'],'eleva':ms['toma']+.405,'camina':(ms['llegada']+ms['salida'])*.5,'deja':ms['deja'],'retira':ms['deja']+.6}
        datos={'partida':origen,'accion':opcion,'antes':copia['s']['sacos'],'minuto':copia['s']['minuto'],'duracion':ms['duracion'],'fases':{}}
        registro['casos'][caso]=datos
        for nombre,t in fases.items():
            r=p.evaluate("""t=>{
                const st=game.stage;
                while(st.pasoPorte+1/60<t)game.tick(1/60,{});
                if(t>st.pasoPorte)game.tick(t-st.pasoPorte,{});
                const a=performance.now();
                game.draw(1/60);
                const gl=st.renderer.getContext();
                gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
                const ms=performance.now()-a,{triangles,calls}=st.renderer.info.render;
                return {img:st.renderer.domElement.toDataURL('image/jpeg',.955),t:st.pasoPorte,
                    ms:+ms.toFixed(2),triangulos:triangles,llamadas:calls,sacos:game.w.data.s.sacos}
            }""",t)
            assert abs(t-r['t'])<1e-6 and r.pop('sacos')==copia['s']['sacos']
            (destino/(caso+'_'+nombre+'.jpg')).write_bytes(base64.b64decode(r.pop('img').split(',')[1]))
            datos['fases'][nombre]=r
        p.keyboard.press('e')
        assert not p.evaluate('!!game.stage.porte')
        despues=p.evaluate('game.w.data.s.sacos')
        datos['despues']=despues
        assert despues['S'+str(n)]==('mula'if carga else'horno')
        assert despues['S'+str(3-n)]==copia['s']['sacos']['S'+str(3-n)]
        assert p.evaluate("game.read('auto').s.sacos")==despues
        print(caso,opcion,'→',despues,'ms',[x['ms']for x in datos['fases'].values()],flush=True)
    assert not err,err
    (destino/'capturas.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
    b.close()
