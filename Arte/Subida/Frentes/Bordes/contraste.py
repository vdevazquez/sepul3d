"""Cuatro controles de rasante, alineaciones CP, patrullas y contraste del patio.
Sin leer ni reproducir fotografías. Solo se escriben los proyectos locales con --guardar.
"""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from shapely import contains_xy
from shapely.geometry import Polygon,LineString
from scipy.optimize import least_squares
import sys,json,hashlib
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parents[1]))
import medir as M
def leer(n):return M.leer(B/n)
def guardar(n,d):(B/n).write_text(json.dumps(d,ensure_ascii=False,indent=1,default=lambda a:a.tolist())+'\n')
def local(p):return np.array(p).round(5)
def norma(p):return np.linalg.norm(p,axis=-1)
def resumen(a):
    if not len(a):return {'n':0}
    return dict(n=len(a),cuantiles_0_05_50_95_100=np.quantile(a,[0,.05,.5,.95,1]).round(4))
def ajuste(p,h):
    C=np.column_stack([np.ones(len(p)),np.asarray(p).reshape(len(p),-1)])
    k=np.linalg.lstsq(C,h,rcond=None)[0]
    return least_squares(lambda t:C@t-h,k,loss='soft_l1',f_scale=.045).x
class Tramo:
    def __init__(self,l):
        self.l=np.array(l)
        self.s=np.r_[0,np.cumsum(norma(np.diff(l,axis=0)))]
        self.t=np.diff(l,axis=0)/np.diff(self.s)[:,None]
        self.n=self.t[:,::-1]*[-1,1]
    def xy(self,s,d=0):
        s,d=np.broadcast_arrays(np.asarray(s),np.asarray(d))
        k=np.clip(np.searchsorted(self.s,s,side='right')-1,0,len(self.t)-1)
        return self.l[k]+self.t[k]*(s-self.s[k])[...,None]+self.n[k]*d[...,None]
    def se(self,xy):
        s=np.zeros(len(xy));e=s.copy()+9999
        for i,t in enumerate(self.t):
            u=np.clip(np.sum((xy-self.l[i])*t,axis=-1),0,self.s[i+1]-self.s[i]);r=xy-self.l[i]-t*u[:,None]
            d=norma(r)*np.where(np.sum(r*self.n[i],axis=-1)<0,-1.,1.)
            a=abs(d)<abs(e)
            s[a]=self.s[i]+u[a];e[a]=d[a]
        return s,e
class Nube:
    def __init__(self,dato):
        self.v=np.load(dato)
        self.xy=self.v[:,:2]
        self.x,self.y,self.z,self.c,self.h,self.pulso,self.r,self.m=self.v[:,:8].T
        self.suelo=self.c==2
        self.suelo_k=cKDTree(self.xy[self.suelo])
        self.serie=leer('Marcha.json')
        self.puntos=leer('Puntos.json')
        self.cp=leer('Limites.json')['datos']
        self.P=Tramo(self.cp['506']['linde'])
        self.Q=Tramo(self.cp['514']['linde'])
        self.F=Tramo([self.serie['desde'],self.serie['hasta']])
        self.s,self.e=self.P.se(self.xy)
        self.l=self.P.s[-1]
    def clase(self,k):
        if not k.any():return {'n':0}
        return dict(n=int(k.sum()),pulsos=int(len(np.unique(self.pulso[k]))),clases={str(int(j)):int((k&(self.c==j)).sum())for j in np.unique(self.c[k])},
           unicos=int((k&(self.m==1)).sum()),multiples=int((k&(self.m>=2)).sum()),intensidad_mediana=int(np.median(self.h[k])),z=resumen(self.z[k]))
    def pv37(self):
        c,x,y,z=self.c,self.x,self.y,self.z
        g=np.array([p['xyz'] for p in self.puntos])
        paradas=[p for p in self.serie['resultados']if p.get('bloqueo',{}).get('excede_salto',False)]
        g=np.vstack((g,[p['ultimo']for p in paradas]))
        k0=self.P.se(g[:,:2]);s1,e1=self.F.se(g[:,:2])
        d,i=self.suelo_k.query(g[:,:2])
        pg=self.v[self.suelo][i]
        puntos=[]
        for j,q in enumerate(g):
            b=norma(self.xy-q[:2])<=.7
            puntos.append(dict(id=self.puntos[j]['id']if j<len(self.puntos)else paradas[j-len(self.puntos)]['nombre'],xyz=q,abscisa_muro=round(s1[j],3),distancia_muro=round(-e1[j],3),
                cp_se=local(np.column_stack(k0)[j]),clase2_distancia_m=round(d[j],3),clase2_xyz=local(pg[j,:3]),clase2_retornos=[int(pg[j,6]),int(pg[j,7])],
                circulo_70cm=self.clase(b),contacto_cota_m=round(M.suelo(q[:2])[0]-q[2],6)))
        f=self.F
        ss,ee=f.se(self.xy);ee=-ee
        # Rectángulo visualmente elevado entre el paño y el borde norte.
        hueco=(ss>=.2)&(ss<4.2)&(ee>.08)&(ee<2.1)
        # Máscara sobre los dos tramos de linde.
        arbol=(self.s>2.6)&(self.s<10.15)&(self.e>-1.9)&(self.e<.9)
        linea=(self.s>=2.6)&(self.s<10.15)&(self.e>1.3)&(self.e<3.6)
        ruta=LineString(M.eje)
        percentil=[]
        PERF=np.linspace(.05,7.10,706)
        for e in (.295,.58,.96,1.46,2.1,2.7,3.2):
            q=f.xy(PERF,-e);hh=M.suelo(q);g2=self.suelo_k.query(q)[0];r=(hh[7:]-hh[:-7]);j=int(np.argmax(abs(r)))
            percentil.append(dict(e=e,max_paso_7cm=round(float(r[j]),4),s_m=round(PERF[j],3),dist_clase2_m=round(g2[j],3),cota_min_max_m=local([hh.min(),hh.max()]),
                residuo_distancia_clase2=resumen(g2),pendiente_tramos_1cm_abs=resumen(abs(np.diff(hh)*100))))
        data=self.serie['comparacion']
        return dict(puntos=puntos,hueco_8_08m2=self.clase(hueco),perfil_delante=self.clase(arbol),via_con_apoyo=self.clase(linea),perfiles=percentil,
                  n=56,pasos=self.serie['pasos'],llegadas=sum(1 for p in self.serie['resultados']if p['meta_alcanzada']),
                  paradas=[dict(nombre=p['nombre'],punto=p['ultimo'],**p['bloqueo'])for p in paradas],
                  a_2_90_o_menos=[sum(p['metas']for p in data if p['velocidad']<=2.90),80],
                  a_3_30_o_mas=[sum(p['metas']for p in data if p['velocidad']>=3.30),60],
                  distancia_osm_cp=round(ruta.distance(LineString(self.P.l)),4))
    def patio(self):
        x,y,z,c,h,r,m=self.x,self.y,self.z,self.c,self.h,self.r,self.m
        linea=Tramo([[-1.088,1.911],*self.Q.l])
        s,e=linea.se(self.xy)
        tramo=[]
        for j in [514,515]:
            pol=Polygon(M.huella(j));mask=contains_xy(pol,x,y)
            bajo=mask&(c==2)
            suelo=self.clase(bajo)
            suelo['exceso_cubierta_m']=resumen(M.leer(M.src/'Arte/Geometria/volumenes.json')[j][-1]-z[bajo])
            este=self.clase(mask&(x>=7.72))
            tramo.append(dict(parte=j,total=self.clase(mask),suelo=suelo,este_x_7_72=este,alto_x_max=round(x[mask&(z>=91.82)].max(),3),
                     subfranja_retranqueo=[dict(m=a,suelo=self.clase(contains_xy(pol.buffer(-a),x,y)&(c==2)))for a in [.15,.3,.45]]))
        # Orientaciones y bandas manuales. Las cotas del alzado se ajustan solo a la franja alta y a las relaciones gráficas del vuelo.
        # Orden sur a norte en el tramo occidental, de oeste a este en el septentrional y norte a sur en el oriental.
        U=(h>=5400)&(r==1)
        o=(x>-1.08)&(x<-.29)&(y>2.82)&(y<=5.94)&(abs(z-94.49)<.26)&U
        n=(x>-.32)&(x<=6.48)&(y>4.18)&(y<7.12)&(abs(y-(6.51-.295*x))<.46)&(abs(z-(94.34-.303*x))<.205)&U
        a=(x>5.63)&(x<7.29)&(y>.80)&(y<4.25)&(z>91.90)&(z<=92.4)&U
        frentes=[]
        for tag,k,d in [('O',o,y),('N',n,x),('E',a,y)]:
            # La inclinación del remate de las dos primeras ramas depende de una coordenada.
            A=np.column_stack([x,y]) if tag=='E' else d
            coef=ajuste(A[k],z[k])
            H=coef[0]+np.asarray(A[k]).reshape(k.sum(),-1)@coef[1:]
            # Diezmar por franjas de 65 cm. El vuelo sigue siendo el mismo.
            grupos=np.floor(d[k]/.65).astype(int);err=np.zeros(k.sum())
            for g in np.unique(grupos):
                sel=grupos==g
                cf=ajuste(A[k][~sel],z[k][~sel])
                err[sel]=z[k][sel]-cf[0]-np.asarray(A[k][sel]).reshape(sel.sum(),-1)@cf[1:]
            info=dict(lado=tag,coeficientes=coef.round(6),consulta=self.clase(k),rango_xy=local([self.xy[k].min(0),self.xy[k].max(0)]),
                        residuos=resumen(abs(z[k]-H)),reserva_65cm=resumen(abs(err)),e_cp=resumen(e[k]))
            frentes.append(info)
        return dict(partes=tramo,ajustes=frentes),[o,n,a]
    def testero(self):
        a,b,h=self.x,self.y,self.h
        cerca=(b>25.55)&(b<27.15)&(h>9000)
        m=cerca&(a>-37.561)&(a<-37.455)
        n=cerca&(a>-37.745)&(a<-37.63)
        r=cerca&(a>-36.945)&(a<-36.624)
        def medidas(msk):return dict(**self.clase(msk),retornos=self.v[msk,:5].round(4))
        return dict(alto=medidas(m),fuera=medidas(n),interior=medidas(r))
    def cierre(self):
        p,s,e,z,h,m=self.P,self.s,self.e,self.z,self.h,self.m
        # Aproximación de altura sobre la calle a partir de una sección exterior, sin identificarla como el pie del muro.
        ss=np.linspace(0,self.l,263);calle=M.suelo(p.xy(ss,.91))
        dz=z-np.interp(s,ss,calle)
        rec=(s>.25)&(s<=self.l)
        bands=[
            ('O1',rec&(s<2.45)&(e>-.22)&(e<.52)&(z>101.98)&(z<102.18)&(h>=11100)),
            ('O2',rec&(s>3.1)&(s<7.20)&(e>=.02)&(e<.63)&(dz>.68)&(dz<1.17)),
            ('O3',rec&(s>=7.2)&(s<11.38)&(abs(e)<.68)&(dz>.63)&(dz<1.05)),
            ('L1',rec&(s>=11.38)&(s<17.45)&(e>.14)&(e<.71)&(dz>.6)&(dz<1.03)),
            ('L2',rec&(s>=17.45)&(s<19.52)&(e>-.22)&(e<.34)&(z>97.77)&(z<98.20)),
            ('G',rec&(s>=19.52)&(s<=26.032)&(e>-.41)&(e<.43)&(z>97.40)&(z<98.18))]
        evid=[]
        for nom,k in bands:
            assert k.any(),nom
            cf=ajuste(s[k],z[k])
            h0=cf[0]+s[k]*cf[1]
            evid.append(dict(tramo=nom,apoyo=self.clase(k),primer_ultimo_m=local([min(s[k]),max(s[k])]),coeficientes=cf.round(5),error_m=resumen(abs(h0-z[k])),
                          e_m=resumen(e[k]),mayor_hueco_m=round(np.diff(np.sort(s[k])).max(),4) if k.sum()>1 else None,altura_sobre_paralela_exterior=resumen(dz[k])))
        # Distancias, órdenes de retorno e intensidad para revisar los ajustes de cada franja.
        muestras=[]
        for name,k in bands:
            for i in np.flatnonzero(k)[np.argsort(s[k])]:
                muestras.append([name,*local([s[i],e[i],*self.xy[i],z[i]]).tolist(),int(h[i]),int(self.c[i]),int(self.r[i]),int(self.m[i])])
        return dict(largo_m=round(self.l,4),muestras=muestras,campos=['tramo','s_cp','e_cp','x','y','z','intensidad','clase','orden','total_pulso'],tramos=evid)
if __name__=='__main__':
    nube=Nube(sys.argv[1])
    pv=nube.pv37();pi,sel=nube.patio();mu=nube.cierre()
    d=dict(fecha='2026-12-14',origen=[437250,4572050,900],EPSG=25830,fichero='PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz',sha256='b3045b595c2072013df96e2b82339e80076faafc784068c0cbeb44eec6fb1af8',credito=leer('../Ajuste.json')['credito'],PV37=pv,PI03=pi,Cierre=mu,Testero=nube.testero())
    print('Apoyos visibles',[(p['id'],p['cp_se'].tolist(),p['clase2_distancia_m'])for p in pv['puntos']])
    print('Hueco',pv['hueco_8_08m2'])
    for a in pi['ajustes']:print(a['lado'],a['consulta']['n'],a['coeficientes'],a['reserva_65cm']['cuantiles_0_05_50_95_100'])
    for t in mu['tramos']:print(t['tramo'],t['apoyo']['n'],t['primer_ultimo_m'],t['coeficientes'],t['error_m']['cuantiles_0_05_50_95_100'])
    if '--guardar' in sys.argv:guardar('Contraste.json',d)
