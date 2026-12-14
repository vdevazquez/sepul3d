"""Primera partida en Chromium. La variante --en-vivo mide el bucle de juego.
Por defecto el reloj se controla a 60 Hz para repetir exactamente los mandos.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import sys
import time

BASE = Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parents[1]))
from browser import abrir,sync_playwright

def sha(f):
    with f.open('rb') as src:
        return hashlib.file_digest(src,'sha256').hexdigest()

def opciones():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('juego',type=Path)
    p.add_argument('salida',type=Path)
    p.add_argument('--ancho',default=1152,type=int)
    p.add_argument('--alto',default=648,type=int)
    modo=p.add_mutually_exclusive_group()
    modo.add_argument('--en-vivo',action='store_true')
    modo.add_argument('--inicio-real',action='store_true')
    p.add_argument('--ahorro',action='store_true')
    p.add_argument('--suave',action='store_true')
    p.add_argument('--detalle',action='store_true',help='Examinar el inicio del movimiento, el acercamiento al muro y la salida del encuadre.')
    p.add_argument('--vtt',type=Path)
    p.add_argument('--tramos',nargs='+',default=['espera','prisaS','topeMira','giroSuave'])
    p.add_argument('--nucleo',type=int)
    return p.parse_args()

def guardar(d,destino):
    ficha=destino/'Entrada.json'
    temporal=ficha.with_suffix('.parcial')
    temporal.write_text(json.dumps(d,ensure_ascii=False,allow_nan=False,indent=1)+'\n',encoding='utf-8')
    temporal.replace(ficha)

INICIO = """
(()=>{
window.primeros={titulo:[],pantallas:[],teclas:[],pulsos:[],rueda:[],raton:[],cuadros:[],errores:[]}
const captura=window.primeros
const ahora=()=>+performance.now().toFixed(2)
let visor=''
const vigilar=()=>{
 const carga=document.getElementById('load')
 if(!carga)return
 const texto=carga.hidden?'JUEGO VISIBLE':carga.textContent
 if(texto===visor)return
 captura.pantallas.push([ahora(),texto])
 visor=texto
}
new MutationObserver(vigilar).observe(document,{characterData:true,childList:true,subtree:true,attributes:true,attributeFilter:['hidden']})
for(const tipo of ['keydown','keyup'])addEventListener(tipo,e=>{
 captura.teclas.push([ahora(),tipo,e.code,e.isTrusted])
 if(window.game){
  const w=game.w
  captura.pulsos.push([e.code,tipo,w.data.t,...w.data.p,w.speed])
 }
},true)
addEventListener('wheel',e=>captura.rueda.push([ahora(),e.deltaY,e.deltaMode,e.isTrusted]),true)
for(const tipo of ['pointerdown','pointermove','pointerup'])addEventListener(tipo,e=>{
 if(tipo==='pointermove'&&!e.buttons)return
 captura.raton.push([ahora(),tipo,e.movementX,e.movementY,e.isTrusted])
},true)
addEventListener('error',e=>captura.errores.push([ahora(),e.message]))
if(!location.search){
 let anterior=''
 const medir=t=>{
  const intro=document.getElementById('intro')
  const mensaje=document.getElementById('prompt')
  const carga=document.getElementById('load')
  if(intro&&carga?.hidden&&mensaje){
   const style=getComputedStyle(intro)
   const opacidad=+Number(style.opacity).toFixed(3)
   const q=[intro.hidden,opacidad,intro.style.opacity,mensaje.hidden,mensaje.innerText]
   const firma=JSON.stringify(q)
   if(firma!==anterior||captura.titulo.length<240){
    captura.titulo.push([ahora(),+t.toFixed(2),...q])
    anterior=firma
   }
  }
  requestAnimationFrame(medir)
 }
 requestAnimationFrame(medir)
}
if(location.search.includes('live')){
 const medir=t=>{
  const g=window.game
  if(g?.stage?.view){
   const w=g.w,d=w.data,v=g.stage.view
   captura.cuadros.push([ahora(),+t.toFixed(2),+d.t.toFixed(5),...d.p,w.speed,d.yaw,d.pitch,v.arm,v.shoulder])
  }
  requestAnimationFrame(medir)
 }
 requestAnimationFrame(medir)
}
})()
"""
ADAPTAR = """()=>{
 const g=game
 const paso=1/60
 window.datosInicio=structuredClone(g.w.data)
 window.reiniciarEnsayo=()=>{
   g.resume(structuredClone(datosInicio))
   g.w.camera(paso,g.opt.eye,g.opt.gentle)
   g.stage.pisadas.soltar()
   window.resultados=[]
 }
 window.resultados=[]
 window.guardarCuadro=()=>{
   const w=g.w,d=w.data,v=g.stage.view,o=g.stage.nodes.elvira
   const visibilidad=id=>{
    const a=document.getElementById(id),z=getComputedStyle(a)
    const b=a.getBoundingClientRect()
    const leer=n=>{
      const rango=document.createRange()
      rango.selectNodeContents(n)
      const rect=rango.getBoundingClientRect()
      return {texto:n.textContent,limites:[rect.left,rect.top,rect.right,rect.bottom].map(Math.round)}
    }
    return {visible:!a.hidden&&z.display!=='none'&&z.visibility!=='hidden',
      limites:[b.left,b.top,b.right,b.bottom].map(Math.round),texto:a.innerText,opacidad:z.opacity,destino:a.style.opacity,
      lineas:id==='intro'&&!a.hidden?[...a.children].map(leer):[]}
   }
   const elvira=()=>{
     if(!o.visible)return null
     const P=o.position.clone()
     const proyecto=y=>{
       P.copy(o.position)
       P.y+=y
       P.project(g.stage.cam)
       return [Math.round((1+P.x)*innerWidth/2),Math.round((1-P.y)*innerHeight/2)]
     }
     return {cabeza:proyecto(1.63),pie:proyecto(0)}
   }
   return {t:d.t,p:d.p,m:d.m,ramal:d.s.ramal,cerca:w.nearby(),a:d.a,velocidad:w.speed,
     yaw:d.yaw,pitch:d.pitch,zoom:d.zoom,vista:v,visible:o.visible,elvira:elvira(),
     menu:g.menu,rotulos:Object.fromEntries(['intro','hint','prompt','message','where','period'].map(id=>[id,visibilidad(id)]))}
 }
 window.rodarHasta=(n)=>{
  const w=g.w,d=w.data
  for(let i=0;i<n;i++){
   const u=g.input(paso)
   g.tick(paso,u)
   w.camera(paso,g.opt.eye,g.opt.gentle)
   const v=w.camera(0,g.opt.eye,g.opt.gentle)
   resultados.push([Math.round(60*d.t),d.p[0],d.p[1],w.speed,d.a,d.yaw,d.pitch,d.zoom,
    v.position[0],v.position[1],v.z,v.arm,v.shoulder,v.yaw,v.pitch,u.x,u.y,!!u.run,u.look,v.presencia??(v.shoulder?0:1)])
  }
 }
 window.presentar=()=>{
  const st=g.stage,render=st.renderizar,e=st.nodes.elvira
  let modelo
  st.renderizar=function(...args){
    const resultado=render.apply(this,args)
    let materiales=0,trama=0
    e.traverseVisible(o=>{
      if(!o.isMesh)return
      const lista=Array.isArray(o.material)?o.material:[o.material]
      for(const m of lista){materiales++;trama+=+!!m.userData.pasoHombro}
    })
    const parte=id=>{
      const o=e.getObjectByName(id)
      if(!e.visible||!o)return null
      const pos=o.position.clone().setFromMatrixPosition(o.matrixWorld)
      const pixel=pos.clone().project(st.cam)
      return [Math.round((pixel.x+1)*innerWidth/2),Math.round((1-pixel.y)*innerHeight/2)]
    }
    modelo={materiales,trama,cabeza:parte('Cabeza y tocado'),tronco:parte('Jubón, manto y cinto'),
      sombra:st.shadows?.elvira?.visible}
    if(window.medirLente)modelo.lente=medirLente(st.cam,e)
    return resultado
  }
  try{
   g.draw(paso,true)
   g.hud(true)
   return {...guardarCuadro(),modelo}
  }finally{st.renderizar=render}
 }
 const gl=g.stage.renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
 return {figuras:g.totalModelos,ajustes:g.opt,motor:gl.getParameter(info?.UNMASKED_RENDERER_WEBGL??gl.RENDERER),
  lienzo:[gl.drawingBufferWidth,gl.drawingBufferHeight],antialias:gl.getContextAttributes().antialias}
}"""

FOTOS={
    'espera':[0,49,185,247,404,479,550,900],
    'prisaS':[0,82,140,141,165,169,172,239,368,377,378,379,386,403],
    'carrera':[0,20,49,85,110,144,168,180,210],
    'paredS':[303,306,307,340,668,669,690],
    'topeMira':[0,105,124,125,144,204,234,235,257],
    'paredMira':[140,141,168,174,194,241,254,302,314,322,323,350],
    'giroSuave':[0,30,60,120,180,220,237,254,274,292,310,333,347,385],
    'ruedaFina':[1,40,41,60,61,81],
    'trigo':[0,369,389,459,510,612,915,1002,1025,1074,1158,1278],
    'deriva':[0,119,240,348,446,505,513,514,518,520,521,526,533,604,608,662],
    'inversa':[0,90,109,118,127,137,150,180,210],
    'recorrer':[480,600,1055,1510,2140,2886,3017,3018,3077,3078,3256],
}
CAMPOS=['paso','este','norte','v','a','yaw','pitch','zoom','camEste','camNorte','camZ','brazo','hombro','camYaw','camPitch','x','y','correr','mirar','presencia']
DETALLE={
    'prisaS':[1,2,5,8,11,12,13,16,24,160,163,167,171,175,180,359,365,373,382],
    'paredMira':[175,179,180,185,188,198,217,243,247,250,257,260,264,271,280,294],
    'carrera':[33,45,47,48,50,51,54,79,91,97,100,101,102,107,119,132,142,143,145,146],
    'giroSuave':[166,167,171,175,179,181,182,188,198,215,236,245,255,262,273,285,311,321,344,351],
    'deriva':[465,469,470,471,472,474,477,481,490],
    'recorrer':[3021,3025,3031,3090,3100,3101,3102,4344,4345,4346],
    'quinaI144g88':[150,151,154,159,160,161,162,163,164,166,171,180],
    'giroI80':[151,158,159,160,167,170,173,176,179,182,188],
    'giroI240':[194,196,197,198,199,200,201,202,203,204,205,206,211],
    'giroD240':[209,212,213,214,215,216,217,218,219,220,221,222,224,230,252,257,258,259,265],
    'hombroD169':[390,391,392,393,394,395,396,397,398,399,400,401,404,411,
                  418,421,422,423,424,425,426,427,428,429,430,431,433,436],
}

def foto(a,d,destino,nombre,en_vivo=False):
    estado=a.evaluate('guardarCuadro()' if en_vivo else 'presentar()')
    marca=time.monotonic()
    f=destino/(nombre+'.jpg')
    a.screenshot(path=f,quality=95,timeout=140000)
    estado.update(archivo=f.name,sha=sha(f),duracion_captura_s=round(time.monotonic()-marca,3))
    if nombre in ('prisaS_0169','paredMira_0194','paredMira_0241','deriva_0521','deriva_0604'):
        a.screenshot(path=f.with_suffix('.png'),timeout=140000)
    d['fotos'].append(estado)
    print(nombre,round(estado['t'],3),round(estado['vista']['arm'],2),estado['visible'],
          estado['rotulos']['hint']['texto'],flush=True)
    guardar(d,destino)

def maniobra(a,d,destino,codigo,tramo,reiniciar):
    if reiniciar:
        a.evaluate('reiniciarEnsayo()')
    pulsadas=[]
    marcas=set(FOTOS.get(codigo,[0]))
    if d.get('detalle'):marcas.update(DETALLE.get(codigo,[]))
    if d.get('detalle') and not reiniciar:marcas.update([0,1,2,5,8,11,12,13,16,24])
    if d.get('detalle') and codigo.startswith('hombro'):
        t=tramo[0][0]
        marcas.update(t+j for j in (0,60,95,156,204,206,208,209,210,211,212,213,214,215,216,221,240,300))
    if d.get('detalle') and codigo.startswith(('quina','giroI','giroD')):
        marcas.update(sum(u[0] for u in tramo[:i]) for i in range(1,len(tramo)))
    if d.get('detalle') and codigo.startswith(('M','C')):
        n=sum(u[0] for u in tramo[:-2])
        if 'frente' in codigo:n-=1
        marcas.update(n+i for i in (0,1,5,8,16,24,36,45,60))
    if d.get('detalle') and codigo.startswith('roce'):
        marcas.update([198,240,288,348,349,360,390,420,444,480])
    if d.get('detalle') and codigo.startswith('ramal'):
        t=tramo[0][0]
        marcas.update(t+j for j in (0,12,13,22,23,24,25,29,30,31,32,58,150,250,300,325,380,465,507,508))
    marcas.add(sum(r[0] for r in tramo))
    def mostrar(i):
        if i in marcas:
            foto(a,d,destino,f'{codigo}_{i:04d}')
    k=0
    mostrar(k)
    for instruccion in tramo:
        n,teclas,dx,dy,rueda=(instruccion+['',0,0,0])[:5] if len(instruccion)==1 else (instruccion+[0]*3)[:5]
        actuales=['Shift' if c=='+' else c for c in teclas]
        for c in pulsadas:
            if c not in actuales:a.keyboard.up(c)
        for c in actuales:
            if c not in pulsadas:a.keyboard.down(c)
        pulsadas=actuales
        if rueda:
            a.mouse.move(380,210)
            total=a.evaluate('primeros.rueda.length')
            a.mouse.wheel(0,rueda)
            a.wait_for_function('t=>primeros.rueda.length>t',arg=total,timeout=30000)
        if dx or dy:
            # La distancia recorrida es la del guion, con un movimiento por paso
            # cuando la prueba incluye arrastre. El navegador recibe eventos nativos.
            ancho,alto=a.viewport_size['width'],a.viewport_size['height']
            x0,y0=(ancho-dx)//2,(alto-dy)//2
            assert 0<min(x0,y0,x0+dx,y0+dy) and max(x0,x0+dx)<ancho and max(y0,y0+dy)<alto
            a.mouse.move(x0,y0)
            a.mouse.down()
            for u in range(1,n+1):
                a.mouse.move(x0+math.floor(dx*u/n+.5),y0+math.floor(dy*u/n+.5))
                a.evaluate('rodarHasta(1)')
                k+=1
                mostrar(k)
            a.mouse.up()
        else:
            topes=sorted(set([q for q in marcas if k<q<k+n]+[k+n]))
            for limite in topes:
                a.evaluate('rodarHasta('+str(limite-k)+')')
                k=limite
                mostrar(k)
    for c in pulsadas:a.keyboard.up(c)
    serie=a.evaluate('resultados')
    assert len(serie)==k and [q[0] for q in serie]==list(range(1,k+1))
    capturas=[q for q in d['fotos'] if q['archivo'].startswith(codigo+'_')]
    for x in capturas:
        i=round(x['t']*60)
        if i:
            assert math.dist(x['p'],serie[i-1][1:3])<1e-6
            assert x['vista']['shoulder']==serie[i-1][12]
    datos=dict(codigo=codigo,campos=CAMPOS,guion=tramo,serie=serie)
    nombre=destino/(codigo+'.json')
    nombre.write_text(json.dumps(datos,separators=(',',':')))
    picos=[]
    for i,(u,v) in enumerate(zip(serie,serie[1:]),2):
        picos.append(dict(paso=i,desplazamiento=math.dist(u[8:11],v[8:11]),vertical=math.degrees(v[14]-u[14]),
                          giro=math.degrees(v[13]-u[13]),cambio=u[12]!=v[12]))
    d['tramos'][codigo]=dict(pasos=k,sha=sha(nombre),final=serie[-1],cambios=[q for q in picos if q['cambio']],
                             salto=max(picos,key=lambda q:q['desplazamiento']),inclinacion=max(picos,key=lambda q:abs(q['vertical'])))
    guardar(d,destino)

def libre(a,d,destino):
    # No se sustituye el reloj ni se fuerzan dibujos. No se toman capturas
    # durante los mandos que se usan para medir respuesta en esta máquina.
    a.wait_for_function('primeros.cuadros.length>=3')
    # Observar también los pasos que ejecutan una tecla ya soltada. Con una
    # presentación lenta pueden caer entre dos eventos de dibujo del navegador.
    a.evaluate("""()=>{
        const w=game.w,original=w.step,filas=primeros.lecturas=[]
        w.step=function(...args){
            const marca=performance.now(),u=args[1]??{}
            const [x,y]=this.data.p
            const salida=original.apply(this,args)
            filas.push([+marca.toFixed(2),+this.data.t.toFixed(5),u.x??0,u.y??0,
              +Math.hypot(this.data.p[0]-x,this.data.p[1]-y).toFixed(6),+this.speed.toFixed(5)])
            return salida
        }
        window.terminarLectura=()=>{w.step=original}
    }""")
    def pasar(segundos):
        objetivo=a.evaluate('game.w.data.t')+segundos
        a.wait_for_function('u=>game.w.data.t>=u',arg=objetivo)
    a.mouse.move(380,210)
    a.keyboard.down('w')
    pasar(1.8)
    a.mouse.down()
    a.mouse.move(570,244,steps=6)
    a.mouse.up()
    pasar(1)
    a.keyboard.up('w')
    pasar(0.9)
    a.keyboard.down('d')
    pasar(0.8)
    a.keyboard.up('d')
    pasar(0.7)
    for tecla in ('a','d','s'):
        a.keyboard.press(tecla,delay=90)
        pasar(.6)
    a.evaluate('terminarLectura()')
    foto(a,d,destino,'Libre',True)

def webvtt(a,archivo):
    texto=archivo.read_text()
    return a.evaluate("""async texto=>{
     const v=document.createElement('video'),t=document.createElement('track')
     t.kind='subtitles';t.srclang='es'
     const url=URL.createObjectURL(new Blob([texto],{type:'text/vtt'}))
     const p=new Promise((ok,err)=>{t.onload=ok;t.onerror=()=>err(new Error('WebVTT'));setTimeout(()=>err(new Error('No se cargó a tiempo')),8000)})
     t.src=url;v.append(t);document.body.append(v)
     t.track.mode='hidden'
     try{
      await p
      const cues=Array.from(t.track.cues,c=>[c.startTime,c.endTime,c.text,c.line,c.position,c.size])
      return {total:cues.length,primero:cues[0],ultimo:cues.at(-1),continuo:cues.every((c,i)=>!i||c[0]>=cues[i-1][1])}
     }finally{v.remove();URL.revokeObjectURL(url)}
    }""",texto)

def portada(a,d,destino):
    # La URL sin parámetros se abre con perfil limpio. El reloj avanza solo
    # a través del bucle de juego. El script lee el DOM y el autoguardado.
    a.wait_for_function("document.getElementById('load').hidden")
    d['aparicion']=a.evaluate("performance.now()")
    d['pagina']=a.evaluate("""()=>{
      const datos={}
      for(const id of ['intro','hint','period','where','status','tech','tools','compass']){
       const o=document.getElementById(id)
       if(!o)continue
       const r=o.getBoundingClientRect()
       datos[id]={rect:[r.left,r.top,r.right,r.bottom],texto:o.innerText}
      }
      return {datos,URL:location.search,qa:!!window.game}
    }""")
    assert not d['pagina']['qa'] and d['pagina']['URL']==''
    a.screenshot(path=destino/'Portada.jpg',quality=95)
    a.wait_for_function("document.getElementById('intro').hidden",timeout=120000)
    d['retirada']=a.evaluate("performance.now()")
    a.screenshot(path=destino/'Sin_titulo.jpg',quality=95)
    a.wait_for_function("!!localStorage.getItem('sepulveda.v2.auto')",timeout=120000)
    d['primeraCopia']=a.evaluate("""()=>{
     const d=JSON.parse(localStorage.getItem('sepulveda.v2.auto'))
     return {t:d.t,p:d.p,m:d.m,plano:d.plano,ramal:d.s.ramal,minuto:d.s.minuto}
    }""")
    d['fotos']=[dict(archivo=f.name,sha=sha(f)) for f in (destino/'Portada.jpg',destino/'Sin_titulo.jpg')]
    d['navegacion']=a.evaluate('primeros')
    assert not d['navegacion']['errores'] and not d['errores']
    print('Arranque',d['pagina']['datos']['intro'],d['primeraCopia'],flush=True)

def main():
    o=opciones()
    if o.nucleo is not None:os.sched_setaffinity(0,{o.nucleo})
    os.environ.setdefault('MESA','1')
    os.environ['LP_NUM_THREADS']='1'
    os.environ['OMP_NUM_THREADS']='1'
    o.salida.mkdir(parents=True,exist_ok=False)
    if o.inicio_real and (o.ahorro or o.suave):
        raise ValueError('La portada se comprueba con los ajustes de una primera partida.')
    qs='?qa=1&inicio=1'+('&live' if o.en_vivo else '')+('&ahorro' if o.ahorro else '')
    if o.inicio_real:qs=''
    d=dict(inicio='Partida nueva',html=sha(o.juego),ancho=o.ancho,alto=o.alto,qs=qs,script=sha(Path(__file__)),
           tramos={},fotos=[],errores=[],en_vivo=o.en_vivo,camara_suave=o.suave,inicio_real=o.inicio_real,detalle=o.detalle)
    if hasattr(os,'sched_getaffinity'):d['cpu']=sorted(os.sched_getaffinity(0))
    d['hilos_mesa']=os.environ['LP_NUM_THREADS']
    with sync_playwright() as pw:
        t=time.monotonic()
        b,a=abrir(pw,o.ancho,o.alto,qs=qs,game=o.juego.resolve(),previo=INICIO)
        try:
            a.on('pageerror',lambda e:d['errores'].append(str(e)))
            a.set_default_timeout(120000)
            d['navegador']=b.version
            if o.inicio_real:
                portada(a,d,o.salida)
                d['terminado']=True
                return
            a.wait_for_function("document.getElementById('load').hidden && !!window.game && !!game.stage.view")
            d['inicio_s']=round(time.monotonic()-t,3)
            d.update(a.evaluate(ADAPTAR))
            if o.suave:a.evaluate('game.opt.gentle=true')
            if o.detalle and not o.en_vivo:
                lente=BASE/'lente.js'
                a.evaluate('()=>{window.medirLente=('+lente.read_text()+'\n)}')
                d['lente']=sha(lente)
            if o.en_vivo:
                libre(a,d,o.salida)
            else:
                tramos=a.evaluate((BASE/'entrada.js').read_text())
                d['guion']=sha(BASE/'entrada.js')
                for lista in ('giros','vueltas','roces','ramales'):
                    if all(codigo in tramos for codigo in o.tramos):break
                    archivo=BASE/(lista+'.js')
                    tramos.update(a.evaluate(archivo.read_text()))
                    d[lista]=sha(archivo)
                for i,codigo in enumerate(o.tramos):
                    maniobra(a,d,o.salida,codigo,tramos[codigo],i>0)
            d['navegacion']=a.evaluate('primeros')
            if o.vtt:
                try:d['subtitulos']=webvtt(a,o.vtt)
                except Exception as exc:d['error_subtitulos']=str(exc)

            assert not d['errores'] and not d['navegacion']['errores']
            assert all(q[-1] for grupo in ('teclas','raton','rueda') for q in d['navegacion'][grupo])
            d['terminado']=True
        finally:
            d['total_s']=round(time.monotonic()-t,3)
            try:guardar(d,o.salida)
            finally:b.close()

if __name__=='__main__':main()
