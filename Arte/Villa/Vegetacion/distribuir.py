"""Una única tabla de grupos, en metros. Se recupera en Blender y Three.
Primero E,N,Z de la cima relativa a 900 m en enteros con signo a 1/32 m,
después dos radios horizontales, azimut del primer eje, base, índice espectral,
luz y 4 depresiones del borde de copa. Las columnas comprimidas se transponen.
"""
from pathlib import Path
import numpy as np,json,hashlib,sys,base64
directorio=Path(__file__).resolve().parent
def abrir(obj):
    import zstandard as zstd
    binario=zstd.ZstdDecompressor().decompress(base64.b64decode(obj['datos']))
    assert hashlib.sha256(binario).hexdigest()==obj['sha']
    return np.frombuffer(binario,'u1').reshape(14,-1).T.copy()
def leer(datos):
    v=datos.astype(float)
    xyz=datos[:,:6].copy().view('<i2').astype(float)/32
    return np.c_[xyz,v[:,6:8]/32,np.pi*(v[:,8]-128)/256,v[:,9:11]/255,v[:,11],v[:,12]%16/18,np.floor(v[:,12]/16)/18,v[:,13]%16/18,np.floor(v[:,13]/16)/18]
def escribir(a):
    t=np.zeros((len(a),14),dtype='u1')
    xyz=np.rint(a[:,:3]*32).astype('<i2')
    t[:,:6]=xyz.view('u1')
    t[:,6:8]=np.rint(a[:,4:6]*32)
    t[:,8]=np.clip(np.rint(a[:,6]*256/np.pi)+128,0,255)
    t[:,9]=np.clip(np.rint(a[:,7]/a[:,3]*255),0,255)
    t[:,10]=np.clip(np.rint(a[:,8]*255),0,255)
    t[:,11]=np.clip(np.rint(a[:,9]),0,255)
    d=np.clip(np.rint(a[:,10:14]*18),0,15).astype('u1')
    t[:,12:14]=d[:,::2]+d[:,1::2]*16
    return t
def exportar(origen,destino):
    import zstandard as zstd
    a=np.load(origen/'Copas.npy')
    # Agrupar en franjas de 16 metros sin cambiar las posiciones.
    a=a[np.lexsort((a[:,0],np.floor((a[:,1]+750)/16)))]
    b=escribir(a)
    binario=b.T.copy().tobytes()
    datos=zstd.ZstdCompressor(level=20).compress(binario)
    obj=dict(version=1,n=len(a),sha=hashlib.sha256(binario).hexdigest(),datos=base64.b64encode(datos).decode('ascii'))
    r=abrir(obj)
    assert np.array_equal(b,r)
    ref=np.c_[a[:,:3],a[:,4:7],a[:,7]/a[:,3],a[:,8:14]]
    error=abs(ref-leer(b)).max(axis=0)
    assert (error[:5]<.01563).all() and error[5]<.01228 and (error[9:]<.028).all()
    assert len(np.unique(r[:,:4],axis=0))==len(a)
    destino.mkdir(exist_ok=True,parents=True)
    (destino/'Ramas.json').write_text(json.dumps(obj,separators=(',',':'))+'\n')
    print(len(a),len(datos),obj['sha'],error.round(5))
    info=dict(unidad='Grupos aproximados de vegetación alta, no pies individuales ni especies.',epsg=25830,origen_m=[437250,4572050,900],
      fuente='LiDAR PNOA de 2025. El centro es la proyección de un primer eco múltiple próximo al centro ponderado del grupo, a 1/32 m. Clases, NIR y cotas son indicios. Ramas, formas, color y tronco interpretativos. Sin colisión con los fustes estimados.',
      grupos=len(a),resolucion_xyz_m=1/32,hash= obj['sha'],bytes=len(datos),
      error_cuantizacion_por_columna=error.round(7).tolist(),grupos_por_cuadrante={
        k:int(m.sum())for k,m in zip(['NO','NE','SO','SE'],[(a[:,0]<0)&(a[:,1]>=0),(a[:,0]>=0)&(a[:,1]>=0),(a[:,0]<0)&(a[:,1]<0),(a[:,0]>=0)&(a[:,1]<0)])},
      maximo_m=round(float(a[:,3].max()),4),p05_mediana_p95_m=np.percentile(a[:,3],[5,50,95]).round(3).tolist(),
      ensayos='Cotejo.json describe únicamente el ajuste con el 15 % reservado. Esta distribución final emplea todos los retornos.')
    (destino/'Lecturas.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':exportar(Path(sys.argv[1]),Path(sys.argv[2])if len(sys.argv)>2 else directorio)
