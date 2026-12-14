"""Lámina interactiva. Exporta una lista local de controles para el comparador."""
from pathlib import Path
import math,sys,struct,json,hashlib
import numpy as np
sys.dont_write_bytecode=True
from scipy.spatial import cKDTree
import shapely as sh
import faldones as F
from control_uniones import rutas
from control import geom,aqui,leer,archivo,rango,triangulos,corte_vertical,distancia_superficie,anterior
def variante(codigo,p):
    zbase=leer(geom/'volumenes.json')[542][1]
    niveles=[]
    for path in rutas(codigo):
        v=triangulos(path)[0]
        i=(v[:,:,2].max(axis=1)>zbase)&(v[:,:,1].min(axis=1)<-19.)&(v[:,:,0].min(axis=1)<48.)
        niveles.append(corte_vertical(v[i],p[:,:2]))
    return np.maximum(zbase,np.max(niveles,axis=0))
def componer(nube):
    en,q=F.muestra(nube)
    assert len(q)==613
    c=leer(aqui/'Control_F.json')['techo']['comparacion_con_cuerpos_altos']
    medidas=[]
    for codigo,r in zip(('A','F'),c):
        y=variante(codigo,q)
        error=y-q[:,2]
        assert r['error_vertical_m']==rango(abs(error))
        medidas.append(error)
    datos=np.c_[q[:,:3],*medidas]
    # Máscaras de la cobertura publicada en Ajuste_542.json. Los elementos con
    # más de dos metros al punto más próximo quedan agrupados por filas.
    x,y=np.meshgrid(np.arange(16.05,48.,.10),np.arange(-32.95,-19.,.10))
    dentro=sh.contains_xy(F.V,x,y)
    xy=np.c_[x[dentro],y[dentro]]
    alt,sha=triangulos(F.P/'Castillo29C.glb')
    t=alt[(np.max(alt[:,:,2],axis=1)>90.)&(np.max(alt[:,:,0],axis=1)>16.)&(np.min(alt[:,:,1],axis=1)<-19.)]
    z=corte_vertical(t,xy)
    d=cKDTree(q[:,:2]).query(xy)[0]
    seg=np.zeros_like(x,dtype=int)
    seg[dentro]=np.where(z>90.,2,np.where(d>2.,1,0))
    assert np.sum(seg==1)==512 and np.sum(seg==2)==1719
    regiones=[]
    for j,fila in enumerate(seg):
        for m in [1,2]:
            cambios=np.where(np.diff(np.r_[0,(fila==m).astype(int),0]))[0]
            for a,b in cambios.reshape((-1,2)):
                regiones.append([m,round(float(x[j,a]-.05),2),round(float(y[j,a]+.05),2),round(float((b-a)*.10),2)])
    conteo=lambda e:{'menos_5cm':int((abs(e)<.05).sum()),'hasta_10cm':int((abs(e)<=.10).sum()),'hasta_25cm':int((abs(e)<=.25).sum())}
    return dict(credito='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © Dirección General del Catastro, producto derivado sin carácter oficial.',
       formato='X, Y, Z, error firmado en A, error firmado en F. Todas las distancias en metros del proyecto. Restar 437250, 4572050 y 900 m a E, N y H para recuperar estos ejes. Error = cota de cubierta en malla menos cota del láser.',
       clases=[conteo(m)for m in medidas],valores=datos.round(5).tolist(),contorno=F.D.tolist(),regiones=regiones)
if __name__=='__main__':
    d=componer(archivo(Path(sys.argv[1])))
    c='window.lecturas='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n'
    (aqui/'Muestras.js').write_text(c,encoding='utf-8')
    print(d['clases'],len(d['regiones']),hashlib.sha256(c.encode()).hexdigest())
