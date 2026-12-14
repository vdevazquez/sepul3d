"""Conversaciones de la fila por teclado y ratón. Verifica el cuaderno y localStorage.
En cada recarga se abre también el juego sin control de QA y se consulta el diario.
"""
from browser import abrir,sync_playwright,BASE
from pathlib import Path
import sys,json,os,hashlib

html=Path(os.getenv('JUEGO',BASE.parent/'PrototipoWeb/Jugar.html')).resolve()
voces=json.loads((BASE.parent/'PrototipoWeb'/'voces.json').read_text(encoding='utf8'))
carpeta=BASE/'Web'/'Voces'/sys.argv[1]
carpeta.mkdir(parents=True,exist_ok=True)
def guardar(n):
    p.screenshot(path=str(carpeta/(n+'.jpg')),quality=93)
def elegir(t):
    b=p.locator('#sheet button[data-n]').filter(has_text=t)
    assert b.count()==1,(t,ver())
    b.click()
def ver():
    return p.locator('#sheet').inner_text()
def abrir_partida(n):
    p.keyboard.press('h');print('Importar',n,flush=True)
    with p.expect_file_chooser() as fc:elegir('Importar JSON')
    f=next((BASE/'Mision/Partidas').glob(n+'*')) if n!='10' else BASE/'Mision'/'Jugador'/'Alba_reparada.json'
    fc.value.set_files(str(f))
    p.wait_for_function("()=>game.menu===''")
    p.evaluate("game.draw()");print('Dibujado el puesto',flush=True)
def beltran():
    p.keyboard.press('e')
    if p.evaluate("game.menu")== 'pick':elegir('Inés')
    elegir('Hablar con la gente de la fila')
    if p.evaluate("game.menu")== 'pick':elegir('Beltrán')
    assert 'Beltrán · Cantero' in ver(),ver()
def tecla(x):p.keyboard.press(x)
resultado={'html':hashlib.sha256(html.read_bytes()).hexdigest(),'metodo':'Chromium. Importación, teclado y clics en control de prueba. Comprobación del cuaderno con una recarga del juego normal por caso.','casos':[]}
with sync_playwright() as pw:
    b,p=abrir(pw,1280,720,'?qa=1&sinMSAA',str(html))
    p.set_default_timeout(90000)
    pagina=p.url;errores=[]
    p.on('pageerror',lambda e:errores.append(str(e)))
    resultado['chromium']=b.version
    for n,hornada in [('09','silencio'),('10','recuperacion'),('07','publica'),('08','privada'),('06','abierta')]:
        p.wait_for_selector('#load',state='hidden');print('abierto',p.url,flush=True)
        abrir_partida(n)
        inicial=p.evaluate('game.w.data.s')
        cantidad=p.evaluate('game.w.state.cola')
        assert cantidad==len(voces['hornadas'][hornada])
        if n=='09':
            tecla('j');print(ver()[:120],flush=True)
            p.locator('[data-ap="2"]').click()
            assert 'Escuchar a los vecinos del Trigo.' in ver()
            guardar('09_Pendiente')
            tecla('Escape')
        beltran()
        saludo,pregunta,respuesta=voces['hornadas'][hornada][0]
        assert saludo in ver() and pregunta in ver(),ver()
        if n=='09':guardar('09_Pregunta')
        tecla('1')
        assert respuesta in ver(),ver()
        guardar(n+'_Respuesta')
        estado=p.evaluate("game.read('auto')")
        fin=estado['s']
        assert fin==p.evaluate('game.w.data.s')
        assert fin['revision']==inicial['revision']+1
        assert {**inicial,'revision':fin['revision'],'historial':fin['historial']}==fin
        assert fin['historial'][:-1]==inicial['historial']
        assert fin['historial'][-1]==dict(accion='escuchar',id='fila0',dia=fin['dia'],minuto=fin['minuto'],hornada=hornada)
        tecla('Escape');beltran()
        assert respuesta in ver()
        assert p.locator('#sheet button').filter(has_text=pregunta).count()==0
        assert estado==p.evaluate("game.read('auto')")
        tecla('Escape')
        p.goto(pagina.split('?')[0]+'?sinMSAA',timeout=180000)
        p.wait_for_selector('#load',state='hidden');print('abierto',p.url,flush=True)
        assert not p.evaluate('!!window.game')
        tecla('j')
        assert respuesta in ver() and 'Escuchar a los vecinos del Trigo.' not in ver()
        p.locator('[data-ap="1"]').click()
        if n in ('10','09'):guardar(n+'_Diario')
        resultado['casos'].append(dict(partida=n,hornada=hornada,cola=cantidad,replica=respuesta,revision=fin['revision'],revision_previa=inicial['revision'],recarga=True))
        print(n,hornada,cantidad,fin['revision'],flush=True)
        if n!='06':p.goto(pagina,timeout=180000)
    assert not errores,errores
    b.close()
(carpeta/'prueba.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

