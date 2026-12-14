"""Ensayo sin red en WebGL2 con los cuatro posibles amaneceres."""
import json, os, sys, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from browser import abrir,sync_playwright
base=Path(__file__).resolve().parent
pruebas=base.parents[1]
mision=pruebas/'Mision'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def guardar(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def prueba(pw,juego,letra):
    juego=Path(juego).resolve()
    resultado=base/('Calle'+letra)
    resultado.mkdir(exist_ok=True)
    control=(base/'calle.js').read_text()
    navegador,p=abrir(pw,1280,720,game=str(juego))
    errores=[]
    resumen={'origen':juego.name,'sha':sha(juego),'anchura':1280,'altura':720,'muestras':{},'errores':errores}
    try:
        p.set_default_timeout(480000)
        p.on('pageerror',lambda e:errores.append(str(e)))
        p.wait_for_function('()=>window.game?.stage.scene.children.filter(o=>o.name.startsWith("Estudio")).length===window.game?.totalModelos')
        resumen['modelos']=p.evaluate('game.totalModelos')
        archivos=[*sorted((mision/'Partidas').glob('0[789]_*.json')),mision/'Jugador'/'Alba_reparada.json']
        assert len(archivos)==4
        for numero,path in enumerate(archivos,7):
            id=('%02d'%numero)
            if os.environ.get('SOLO9') and numero!=9:continue
            datos=json.loads(path.read_text())
            p.keyboard.press('h')
            with p.expect_file_chooser(timeout=30000) as elegir:
                p.locator('#sheet button').filter(has_text='Importar JSON').click()
            elegir.value.set_files(str(path))
            p.wait_for_function('()=>!game.menu',timeout=30000)
            p.evaluate('game.draw();document.getElementById("message").hidden=true')
            estado=p.evaluate('game.w.data')
            assert {**datos,'plano':estado['plano']}==estado,(numero,datos['plano'],estado['plano'])
            def cuadro(nombre):
                info=p.evaluate(control)
                assert info['pan']==info['panes'],info
                assert len(info['raiz'])==info['cola'],info
                assert 'ines' in info['alcance'],info
                assert [i['id'] for i in info['raiz']]==list(range(info['cola']))
                for r in info['raiz']:assert r['origen']==[r['p'][0],-r['p'][2]],r
                salida=resultado/(nombre+'.jpg')
                p.screenshot(path=str(salida),quality=94,animations='disabled')
                info['archivo']=path.name
                info['copia']=sha(path)
                info['captura']=sha(salida)
                resumen['muestras'][nombre]=info
                print(letra,nombre,'fila',info['cola'],'pan',info['pan'],'llamadas',info['calls'],'triángulos',info['triangles'])
            cuadro(id)
            p.keyboard.press('e')
            if p.evaluate('game.menu')=='pick':
                p.locator('#sheet button').filter(has_text='Inés').first.click()
            assert p.evaluate('game.menu')=='talk'
            ficha=p.locator('#sheet').inner_text()
            info=resumen['muestras'][id]
            assert 'Inés' in ficha and str(info['pan'])+' hogazas' in ficha and str(info['cola'])+' en la fila' in ficha,ficha
            info['conversacion']=True
            p.keyboard.press('Escape')
            if numero==9:
                restablecer='''([d,eye,gentle,n])=>{
                    game.opt.eye=eye;game.opt.gentle=gentle;game.resume(d)
                    for(let i=0;i<n;i++){game.tick(1/60,{});game.w.camera(1/60,eye,gentle)}
                    game.draw(1/60,!!n);document.getElementById("message").hidden=true
                }'''
                for nombre,eye,gentle,n in [('primera',True,False,0),('suave',False,True,0),('mirada',False,False,317)]:
                    p.evaluate(restablecer,[datos,eye,gentle,n])
                    cuadro(id+'_'+nombre)
                p.evaluate(restablecer,[datos,False,False,0])
                actual=p.evaluate(control)
                for k in ['p','m','t','cola','pan','panes','raiz','camara']:
                    assert actual[k]==info[k],(k,actual[k],info[k])
                info['recarga']=True
        assert len(errores)==0,errores
    finally:
        navegador.close()
        guardar(resultado/'Calle.json',resumen)
with sync_playwright() as pw:
    prueba(pw,sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'Actual')
