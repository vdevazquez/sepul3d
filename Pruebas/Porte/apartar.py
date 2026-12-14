"""Interacciones de carga y descarga ante un animal que deja poco espacio.
Chromium. Hacer sitio, cancelar con Esc, omitir con E y reanudar el guardado.
Los emplazamientos radiales se sintetizan a partir de las partidas 05 y 06.
"""
from pathlib import Path
import math,os,sys,json,hashlib,subprocess
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from browser import abrir,sync_playwright
destino=d/sys.argv[1]
destino.mkdir(exist_ok=True,parents=True)
html=Path(os.getenv('JUEGO',d.parents[1]/'PrototipoWeb'/'Jugar.html'))
def firma(r):return hashlib.sha256(r.read_bytes()).hexdigest()
escenarios=json.loads(subprocess.check_output(['node','--input-type=module','-'],input="""
import {preparar} from './reserva.mjs'
let pruebas=[[true,1,1.73,150],[false,2,1.73,270],[false,2,1.73,240]]
console.log(JSON.stringify(pruebas.map(p=>({p,c:preparar(...p)}))))
""".encode(),cwd=d))
datos={'juego':firma(html),'perfil':'1152 × 648 sin MSAA. Guardados 05 y 06 con la mula a 1,73 m del punto de acción. Acciones de teclado y clic sobre conversación. Simulación a 60 Hz en control de pruebas. Los emplazamientos iniciales son sintéticos.','pruebas':[]}
def boton(t):
    el=p.locator('#sheet button[data-n]').filter(has_text=t)
    assert el.count()==1,(t,p.locator('#sheet').inner_text())
    el.click()
def iniciar(carga,n):
    p.keyboard.press('e')
    if p.evaluate('game.menu')=='pick':boton('Corral' if carga else 'Inés')
    boton(('Cargar' if carga else 'Entregar')+' el saco de la '+('izquierda' if n==1 else 'derecha'))
    return p.evaluate("""()=>{
     const s=game.stage, o=s.porte
     if(!o)throw Error(document.getElementById('message').textContent)
     const {apartado,marcas}=o.inspeccion
     return {destino:apartado.destino,trancos:apartado.trancos,paso:s.pasoPorte,duracion:o.duracion,marcas}
    }""")
def avance(t,archivo):
    a=p.evaluate("""t=>{
      const s=game.stage
      let i=0
      while(s.porte&&s.pasoPorte+.00001<t&&i<1200){game.tick(1/60,{});i++}
      game.draw()
      const m=s.nodes.mula,estado=game.w.data
      return {t:s.pasoPorte,activa:!!s.porte,estado,guardado:game.read('auto'),inventario:document.querySelector('#inventory').textContent,
       lente:s.cam.position.toArray(),animal:[m.position.x,-m.position.z],visible:m.visible,
       actor:s.porte?.inspeccion.actor.visible??false,saco:s.porte?.inspeccion.saco.visible??false}
    }""",t)
    if archivo:
        f=destino/(archivo+'.jpg')
        p.screenshot(path=f,quality=95)
        a.update(archivo=f.name,sha256=firma(f))
    return a
def reinicio(esperado):
    p.evaluate("""()=>{
     game.close()
     const partida=game.read('auto')
     game.resume(partida);game.draw()
    }""")
    recuperada=p.evaluate('game.w.data')
    assert recuperada==esperado,(esperado,recuperada)
with sync_playwright() as pw:
 b,p=abrir(pw,1152,648,qs='?qa=1&sinMSAA',game=str(html))
 p.set_default_timeout(180000)
 errores=[];p.on('pageerror',lambda e:errores.append(str(e)))
 p.wait_for_selector('#load',state='hidden')
 datos['navegador']=b.version
 for indice,entrada in enumerate(escenarios,1):
    carga,n,radio,az=entrada['p'];c=entrada['c']
    nom=str(indice)+'_'+c['tipo']
    inicial=p.evaluate("""d=>{game.close();game.resume(d);game.save();game.draw();return game.w.data}""",c['estado'])
    prim=iniciar(carga,n)
    caso={'tipo':c['tipo'],'radio':radio,'grados':az,'original':inicial['m'],**prim,'fotos':[]}
    def mirar(t,nombre):
        a=avance(t,nom+'_'+nombre if nombre else None)
        assert a.pop('estado')==inicial and a.pop('guardado')==inicial
        assert a['activa'] and t<=a['t']+.00001<t+.017
        if t<-.02:
            assert a['visible'] and not (a['actor'] or a['saco'])
            assert 'Haciendo sitio' in a['inventario'],a
        else:assert a['actor'] and a['saco']
        caso['fotos'].append(a)
        print(nom,nombre,round(a['t'],3),a['animal'],flush=True)
    mirar(prim['paso'],'01_Comienzo')
    mirar(prim['paso']*.51,'02_Apartarse')
    p.keyboard.press('Escape')
    a=avance(0,None)
    assert not a['activa'] and a['estado']==a['guardado']==inicial
    assert math.dist(a['animal'],inicial['m'])<1e-5,a
    reinicio(inicial);caso['esc']=True
    assert iniciar(carga,n)==prim
    mirar(prim['paso']*.64,None)
    p.keyboard.press('e')
    a=avance(0,None)
    assert not a['activa'] and a['estado']==a['guardado']
    final=a['estado'];reinicio(final)
    assert math.dist(final['m'],prim['destino'])<1e-5 and final['s']['revision']==inicial['s']['revision']+1
    assert final['s']['sacos']['S'+str(n)]==('mula' if carga else 'horno')
    sin='S'+str(3-n)
    assert final['s']['sacos'][sin]==inicial['s']['sacos'][sin]
    caso['e']=True
    p.evaluate("""d=>{game.close();game.resume(d);game.save();game.draw()}""",inicial)
    assert iniciar(carga,n)==prim
    mirar(0,'03_Libre')
    mirar(.56,'04_Cincha')
    mirar(prim['marcas']['llegada']+.3,'05_Llegada')
    mirar(prim['marcas']['deja']+.19,'06_Apoyo')
    a=avance(prim['duracion']+.04,nom+'_07_Respuesta')
    assert not a.pop('activa') and a.pop('estado')==a.pop('guardado')==final
    reinicio(final)
    caso['fotos'].append(a)
    caso['fin']={'mula':final['m'],'sacos':final['s']['sacos'],'revision':final['s']['revision'],'reanudaciones':3}
    datos['pruebas'].append(caso)
    (destino/'acciones.json').write_text(json.dumps(datos,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
 assert not errores,errores
 b.close()
print('Traslados, cancelaciones y omisiones comprobadas.',len(datos['pruebas']))
