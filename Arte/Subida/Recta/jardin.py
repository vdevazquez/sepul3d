"""Contraste cruzado de suelo en el jardín a la derecha del muro de la iglesia."""
from terraza import *
from scipy.spatial import cKDTree
def datos_terreno(w):
   sel=(w.q>4.)&(w.q<22.)&(w.r>.56)&(w.r<3.75)&~w.edif&w.c2
   p=np.c_[w.q,w.r,w.zcor,w.vuelo][sel]
   return p
def base(t,r,modo):
   u=(t-12.)/8.;v=(r-2.)
   co=[np.ones_like(u),u,v]
   if modo!='plano':co.extend([u*u,u*v,v*v])
   if modo in ('cubica','cuartica'):co.extend([u**3,u*u*v,u*v*v,v**3])
   if modo=='cuartica':co.extend([u**4,u**3*v,u*u*v*v,u*v**3,v**4])
   return np.stack(co,axis=-1)
def fit(p,modo):
   A=base(p[:,0],p[:,1],modo)
   z=p[:,2]-105.
   return least_squares(lambda x:A@x-z,np.linalg.lstsq(A,z,rcond=None)[0],loss='soft_l1',f_scale=.046).x
def estimar(q,r,modo,b):
   return base(q,r,modo)@b+105.
def err(p,modo,b):
   return estimar(p[:,0],p[:,1],modo,b)-p[:,2]
def zona_central(p):
   return (p[:,0]>=10.1)&(p[:,0]<=17.3)
def reporte(p,dz):
   return dict(n=len(p),campanas=grupos(p[:,3]),total=errores(dz),hueco=errores(dz[zona_central(p)]),
      fuera_hueco=errores(dz[~zona_central(p)]),consistentes=int(cta(abs(dz)<.14)))
def por_bandas(p,modo,tam=1.5):
   z=np.empty(len(p))
   j=np.floor((p[:,0]-4.)/tam)
   for q in np.unique(j):
      a=(j==q)
      c=fit(p[~a],modo)
      z[a]=err(p[a],modo,c)
   return z
def resumen(p0,p1,modo):
   p=np.vstack([p0,p1])
   b=fit(p,modo)
   e=por_bandas(p,modo)
   return dict(coef=red(b,10),todos=reporte(p,err(p,modo,b)),
       trasladar_2018_a_2025=reporte(p0,err(p0,modo,fit(p1,modo))),
       trasladar_2025_a_2018=reporte(p1,err(p1,modo,fit(p0,modo))),
       omitir_bandas=reporte(p,e))
def aplicar(Q,R,datos):
   b=np.array(datos['modelos'][datos['modelo']]['coef'])
   return estimar(Q,R,datos['modelo'],b)
def principal():
   w,v=[situar(Vuelo(k))for k in (25,18)]
   p0,p1=datos_terreno(w),datos_terreno(v)
   p=np.vstack([p0,p1]);d=entorno()
   d['modelos']={m:resumen(p0,p1,m)for m in ('plano','cuadratica','cubica','cuartica')}
   for n,m in d['modelos'].items():print(n,m['omitir_bandas']['total'],m['trasladar_2018_a_2025']['total'])
   metodo=min(d['modelos'],key=lambda x:d['modelos'][x]['omitir_bandas']['total']['rms_m'])
   d['modelo']=metodo
   z=aplicar(p[:,0],p[:,1],d)
   zbase=suelo(xy(p[:,0],p[:,1]))
   sal=[]
   for año,a in [('actual',p0),('anterior',p1)]:print(año,grupos(a[:,3]),reporte(a,suelo(xy(a[:,0],a[:,1]))-a[:,2]))
   for q0 in np.arange(4.,22.,1.):
      a=(p[:,0]>=q0)&(p[:,0]<q0+1.)
      sal.append(dict(q=q0,retornos=grupos(p[a,3]),suelo=errores(zbase[a]-p[a,2]),propuesta=errores(z[a]-p[a,2])))
   q=np.linspace(7.5,20.5,53)
   r=np.linspace(.56,3.75,17)
   matriz=np.array(np.meshgrid(q,r,indexing='ij')).reshape(2,-1).T
   a=zona_central(matriz)
   dz=suelo(xy(matriz[:,0],matriz[:,1]))-aplicar(matriz[:,0],matriz[:,1],d)
   distancia_antes=cKDTree(p0[:,:2]).query(matriz[a])[0]
   distancia_despues=cKDTree(p[:,:2]).query(matriz[a])[0]
   dif=(abs(z-p[:,2])>.14)&zona_central(p)
   d.update(estado='Reconstrucción de contexto para comparar una pared aislada. El ajuste no acredita el suelo actual bajo los árboles ni se emplea como rasante de juego.',
       criterio='Clase 2 sin edificación, Q entre 4 y 22 m, R entre 0,56 y 3,75 m. Hueco principal delimitado por las dos agrupaciones de suelo que terminan en Q 10,05 m y reaparecen en Q 17,38 m. Se conserva cualquier eco suelto dentro del hueco.',
       ajuste='Ajuste robusto soft_l1 a 46 mm. Polinomios completos en (Q−12)/8 y (R−2). Se ajusta Z−105 m. El error es estimación menos observación. En cada omisión se retiran todos los retornos de ambos años en una banda de 1,50 m de Q y se usa el resto. Se elige el menor error cuadrático medio fuera de la banda de ajuste.',
       observaciones_2025=reporte(p0,suelo(xy(p0[:,0],p0[:,1]))-p0[:,2]),observaciones_2018=reporte(p1,suelo(xy(p1[:,0],p1[:,1]))-p1[:,2]),
       actual_por_banda=sal,
       distancias=dict(metodo='Distancia al retorno más cercano sobre una malla de control de paso 0,25 m × 0,199375 m en el hueco.',un_solo_vuelo=cuant(distancia_antes),dos_vuelos=cuant(distancia_despues),diferencia_estimacion_hueco=cuant(dz[a])),
       discrepancias=dict(columnas='Q,R,Z observada, pasada y Z estimada. Más de 14 cm de discrepancia en el hueco.',filas=red(np.c_[p[dif],z[dif]],5)))
   print('Elegido',metodo,'distancia',d['distancias'],'atípicos',d['discrepancias'])
   escribir('Jardin.json',d)
if __name__=='__main__':principal()
