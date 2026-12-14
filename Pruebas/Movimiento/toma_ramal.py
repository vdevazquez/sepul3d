"""Grabar una maniobra junto al muro del Trigo con eventos de Chromium.
Los cuadros son de WebGL sin HUD. No se toca el motor de movimiento.
"""
import base64,hashlib,io,json,math,sys,tempfile,time,zipfile,argparse
from pathlib import Path
from PIL import Image
BASE=Path(__file__).resolve().parent
DIR=BASE.parent/'Mision'/'Decision'
sys.path.insert(0,str(DIR))
from entrada_web import abrir,INICIO,ADAPTAR,sync_playwright,sha
DIBUJO="""pintar=>{
 const {w,stage}=game,o=stage.renderizar
 if(!pintar)stage.renderizar=()=>{}
 try{
   game.draw(1/60,true)
   const {cam,view,nodes,cord}=stage
   return {i:resultados.length,t:w.data.t,p:w.data.p,m:w.data.m,
     ojo:cam.position.toArray(),pitch:view.pitch,rumbo:view.yaw,
     v:w.speed,zoom:w.data.zoom,brazo:view.arm,ramal:w.data.s.ramal,
     elvira:nodes.elvira.visible,mula:nodes.mula.visible,cuerda:cord.filter(c=>c.visible).length,
     jpeg:pintar?stage.renderer.domElement.toDataURL('image/jpeg',.97).split(',')[1]:null}
 }finally{stage.renderizar=o}
}"""

def tomar(o):
 o.toma.mkdir(parents=True,exist_ok=True)
 html=o.juego.read_bytes()
 if zipfile.is_zipfile(o.juego):
    with zipfile.ZipFile(o.juego) as z:html=z.read('Jugar.html')
 errores=[]
 with sync_playwright() as pw,tempfile.TemporaryDirectory() as t:
    game=Path(t)/'Jugar.html'
    game.write_bytes(html)
    b,p=abrir(pw,640,432,qs='?qa=1&inicio=1&sinMSAA',game=game,previo=INICIO)
    try:
        p.set_default_timeout(180000)
        p.on('pageerror',lambda e:errores.append(str(e)))
        p.wait_for_function("document.getElementById('load').hidden && !!window.game && !!game.stage.view")
        ajustes=p.evaluate(ADAPTAR)
        assert ajustes['lienzo']==[640,432]
        p.evaluate('game.audio.enabled=false')
        archivo=DIR/'ramales.js'
        pasos=p.evaluate(archivo.read_text(encoding='utf-8'))[o.maniobra]
        info=dict(html=sha(game),guion=sha(archivo),tramo=o.maniobra,navegador=b.version,
                  hz=60,desde=o.desde,hasta=o.hasta,ajustes=ajustes,pasos=pasos)
        registro=o.toma/'Inicio.json'
        if registro.exists():assert info==json.loads(registro.read_text())
        registro.write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
        h=hashlib.sha256()
        muestras=sorted(o.toma.glob('f????.jpg'))
        assert all(m.name==f'f{i:04}.jpg' for i,m in enumerate(muestras))
        lecturas=[]
        pulsadas=[]
        tic=time.monotonic()
        anterior=None
        i=0
        for instruccion in pasos:
            n,teclas,dx,dy,rueda=(instruccion+['',0,0,0])[:5] if len(instruccion)==1 else (instruccion+[0]*3)[:5]
            actuales=['Shift' if c=='+' else c for c in teclas]
            for c in pulsadas:
                if c not in actuales:p.keyboard.up(c)
            for c in actuales:
                if c not in pulsadas:p.keyboard.down(c)
            pulsadas=actuales
            if rueda:
                p.mouse.move(380,210)
                total=p.evaluate('primeros.rueda.length')
                p.mouse.wheel(0,rueda)
                p.wait_for_function('t=>primeros.rueda.length>t',arg=total)
            if dx or dy:
                x0,y0=(640-dx)//2,(432-dy)//2
                p.mouse.move(x0,y0)
                p.mouse.down()
            for u in range(1,n+1):
                if dx or dy:
                    p.mouse.move(x0+math.floor(dx*u/n+.5),y0+math.floor(dy*u/n+.5))
                p.evaluate('rodarHasta(1)')
                i+=1
                j=i-o.desde
                pintar=j>=0 and j>=len(muestras)-4
                d=p.evaluate(DIBUJO,pintar)
                assert d['i']==i and abs(d['t']-i/60)<1e-6
                raw=d.pop('jpeg')
                d['teclas']=teclas
                d['arrastre']=dx
                d['salto']=math.dist(d['ojo'],anterior) if anterior else 0
                anterior=d['ojo']
                if j>=0:
                    f=o.toma/f'f{j:04}.jpg'
                    if pintar:
                        bloque=base64.b64decode(raw)
                        assert Image.open(io.BytesIO(bloque)).size==(640,432)
                        if f.exists():assert bloque==f.read_bytes(),('Discontinuidad',f)
                        else:
                            tmp=f.with_suffix('.tmp')
                            tmp.write_bytes(bloque)
                            tmp.replace(f)
                    bloque=f.read_bytes()
                    h.update(bloque)
                    d['sha256']=hashlib.sha256(bloque).hexdigest()
                    if not j%30:print(o.toma.name,i,d['ramal'],round(d['salto'],3),round(time.monotonic()-tic,1),flush=True)
                lecturas.append(d)
                if errores:raise ValueError(errores)
                if i>=o.hasta:break
            if dx or dy:p.mouse.up()
            if i>=o.hasta:break
        for c in pulsadas:p.keyboard.up(c)
        nav=p.evaluate('primeros')
        assert not nav['errores']
        assert all(m[-1] for grupo in ('teclas','raton','rueda') for m in nav[grupo])
        ancla=pasos[0][0]+pasos[1][0]+1
        assert lecturas[ancla-1]['ramal'] and not lecturas[ancla-2]['ramal']
        assert len(nav['rueda'])==1 and len(nav['raton'])>=45
        assert i==o.hasta
        mayor=max(lecturas[ancla-1:],key=lambda d:d['salto'])
        r=dict(inicio=info,cuadros=lecturas,hash_fotos=h.hexdigest(),pico=mayor,errores=errores,
          eventos={k:nav[k]for k in ('teclas','raton','rueda')})
        (o.toma/'Registro.json').write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n')
        print(o.toma.name,i,mayor['i'],mayor['salto'],h.hexdigest(),flush=True)
    finally:b.close()
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('juego',type=Path)
    a.add_argument('toma',type=Path)
    a.add_argument('--maniobra',default='ramalI145')
    a.add_argument('--desde',type=int,default=91)
    a.add_argument('--hasta',type=int,default=330)
    tomar(a.parse_args())
