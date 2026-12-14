"""Observación al costado del carro, sobre la imagen de juego de cada carga."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
a = Path(__file__).resolve().parent
sys.path.insert(0,str(a.parent))
from browser import abrir,sync_playwright

args = argparse.ArgumentParser(description=__doc__)
args.add_argument('juego',type=Path)
args.add_argument('destino',type=Path)
args.add_argument('--breve',action='store_true')
op = args.parse_args()
op.destino.mkdir(exist_ok=True,parents=True)
def firma(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

observar = """k=>{
 const s=game.stage,emitir=s.renderizar
 let muestra
 s.renderizar=(scene,cam,eco)=>{
    const {actor,saco,objetivos,cerrar}=s.porte.inspeccion
    const xyz=o=>o.getWorldPosition(o.position.clone())
    const raiz=xyz(actor)
    const foto=cam.clone()
    const lado=k.endsWith('_este')?1:-1
    if(k!=='Juego'){
       const detalle=k.startsWith('Rueda')
       const origen=detalle? [lado*.93,.53,-.196]:[lado*1.96,1.08,-.09]
       const frente=detalle?[0,.515,-.429]:[0,.805,-.467]
       foto.position.copy(raiz).add(raiz.clone().set(...origen))
       foto.lookAt(raiz.clone().add(raiz.clone().set(...frente)))
       foto.fov=detalle?33:51
       foto.updateProjectionMatrix()
       foto.updateMatrixWorld(true)
    }
    const punto=o=>xyz(o).toArray()
    muestra={t:s.pasoPorte,angulo:foto.fov,camara:foto.position.toArray(),hacia:foto.getWorldDirection(raiz.clone()).toArray(),
      saco:punto(saco),persona:raiz.toArray(),cierre:cerrar,
      apoyos:actor.userData.apoyos.map(punto),palmas:actor.userData.palmas.map(punto),
      error_mm:actor.userData.palmas.map((q,i)=>xyz(q).distanceTo(objetivos[i])*1000)}
    emitir(scene,foto,eco)
 }
 try{game.draw()}finally{s.renderizar=emitir}
 return muestra
}"""
datos=dict(juego=firma(op.juego),tomas=[],metodo='Juego conserva la cámara de partida. En Perfil y Rueda solo se sustituye el ojo durante el dibujo. Las posiciones se leen en ejes Three.js y metros antes de retirar la ropa. Los errores de palma miden su distancia al objetivo de agarre, que solo procede comprobar con el puño cerrado.')
with sync_playwright() as pw:
    b,p=abrir(pw,1152,648,qs='?qa=1&sinMSAA',game=str(op.juego.resolve()))
    datos['navegador']=b.version
    errores=[]
    p.on('pageerror',lambda e:errores.append(str(e)))
    p.set_default_timeout(120000)
    p.wait_for_selector('#load',state='hidden')
    for n in ([2] if op.breve else [2,1]):
        nom='cargarS'+str(n)
        archivo=a/'Maniobras'/(nom+'.json')
        original=json.loads(archivo.read_text())
        p.evaluate('d=>{game.resume(d);game.draw()}',original)
        p.keyboard.press('e')
        def elegir(texto):
            el=p.locator('#sheet button[data-n]').filter(has_text=texto)
            assert el.count()==1,p.locator('#sheet').inner_text()
            el.click()
        if p.evaluate('game.menu')=='pick':
            elegir('Corral')
        elegir('Cargar el saco de la '+('derecha' if n==2 else 'izquierda'))
        inicio=None
        for paso in ([48] if op.breve else [21,42,48,55,64,78,100]):
            p.evaluate('i=>{while(game.stage.pasoPorte+.0001<i/60) game.tick(1/60,{})}',paso)
            vistas=['Juego','Perfil_este' if n==2 else 'Perfil_oeste']
            if paso==48:
                vistas+=['Perfil_oeste' if n==2 else 'Perfil_este','Rueda_oeste','Rueda_este']
            for vista in vistas:
                q=p.evaluate(observar,vista)
                assert abs(q['t']-paso/60)<1e-5
                if inicio is None:
                    inicio=q['apoyos']
                assert max(abs(j-k) for u,v in zip(q['apoyos'],inicio) for j,k in zip(u,v))<.00001
                if q['cierre']>.99999:
                    assert max(q['error_mm'])<.01,q
                f=nom+'_'+str(paso)+'_'+vista+'.jpg'
                ruta=op.destino/f
                p.screenshot(path=ruta,quality=95)
                print(f,round(q['t'],4),flush=True)
                datos['tomas'].append(dict(**q,archivo=f,sha256=firma(ruta),vista=vista,partida=firma(archivo)))
        assert p.evaluate('game.w.data.s.sacos')==original['s']['sacos']
        p.keyboard.press('Escape')
        assert p.evaluate('game.w.data.s')==original['s']
    assert not errores,errores
    b.close()
(op.destino/'Rueda.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n')
