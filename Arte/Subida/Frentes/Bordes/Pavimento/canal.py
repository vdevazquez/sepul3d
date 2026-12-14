"""Restitución geométrica transversal desde alturas de la pasada 7531.
No emplea píxeles de fotografías de calle ni convierte el desnivel en escalones.
"""
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from scipy.special import expit
from shapely.geometry import LineString,Polygon
import sys,json
from sitio import M,Nube,Tramo,leer,resumen,norma,guardar,R
EJE=Tramo(M.eje)
FIRME=Polygon(M.leer(R/'Firme_anterior.json')[0]['puntos'])
TRAMOS={'A':[52.,69.,-1.70,3.,.60],'B':[75.,87.,-1.00,3.40,1.10]}
def matriz(x,k):
    return CubicSpline(k,np.eye(len(k)),axis=0,bc_type='natural')(x)
def limites(s):
    v=LineString([EJE.xy(s,-8),EJE.xy(s,8)])
    g=FIRME.intersection(v)
    if g.geom_type=='MultiLineString':g=min(g.geoms,key=lambda j:j.distance(v.interpolate(8)))
    if g.is_empty:return np.array([np.nan,np.nan])
    return np.sort((np.array([g.coords[0],g.coords[-1]])-EJE.xy(s))@(EJE.xy(s,1.)-EJE.xy(s)))
def minimo(pred,y,f=.026):
    return least_squares(lambda p:pred@p-y,np.linalg.lstsq(pred,y,rcond=None)[0],loss='soft_l1',jac=lambda p:pred.copy(),f_scale=f).x
def errors(x):
    return dict(n=len(x),mediana_absoluta_m=round(float(np.median(abs(x))),5),p95_absoluto_m=round(float(np.quantile(abs(x),.95)),5),rmse_m=round(float(np.mean(x*x)**.5),5))
def qs(x):return np.round(np.quantile(x,[0,.05,.5,.95,1]),5)
class Datos:
    def __init__(self,w):
        self.w=w
        self.s,self.e=EJE.se(w.xy)
        self.dh=w.z-M.suelo(EJE.xy(self.s))
        self.primario=(w.c==2)&(w.h>=5200)&(abs(self.dh)<.4)
class Canal:
    def __init__(self,d,segmento,dz=1.38,dc=4.2,filtrar=None):
        self.d=d;self.segmento=segmento
        l,r,a,b,c=segmento
        mask=(d.s>=l)&(d.s<r)&(d.e>=a)&(d.e<b)
        self.idx=mask&(d.primario if filtrar is None else filtrar)
        self.s=d.s[self.idx];self.e=d.e[self.idx];self.z=d.w.z[self.idx]
        self.h=d.w.h[self.idx]
        k=np.linspace(l,r,max(3,int(np.ceil((r-l)/dz))+1))
        t=np.linspace(l,r,max(3,int(np.ceil((r-l)/dc))+1))
        self.k=k;self.t=t
        self.X=matriz(self.s,k);self.C=matriz(self.s,t)
        self.i=len(k);self.j=self.i+len(t)
        self.seg=np.linspace(l,r,int((r-l)*5)+1);self.m=matriz(self.seg,t)
        self.R=np.sqrt(1.e-5)
    def inicial(self):
        c=self.segmento[-1]
        q=self.z-.09*abs(self.e-c)
        return np.r_[np.linalg.lstsq(self.X,q,rcond=None)[0],np.full(len(self.t),c),.09,0.]
    def ajustar(self,sin=None,semilla=None):
        # z(s,e) = h(s) + b*|e-c(s)| + a*(e-c(s))
        con=np.ones(len(self.s),bool)if sin is None else ~sin
        X,C,y,e=self.X[con],self.C[con],self.z[con],self.e[con]
        def fun(p):
            x=e-C@p[self.i:self.j]
            return X@p[:self.i]+p[-2]*np.sqrt(x*x+1.e-5)+p[-1]*x-y
        def jac(p):
            x=e-C@p[self.i:self.j]
            a=np.sqrt(x*x+1.e-5)
            return np.column_stack((X,-(p[-2]*x/a+p[-1])[:,None]*C,a,x))
        ini=self.inicial()if semilla is None else semilla
        sol=least_squares(fun,ini,jac=jac,loss='soft_l1',f_scale=.025,max_nfev=170,xtol=1.e-10)
        assert sol.success
        return sol.x
    def curva(self,p):return self.m@p[self.i:self.j]
    def delta(self,p):return self.e-self.C@p[self.i:self.j]
    def residuos(self,p):
        x=self.delta(p)
        return self.z-(self.X@p[:self.i]+p[-2]*np.sqrt(x*x+1.e-5)+p[-1]*x)
    def plano(self,grado,sin=None):
        k=np.ones(len(self.s),bool)if sin is None else ~sin
        # Permitir que cambie el término lineal transversal con la distancia desde el Teatro.
        A=np.column_stack([self.X,self.C*self.e[:,None],*([self.e**2] if grado==2 else[])])
        return self.z-A@minimo(A[k],self.z[k])
    def pruebas(self,p):
        l,r,_,_,_=self.segmento
        centro=self.curva(p);d=self.delta(p);h=self.h
        fuera=[]
        pruebas=[]
        acumulado={k:[]for k in ['v','plano','cuadratica']}
        for a in np.arange(l,r,1.):pruebas.append(('metro',a,(self.s>=a)&(self.s<a+1)))
        for a in np.arange(-2.4,2.4,.4):pruebas.append(('banda',round(a,2),(d>=a)&(d<a+.4)))
        for etiqueta,a,b in [('lado_derecho',-3.,-.8),('lado_izquierdo',.8,3.),('centro',-.38,.38),('costado_derecho',-3.,-1.45),('costado_izquierdo',1.45,3.)]:
            pruebas.append((etiqueta,a,(d>=a)&(d<b)))
        pruebas.extend([('ecos_multiples',0.,self.d.w.m[self.idx]>1),('intensidad_menor_9000',9000.,h<9000),('intensidad_superior_13500',13500.,h>13500)])
        for tipo,x,k in pruebas:
            if k.sum()==0:continue
            pp=self.ajustar(k,p)
            dist=oscilacion=self.curva(pp)-centro
            err=self.residuos(pp)[k]
            if tipo=='metro':
                for id,y in [('v',err),('plano',self.plano(1,k)[k]),('cuadratica',self.plano(2,k)[k])]:acumulado[id].append(y)
            fuera.append(dict(retira=tipo,desde=round(float(x),3),n_fuera=int(k.sum()),pendientes=np.array([pp[-2]-pp[-1],pp[-2]+pp[-1]]).round(5),
               desplazamiento_centro_m=qs(abs(dist)),mayor_cambio_en_s_m=round(float(self.seg[np.argmax(abs(dist))]),3),
               error_prediccion=errors(err)))
        return fuera,{k:errors(np.concatenate(v))for k,v in acumulado.items()}
    def registro(self,p):
        e=self.curva(p);s=self.seg
        v=matriz(s,self.k)@p[:self.i]
        mas=np.array([limites(t)for t in s])
        ajustes=[]
        for dh,dc in [(1.0,3.3),(1.0,5.),(1.7,3.3),(1.7,5.),(2.,6.)]:
            otro=Canal(self.d,self.segmento,dh,dc);pp=otro.ajustar()
            ajustes.append(dict(nudos_longitudinal=round(float(np.diff(otro.k)[0]),4),nudos_transversal=round(float(np.diff(otro.t)[0]),4),
                    desplazamiento_linea_m=qs(abs(otro.curva(pp)-e)),residuos=errors(otro.residuos(pp))))
        fuera,prediccion=self.pruebas(p)
        n=len(p);r=self.residuos(p)
        resumen_omision={}
        for t in ['metro','banda']:
            h=np.array([f['desplazamiento_centro_m']for f in fuera if f['retira']==t]);resumen_omision[t]=dict(n=len(h),valor_maximo_absoluto_m=h[:,-1].max(),mayor_p95_m=h[:,-2].max())
        return dict(ventana=self.segmento,observaciones=len(self.s),pulsos_unicos=int((self.d.w.m[self.idx]==1).sum()),
            forma='Z(s,e) = h(s) + b por raíz de ((e − c(s))² + 0,00001) + a por (e − c(s)). Cúbicas naturales en altura y desplazamiento. Los datos se refieren a metros.',
            altura_nudos=self.k.round(7),altura_z=p[:self.i].round(7),centro_nudos=self.t.round(7),centro_e=p[self.i:self.j].round(7),b=round(p[-2],7),a=round(p[-1],7),pendiente_derecha_izquierda_pct=np.round(np.array([p[-2]-p[-1],p[-2]+p[-1]])*100,2),
            centro_percentiles_0_05_50_95_100_m=qs(e),anchura_mascara_es01_m=qs(mas[:,1]-mas[:,0]),desfase_centro_mascara_m=qs(e-mas.mean(axis=1)),
            muestras_campos=['estacion_s','lateral_e','x','y','z','lado_derecho_mascara_e','lado_izquierdo_mascara_e'],
            muestras=np.column_stack([s,e,EJE.xy(s,e),v,mas]).round(5),
            ajuste=dict(v=errors(r),plano=errors(self.plano(1)),cuadratica=errors(self.plano(2))),
            reserva_un_metro=prediccion,omision=resumen_omision,sensibilidad_nudos=ajustes,pruebas=fuera)
def generar(w):
    modelos={}
    d=Datos(w)
    for n,v in TRAMOS.items():
        a=Canal(d,v);p=a.ajustar();r=a.registro(p)
        modelos[n]=r
        print(n,r['observaciones'],r['centro_percentiles_0_05_50_95_100_m'],r['pendiente_derecha_izquierda_pct'],r['desfase_centro_mascara_m'])
        print(r['ajuste']);print(r['reserva_un_metro']);print(r['omision'])
        print('nudos',r['centro_e'],'máximo al cambiar el número de nudos',max(q['desplazamiento_linea_m'][-1] for q in r['sensibilidad_nudos']))
        for f in r['pruebas']:
            if f['retira']in ['lado_derecho','lado_izquierdo','centro','costado_derecho','costado_izquierdo']:
                print(f['retira'],f['n_fuera'],f['desplazamiento_centro_m'])
    return dict(criterio='Clase 2 de vuelo 2025, intensidad a partir de 5200, dentro de 40 cm de cota respecto a la rasante regular del eje. El ajuste usa las cotas originales de los ecos. Selección de sectores tras explorar la sección transversal. No se asigna anchura a la canaleta ni se infieren peldaños.',
       sistema='ETRS89 / UTM 30N. Coordenadas X, Y, Z respecto de (437250, 4572050, 900). E positiva hacia la izquierda en ascenso.',
       campos_ventana=['s_min','s_max','e_min','e_max','e_inicial'],series=modelos,creditos='Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © Colaboradores de OpenStreetMap ODbL 1.0 para el eje 292662915.')
if __name__=='__main__':
    d=generar(Nube(sys.argv[1]))
    if '--guardar'in sys.argv:guardar('Canal.json',d)
