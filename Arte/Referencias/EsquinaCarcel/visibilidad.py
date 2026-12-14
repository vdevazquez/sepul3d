"""Revisión a pie de calle de A y F. La escena se compone en memoria."""
from pathlib import Path
import numpy as np
import csv,sys,json,ctypes,tempfile,subprocess
aqui=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
from control_uniones import rutas
from geometria_control import triangulos, distancia_superficie
sys.path.insert(0,str(aqui.parents[1]/'Geometria'/'Presencia'))
import ensayo as P
def comprobar(so):
    # La escena estática incluye masas originales y cubierta de 0541, y
    # excluye los tres conjuntos cuya presencia se contará de forma independiente.
    P.control={k:v for k,v in P.control.items() if k not in ['Encuentro','Castillo','Carcel']}
    escena=P.Escena(ctypes.CDLL(str(so)))
    estaciones=P.leer_tabla(P.base/'Estaciones.csv')
    puntos=np.array([[float(f[c])for c in ['X','Y','Z']]for f in estaciones if f['grupo']in ['ida','vuelta']])
    def local(codigo):
        nueva=object.__new__(P.Escena)
        nueva.comp=escena.comp
        tt=[];kk=[];datos={}
        for i,path in enumerate(rutas(codigo)):
            t,sha=triangulos(path)
            tt.append(t)
            etiqueta=np.full(len(t),i+2,dtype=np.int32)
            if i==0:
                testero=(np.mean(t[:,:,0],axis=1)>42)&(np.mean(t[:,:,2],axis=1)<86.)
                etiqueta[testero]=8
                etiqueta[(~testero)&(t[:,:,2].min(axis=1)>87.25)]=7
            kk.append(etiqueta)
            # Puntos con distancia en planta superior a 9 m no mejoran los mínimos.
            lo=t[:,:,:2].min(axis=(0,1));hi=t[:,:,:2].max(axis=(0,1))
            umbral=np.linalg.norm(np.maximum.reduce([lo-puntos[:,:2],puntos[:,:2]-hi,np.zeros_like(puntos[:,:2])]),axis=1)
            q=puntos[umbral<9.]
            d=distancia_superficie(t,q)
            assert .3<min(d)<9.
            datos[['Encuentro','Cárcel','Castillo'][i]]=dict(sha256=sha,triangulos=len(t),puntos_revisados=len(q),
               min_camara_m=round(float(min(d)),5),posicion_cercana=q[d.argmin()].tolist())
        nueva.t=np.ascontiguousarray(np.concatenate(tt),dtype=np.float64)
        nueva.k=np.ascontiguousarray(np.concatenate(kk),dtype=np.int32)
        return nueva,datos
    A,anterior=local('A')
    F,rev=local('F')
    G,final=local('G')
    def pct(q):return round(float(100*np.mean(q)),5)
    tomas=[]
    for f in estaciones:
        k=f['vista']
        if k not in ['Calle','I01','I15','V22','Banco_carcel']:continue
        pos=np.array([float(f[c])for c in ['X','Y','Z']])
        rumbo,el=[float(f[c])for c in ['rumbo_rad_desde_norte','elevacion_rad']]
        w,h=(1440,810)if k=='Calle'else(int(f['ancho_px']),int(f['alto_px']))
        meta=dict(vista=k,ancho_px=w,alto_px=h)
        args=(pos,rumbo,el,w,h,56.,48.)
        _,z0,cam,foco=escena.ver(*args)
        salida=[]
        for cod,ens in [('A',A),('F',F),('G',G)]:
            indices,z1,*_=ens.ver(*args)
            capa=np.where(z1>z0,indices,0)
            meta[cod]={n:pct(capa==e)for n,e in [('Trigo7',2),('Carcel',3),('Castillo',4),('alero_o_cubierta',7),('Trigo8',8)]}
            salida.append((capa,np.maximum(z1,z0)))
        (ta,za),(tf,zf),(tg,zg)=salida
        objeto=(ta>0)|(tf>0)
        misma=(za>0)&(zf>0)&objeto
        delta=np.zeros_like(za)
        delta[misma]=1./zf[misma]-1./za[misma]
        meta['variacion_cerca_o_lejos_pct']=pct(misma&(abs(delta)>.05))
        meta['variacion_testero_8_pct']=pct((ta==8)!=(tf==8))
        meta['pasa_a_fondo_sin_contacto_pct']=pct((ta>0)&(zf<=0))
        vacio=(ta>0)&(zg<=0)
        meta['pasa_a_fondo_sin_contacto_G_px']=int(vacio.sum())
        meta['variacion_cables_px']=int(np.sum((tg!=tf)|(zg!=zf)))
        if vacio.any():
            y,x=np.where(vacio)
            r=pos+(cam[3]+cam[1]*((x+.5-w/2)/foco)[:,None]+cam[2]*((h/2-y-.5)/foco)[:,None])/za[vacio][:,None]
            meta['xyz_local_previo_en_A_min_max_m']=np.percentile(r,[0,100],axis=0).round(5).tolist()
            meta['procedencia_del_fondo_en_A']=np.unique(ta[vacio],return_counts=True)[0].tolist()
        tomas.append(meta)
    return dict(control_aplicado=P.sha(P.geom/'control_glb.json'),n_camaras=len(puntos),
       procedimiento='Comparación del primer impacto opaco A, F y G junto a los mismos componentes estáticos. Campo vertical de 56°, sin actores, vegetación, coches ni transparencias. Las cifras de las tomas son porcentajes del encuadre salvo los indicadores en píxeles y metros. G añade cuatro extremos de cable al Castillo de F. Los identificadores 2, 3, 4 y 8 corresponden a Trigo 7, Cárcel, Castillo y Trigo 8. El alero o cubierta de la etiqueta 7 incluye geometría del lote Encuentro con sus tres vértices por encima de Z local 87,25. La variación de profundidad se cuenta si ambos montajes tienen primer plano, varía en más de 5 cm y al menos uno pertenece a los lotes de prueba.',
       limites='Distancias de cámara al modelo en las vistas de ida y vuelta cada dos metros y en los extremos. No certifican el movimiento entre muestras ni simulan la colisión.',
       A=anterior,F=rev,G=final,vistas=tomas)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        so=Path(tmp)/'proyeccion.so'
        subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(P.base/'proyeccion.cpp'),'-o',str(so)],check=True)
        res=comprobar(so)
    P.guardar(aqui/'Visibilidad.json',res)
    print(next(t for t in res['vistas']if t['vista']=='Calle'))
    print(res['n_camaras'],[(k,v['min_camara_m'])for k,v in res['F'].items()])
