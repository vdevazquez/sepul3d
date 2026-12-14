"""Comparación bajo posiciones constantes. Se usa el tamaño interno durante
el movimiento y readPixels para incluir el trabajo pendiente del controlador.
Esta prueba es complementaria a los tiempos de presentación sin lecturas.
"""
from pathlib import Path
import math,sys,hashlib,time,statistics,platform,json,os,base64
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from browser import abrir,sync_playwright
archivo=Path(sys.argv[1])
salida=Path(sys.argv[2])
salida.mkdir(exist_ok=True,parents=True)
op=sys.argv[3] if len(sys.argv)>3 else ''
casos=[int(f)for f in sys.argv[4:]] or [17,0,1,2,7,10,16]
reporte={'sha256':hashlib.sha256(archivo.read_bytes()).hexdigest(),'opcion':op,'casos':{},'errores':[]}
def bytes_imagen(o):return np.frombuffer(base64.b64decode(o),np.uint8).reshape((547,973,4))[::-1,:,:3]
def sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
t=time.monotonic()
with sync_playwright()as pw:
 b,a=abrir(pw,973,547,'?qa=1&sinMSAA&'+op,str(archivo.resolve()))
 def esperar():a.wait_for_function('window.visita?.lista',timeout=200000)
 a.on('pageerror',lambda e:reporte['errores'].append(str(e)))
 a.on('console',lambda msg:reporte['errores'].append(msg.text[:240])if msg.type=='error'else None)
 esperar()
 reporte['arranque_s']=round(time.monotonic()-t,3)
 a.evaluate("""()=>{
    const c=document.querySelector('#view')
    const gl=c.getContext('webgl2')
    const api=visita
    window.dibujarPrueba=(movil,guardar)=>{
      if(c.width!==973||c.height!==547)throw Error('Límite del lienzo distinto')
      const t=performance.now(),stats=api.m.dibujar(movil),d=performance.now()
      const v=new Uint8Array(guardar?973*547*4:4)
      gl.readPixels(0,0,guardar?973:1,guardar?547:1,gl.RGBA,gl.UNSIGNED_BYTE,v)
      const fin=performance.now()
      let s=''
      if(guardar)for(let i=0;i<v.length;i+=8192)s+=String.fromCharCode(...v.subarray(i,i+8192))
      return {coste:[+(d-t).toFixed(2),+(fin-t).toFixed(2)],stats,png:guardar?btoa(s):null,error:gl.getError()}
    }
 }""")
 # En esta sonda se toma exactamente el mismo encuadre antes, durante y
 # después de navegar. No se pulsa ninguna tecla y no se avanza la simulación.
 for ref in casos:
    a.evaluate('r=>{visita.elegir(r);if(r>=2)visita.cambiar()}',ref)
    esperar()
    e=a.evaluate('visita.registro()')
    s=a.evaluate("""()=>{
      const frame=m=>dibujarPrueba(m,true)
      const antes=frame(false)
      const movil=frame(true)
      const pruebas=Array.from({length:6},()=>dibujarPrueba(true,false))
      const reposo=frame(false)
      return [antes,movil,reposo,pruebas]
    }""")
    antes,movil,reposo,serie=s
    A,M,B=[bytes_imagen(tr.pop('png'))for tr in s[:3]]
    for r in [antes,movil,reposo,*serie]:assert r['error']==0
    assert np.std(A)>7 and np.std(M)>7 and np.std(B)>7
    # Todos los modos tienen una sola posición de la cámara.
    assert e==a.evaluate('visita.registro()')
    p=list(zip(*(v['coste']for v in serie)))
    ms=[round(statistics.median(v),2)for v in p]
    x=abs(A.astype(np.float32)-M);z=abs(A.astype(np.float32)-B)
    for k,j in [('Parado',A),('Marcha',M)]:Image.fromarray(j).save(salida/(str(ref)+'_'+k+'.png'))
    datos=dict(antes=antes,marcha=movil,reposo=reposo,historial=serie,medianas_ms=ms,
        huellas=[sha(j) for j in [A,M,B]],error_reposo=int(z.max()),cambio_medio=float(x.mean()),p95=float(np.percentile(x,95)),pixeles_20=int((x.max(2)>20).sum()))
    print(ref,round(time.monotonic()-t,1),[v['stats']['triangles']for v in (antes,movil,reposo)],movil['stats']['calls'],ms,datos['error_reposo'],round(float(x.mean()),2),int((x.max(2)>20).sum()),flush=True)
    reporte['casos'][ref]=datos
    (salida/'Resultados.json').write_text(json.dumps(reporte,indent=2,ensure_ascii=False)+'\n')
 b.close()
assert not reporte['errores'],reporte['errores']
