"""Codificar un intervalo continuo de los JPEG y del PCM de una toma ya verificada."""
from pathlib import Path
from types import SimpleNamespace
from collections import Counter
import argparse,hashlib,shutil,sys
sys.dont_write_bytecode=True
from filmar import leer,resumen_mp4,sha,guardar,limitar,HZ
import intervalo

def vincular(origen,destino):
    # Cada archivo queda inalterado. La nueva numeración siempre empieza en 0.
    try:destino.hardlink_to(origen)
    except FileExistsError:raise
    except OSError:shutil.copyfile(origen,destino)

def muestras(origen,salida,d,primero,fin):
    import numpy as np
    pista=d['audio']
    assert pista['frecuencia']==HZ and pista['canales']==2
    assert sha(origen/'Sonidos.json')==pista['registro']
    assert sha(origen/'mezcla.f32le')==pista['sha256_pcm_f32le']
    assert (origen/'mezcla.f32le').stat().st_size==pista['muestras']*8
    assert 0<=primero<fin<=pista['muestras']
    instantes=[dict(e,muestra=e['muestra']-primero) for e in leer(origen/'Sonidos.json')
               if primero<=e['muestra']<fin]
    guardar(salida/'Sonidos.json',instantes)
    energia=np.zeros(2)
    pico=0
    trozos=0
    ruta=salida/'mezcla.f32le'
    with (origen/'mezcla.f32le').open('rb') as inicial,ruta.open('xb') as resultado:
        inicial.seek(8*primero)
        for i in range(primero,fin,HZ):
            n=min(HZ,fin-i)
            datos=inicial.read(8*n)
            assert len(datos)==8*n
            resultado.write(datos)
            v=np.frombuffer(datos,dtype='<f4').reshape(n,2)
            energia+=np.einsum('ij,ij->j',v,v,dtype=np.float64)
            pico=max(pico,float(abs(v).max()))
            trozos+=1
    assert np.isfinite(energia).all() and min(energia)>0 and ruta.stat().st_size==(fin-primero)*8
    inicio=primero+pista['primera_muestra']
    assert all(e['muestra']==e['paso']*HZ//60-inicio for e in instantes)
    audio=dict(muestras=fin-primero,frecuencia=HZ,canales=2,primera_muestra=inicio,
        mezcla_desde_el_origen=pista['mezcla_desde_el_origen'],rms_por_canal=np.sqrt(energia/(fin-primero)).tolist(),
        pico=pico,trozos=trozos,sha256_pcm_f32le=sha(ruta),registro=sha(salida/'Sonidos.json'),
        eventos=dict(Counter(e['nombre'] for e in instantes)))
    guardar(salida/'Audio.json',audio)
    return audio

def extraer(op):
    origen=op.video.resolve().parent
    salida=op.destino.resolve()
    d=leer(op.video.with_suffix('.json'))
    plan=leer(op.plan)
    assert op.tramo or op.piloto,'Elegir un tramo o un piloto.'
    assert sha(op.video)==d['sha256'] and sha(op.plan)==d['plan']
    assert sha(origen/'Recorrido.json')==d['registro']
    assert d['html']==plan['html'] and d['ruta']==plan['ruta']
    assert d['cuadros']+d['primero']==d['fin_exclusivo']
    cfg=leer(origen/'Configuracion.json')
    assert all(d[k]==v for k,v in cfg.items())
    nombre,a,b=intervalo.elegir(plan,op)
    i,j=a-d['primero'],b-d['primero']
    assert 0<=i<j<=d['cuadros']
    fps=d['fps_salida']
    assert HZ%fps==0 and 60%fps==0
    assert not salida.exists() or not any(salida.iterdir())
    carpeta=salida/'Cuadros'
    carpeta.mkdir(parents=True)
    registro=salida/'Recorrido.json'
    vincular(origen/'Recorrido.json',registro)
    # La suma completa impide que una pareja alterada de JPEG y SHA local
    # pase el control si se ha sustituido desde la revisión de la toma larga.
    total,recorte=hashlib.sha256(),hashlib.sha256()
    distintos=set()
    num_bytes=0
    for k in range(d['cuadros']):
        f=origen/'Cuadros'/f'f{k:06}.jpg'
        buf=f.read_bytes()
        total.update(buf)
        if i<=k<j:
            firma=hashlib.sha256(buf)
            assert firma.hexdigest()==f.with_suffix('.sha256').read_text().strip()
            objetivo=carpeta/f'f{k-i:06}.jpg'
            vincular(f,objetivo)
            objetivo.with_suffix('.sha256').write_text(firma.hexdigest())
            distintos.add(firma.digest())
            recorte.update(buf)
            num_bytes+=len(buf)
    assert total.hexdigest()==d['sha256_jpeg_concatenados']
    u,v=i*HZ//fps,j*HZ//fps
    audio=muestras(origen,salida,d,u,v)
    fuente=dict(mp4=d['sha256'],ficha=sha(op.video.with_suffix('.json')),
        jpeg=d['sha256_jpeg_concatenados'],pcm=d['audio']['sha256_pcm_f32le'],
        cuadros_relativos=[i,j],muestras_relativas=[u,v],
        criterio='Intervalos contiguos desde el primer índice inclusive hasta el segundo excluido. Sin otra ejecución del juego. Se conservan las imágenes JPEG y las muestras PCM originales antes de codificar.')
    cfg.update(primero=a,fin_exclusivo=b,piloto=bool(op.piloto),tramo=op.tramo,extraccion=fuente)
    cfg['captura']['extraer.py']=sha(__file__)
    guardar(salida/'Configuracion.json',cfg)
    toma=SimpleNamespace(config=cfg,raiz=salida,fps=fps,cada=60//fps,primero=a,fin=b,total=b-a,
        d=leer(registro),salida=registro,audio=audio,distintos=distintos,huella=recorte,bytes=num_bytes,reanudaciones=[])
    resumen_mp4(toma,salida/(nombre+'.mp4'))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path)
    p.add_argument('video',type=Path)
    p.add_argument('destino',type=Path)
    intervalo.opciones(p)
    limitar()
    extraer(p.parse_args())
