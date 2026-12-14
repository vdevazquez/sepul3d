"""Contraste de la repetición y el tono de cuarterones en las dos fotografías y en Blender.

Las imágenes originales siguen en poder de sus autores. Los dos argumentos son sus
rutas en disco. La comparación conserva frecuencias y estadísticos, sin píxeles.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gauss, map_coordinates
import json,sys
D=Path(__file__).resolve().parent
G=D.parents[1]
salida=D
sys.path.insert(0,str(G/'Castillo/Portal1'))
sys.dont_write_bytecode=True
from lectura import H,reproyectar,sha,leer
lect=leer(G/'Castillo/Portal1/Lectura.json')
v=leer(G/'Castillo/Materiales/Vistas.json')['lotes']['B']['vistas']['Baja']
p,t=np.array([47.35,-20.64]),np.array([3.34,9.36]);t=t/np.linalg.norm(t)
u0=(np.array(v['mira'][:2])-p)@t
w,h=v['tamano_px']
ref=np.array(lect['contorno_vano_u_z_m'])
box=np.column_stack([w*.5+(ref[:,0]-u0)*100,h*.5-(ref[:,1]-v['mira'][2])*100])
ep=np.array([[0,0],[1,0],[1,1],[0,1.]],float)
medidas=np.ptp(ref,axis=0)
res=400
eje=(np.arange(res)+.5)/res
xy=np.stack(np.meshgrid(eje,eje),axis=-1).reshape((-1,2))
def n(v):return np.round(v,6).tolist()
def resample(ruta,b):
    # Muestreo de luma en el interior del vano. Se excluye la pared por ambos lados.
    pts=reproyectar(H(ep,b),xy)
    y0,x0=np.min(pts[:,::-1],axis=0).astype(int)-3
    Y,X=np.max(pts[:,::-1],axis=0).astype(int)+4
    with Image.open(ruta) as im:q=np.asarray(im.crop((x0,y0,X,Y)).convert('RGB'),float)
    luma=q@np.array([.2126,.7152,.0722])
    z=map_coordinates(luma,(pts[:,::-1]-[y0,x0]).T,order=1).reshape((res,res))
    s=gauss(z,1.25)
    fondo=gauss(s,res*.037)
    c=(s-fondo)/np.maximum(fondo,9.)
    return s,c
def correlacion(c):
    # El desplazamiento cubre horizontalmente entre 1/12 y 1/6 de la luz útil.
    # Se evitan el travesaño superior, las jambas y el encuentro de las hojas.
    score=[]
    for paso in range(33,68):
        cc=[]
        for a,b in [(42,168),(232,358)]:
            x=c[76:354,a:b-paso].ravel();y=c[76:354,a+paso:b].ravel()
            cc.append(np.corrcoef(x,y)[0,1])
        score.append(np.mean(cc))
    i=int(np.argmax(score));delta=0
    if 0<i<len(score)-1:
        a,b,d=score[i-1:i+2]
        delta=.5*(a-d)/(a-2*b+d)
    return (33+i+delta)/res,score[i]
def espectro(c):
    d=np.mean(c[:,52:365],axis=1)
    f=np.linspace(6,12,601)
    espectro=np.abs(np.exp((2j*np.pi)*np.outer(f,eje))@(np.hanning(res)*d))
    i=np.argmax(espectro)
    return f[i],espectro[i]
def registro(ruta,b):
    s,c=resample(ruta,b)
    fu,cu=correlacion(c);fz,ez=espectro(c)
    return {'sha256':sha(ruta),'contorno':n(b),'luma_p15_50_85':n(np.percentile(s,[15,50,85])),
       'contraste_p05_50_95':n(np.percentile(c,[5,50,95])),
       'autocorrelacion_u':n(cu),'ciclos_por_altura':n(fz),'amplitud_vertical':n(ez),
       'paso_estimado_m':n([medidas[0]*fu,medidas[1]/fz])}
def principal():
    datos={'referencia':'Dos fotografías de Jl FilpoC, 18/02/2025, CC BY-SA 4.0. Procedencia y contornos según Portal1/Lectura.json.',
        'metodo':'Cuatro esquinas del hueco y 400 × 400 muestras de luma sRGB. Contraste relativo respecto al fondo gaussiano de 3,7 % del ancho y el alto. Frecuencia vertical dominante entre 6 y 12 ciclos por altura. Autocorrelación horizontal por hoja, entre 33 y 67 muestras de paso.',
        'limite':'El brillo y el contraste de la madera dependen del ángulo y de la exposición. El paso se expresa en metros de la geometría provisional del vano. Oclusiones parciales en el borde y en la primera fila afectan a la medida.',
        'lectura_sha256':sha(G/'Castillo/Portal1/Lectura.json'),'script':sha(Path(__file__)),
        'luz_estimada_m':n(medidas),'lecturas':{},'resumen':{}}
    t=datos['lecturas']
    for nombre,ruta in zip(('regidor','castillo'),map(Path,sys.argv[1:]),strict=True):
        f=lect['fotos'][nombre]
        assert sha(ruta)==f['original_sha256']
        t[nombre]=registro(ruta,np.array(f['borde_portal']))
    for k,ficha in leer(salida/'Vistas.json')['lotes'].items():
        toma=ficha['vistas']['Baja']
        t[k]=registro(salida/'Vistas'/toma['captura'],box)
        assert t[k]['sha256']==toma['sha256']
    assert t['A']['sha256']==v['sha256']
    for campo in ['paso_estimado_m','luma_p15_50_85','contraste_p05_50_95']:
        ref=np.array([t[k][campo]for k in ('regidor','castillo')])
        datos['resumen'][campo]={k:n(np.abs(ref-t[k][campo]).mean(axis=0))for k in ('A','B')}
    (salida/'Medidas.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for k,r in t.items():print(k,'paso',r['paso_estimado_m'],'luma',r['luma_p15_50_85'],'contraste',r['contraste_p05_50_95'])
    print(datos['resumen'])
if __name__=='__main__':principal()
