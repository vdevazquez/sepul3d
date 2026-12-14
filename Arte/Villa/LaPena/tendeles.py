"""Distancia aparente de tendeles de sillería, orientativa y sin remuestreo
guardado de las fotografías. La escala proviene de las cámaras aproximadas.
"""
from camaras import *
from PIL import Image
from scipy import ndimage as nd
from scipy.signal import find_peaks
M=[
 ('Torre',0,16.843,18.43,24.22,79.7,85.62),
 ('Torre',0,16.843,23.91,25.39,86.96,100.63),
 ('Torre',0,16.843,17.92,19.227,86.92,100.79),
 ('Campanas',0,24.66,23.67,25.39,83.62,100.84),
 ('Campanas',0,24.66,17.74,19.07,87.29,100.9),
 ('Plaza',1,4.96,16.86,22.69,84.2,88.78),
 ('Galeria',1,4.97,.45,3.98,85.,88.8),
 ('Galeria',1,4.96,4.54,7.88,84.17,88.72),
 ('Galeria',1,.011,-5.43,-3.21,77.24,81.29),
 ('Galeria',1,.01,-2.62,6.81,76.94,77.94),
 ('Portada',1,.03,8.209,8.98,77.29,80.83),
 ('Portada',1,.03,11.67,12.42,77.29,80.83)]
def leer_archivo(directorio,clave):
    f=directorio/(str(clave)+'_0.jpg')
    rec=next(t for t in leer(ruta/'Referencias.json')['commons'] if t['id']==clave)
    assert sha(f)==rec['sha256']
    foto=Image.open(f).convert('L')
    return np.array(foto,dtype=np.float32)
def medirJuntas(directorio):
    salida=[]
    fuente={}
    for k,j,l,u,v,A,B in M:
        clave,tam,C,desv,d=fotos[k]
        c,e=ajustar(tam,np.array(C),np.array(desv),d)
        if clave not in fuente:fuente[clave]=leer_archivo(directorio,clave)
        g=fuente[clave];n,m=g.shape
        # Son tiras a 1 cm en la superficie estimada.
        x,z=np.meshgrid(np.arange(u,v,.01),np.arange(A,B,.01))
        y=np.full_like(x,l)
        p=np.stack([x,y,z] if j else[y,x,z],axis=-1)
        px=proyectar(c,p.reshape(-1,3),tam).reshape((*x.shape,2))*[m/tam[0],n/tam[1]]-.5
        a=nd.map_coordinates(g,px[:,:,::-1].transpose(2,0,1),order=1,mode='nearest')
        densidad=np.linalg.norm(np.diff(px,axis=0),axis=-1)
        valid=(px[:,:,0]>0)&(px[:,:,0]<m-1)&(px[:,:,1]>0)&(px[:,:,1]<n-1)
        corte=abs(nd.gaussian_filter1d(a,1,order=1,axis=0))
        borde=corte/(.724+nd.gaussian_filter1d(corte,21,axis=0))
        h=np.minimum(borde,3.6)
        perfil=np.mean(h*valid,axis=1)
        perfil=perfil-nd.gaussian_filter1d(perfil,17)
        if np.max(abs(perfil))<.005:continue
        espectro=abs(np.fft.rfft(perfil*np.hanning(len(perfil)),4096))
        f=np.fft.rfftfreq(4096,.01)
        m1=(f>=1/.54)&(f<=1/.175)
        picos,_=find_peaks(espectro*m1,distance=4)
        pico=picos[np.argsort(-espectro[picos])][:3];t=1/f[pico]
        alturas,_=find_peaks(perfil,height=np.std(perfil)*.51,prominence=.103,distance=18)
        pasos=np.diff(alturas)*.01
        dmed=np.median(pasos[(pasos<.54)&(pasos>.175)])if len(alturas)>1 else None
        sal=dict(imagen=clave,camara=k,eje='UV'[j],nivel=l,intervalo=[u,v,A,B],dentro_pct=round(float(valid.mean()*100),2),
            px_vertical_m=round(float(np.median(densidad)*100),2),picos_m=t.round(4).tolist(),peso=round(float(espectro[pico[0]]/np.median(espectro[m1])),3),
            alturas_m=(A+alturas*.01).round(3).tolist(),paso_entre_aristas_m=round(float(dmed),4) if dmed is not None and np.isfinite(dmed)else None)
        salida.append(sal)
        print(k,u,sal['dentro_pct'],sal['picos_m'],sal['peso'],sal['paso_entre_aristas_m'],len(alturas))
    t=np.asarray([s['picos_m'][0]for s in salida[:5]])
    return dict(silleria_torre=dict(lecturas=5,mediana_m=round(float(np.median(t)),4),rango_m=[float(t.min()),float(t.max())],paso_muestreo_m=.01,modulo_de_ensayo_m=.311),
        silleria_de_la_portada=dict(modulo_de_ensayo_m=.25,limites='Dos paramentos pequeños con menos periodos fiables. Inferencia provisional.'),
        metodo='Luminancia en tiras métricas con corrección aproximada de perspectiva. Derivada vertical, normalización por envolvente y espectro de perfil entre 17,5 y 54 cm. Rango de exploración, sin inferir un módulo único. Los colores y las dimensiones no tienen contraste de campo. No se distribuyen las fotos.',observaciones=salida)
if __name__=='__main__':escribir((Path(sys.argv[2])if len(sys.argv)>2 else ruta)/'Tendeles.json',medirJuntas(Path(sys.argv[1])))
