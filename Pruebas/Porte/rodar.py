"""Examinar el porte con la cámara de juego, un lateral independiente y una vista cenital."""
from pathlib import Path
import os,sys,json,hashlib
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent))
from browser import abrir,sync_playwright
destino=d/sys.argv[1];destino.mkdir(exist_ok=True,parents=True)
html=Path(os.getenv('JUEGO',d.parents[1]/'PrototipoWeb'/'Jugar.html'))
def firma(r):return hashlib.sha256(r.read_bytes()).hexdigest()
datos={'juego':firma(html),'modo':'Controles de juego a 60 Hz. Vista lateral y cenital de inspección con posiciones fijas de observador. Sin cambiar personajes.','tomas':[]}
with sync_playwright() as pw:
 b,p=abrir(pw,1152,648,qs='?qa=1&sinMSAA',game=str(html))
 p.set_default_timeout(120000)
 errores=[];p.on('pageerror',lambda e:errores.append(str(e)))
 p.wait_for_selector('#load',state='hidden')
 datos['navegador']=b.version
 for n in [2,1]:
    nombre='descargarS'+str(n)
    a=d/'Maniobras'/(nombre+'.json')
    original=json.loads(a.read_text())
    p.evaluate("""d=>{game.resume(d);game.draw()}""",original)
    p.keyboard.press('e')
    def boton(t):
        el=p.locator('#sheet button[data-n]').filter(has_text=t)
        assert el.count()==1,p.locator('#sheet').inner_text()
        el.click()
    if p.evaluate('game.menu')=='pick':boton('Inés')
    boton('Entregar el saco de la '+('izquierda' if n==1 else 'derecha'))
    duracion=p.evaluate('game.stage.porte.duracion')
    for t in [.55,2.5,3.6,3.8,4.6,5.3,6.6,7.2]:
        p.evaluate("""t=>{
         const s=game.stage
         while(s.pasoPorte+.0001<t)game.tick(1/60,{})
         game.draw()
        }""",t)
        lect=p.evaluate("""()=>{
         const s=game.stage
         const {saco,actor,cesion}=s.porte.inspeccion
         return {t:s.pasoPorte,camara:s.cam.position.toArray(),elvira:actor.position.toArray(),saco:saco.position.toArray(),cliente:s.nodes.fila0.position.toArray(),cesion:cesion?.avance(s.pasoPorte)??0}
        }""")
        assert abs(lect['t']-t)<.0001
        f=nombre+'_'+format(t,'05.2f').replace('.','_')
        p.screenshot(path=destino/(f+'.jpg'),quality=94)
        print(f,round(lect['cesion'],3),flush=True)
        lect.update(nombre=f,partida=firma(a),duracion=duracion)
        datos['tomas'].append(lect)
        if n==2 and t in (3.6,3.8,4.6):
            for k in ['Lateral','Planta']:
                p.evaluate("""k=>{
                 const s=game.stage,{cam,scene}=s
                 if(k==='Planta'){
                  cam.up.set(0,0,-1);cam.position.set(26,83.4,37.37)
                 }else{
                  cam.up.set(0,1,0);cam.position.set(25.4,79.60,40.48)
                 }
                 cam.lookAt(26,78.38,37.3);cam.updateMatrixWorld(true)
                 s.renderizar(scene,cam,false)
                 cam.up.set(0,1,0)
                }""",k)
                p.screenshot(path=destino/(f+'_'+k+'.jpg'),quality=94)
    assert p.evaluate('game.w.data.s.sacos')==original['s']['sacos']
    p.keyboard.press('Escape')
    assert p.evaluate('game.w.data.s')==original['s']
 assert not errores,errores
 b.close()
(destino/'medidas.json').write_text(json.dumps(datos,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
