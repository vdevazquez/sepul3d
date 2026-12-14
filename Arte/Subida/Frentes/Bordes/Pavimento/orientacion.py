"""Comprobar la orientación de las secciones con varias escalas de suavizado SOLO para medir.
Los centros de traza se devuelven al eje original mediante intersección con sus normales.
"""
from bordes import *
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from shapely.geometry import Point
def unit(v):
    return v/np.maximum(norma(v)[:,None],1.e-12)
class EjeAux:
    def __init__(self,radio):
        self.radio=radio
        self.u=np.linspace(-6,99,2101)
        ruta=EJE.xy(self.u)
        if radio>0:
            ruta=gaussian_filter1d(ruta,radio/.05,axis=0,mode='nearest')
        self.func=CubicSpline(self.u,ruta)
        self.centro=cKDTree(ruta)
    def t(self,s):return unit(self.func(s,1))
    def plano(self,s,e):
        return self.func(s)+self.t(s)[:,::-1]*[-1.,1.]*e[:,None]
    def coords(self,q):
        if self.radio==0:return EJE.se(q)
        p=self.u[self.centro.query(q)[1]]
        for _ in range(2):
            r=q-self.func(p);T=self.func(p,1);v=self.func(p,2)
            p+=np.clip(np.sum(r*T,axis=1)/np.maximum(.12,np.sum(T*T-v*r,axis=1)),-.25,.25)
        e=np.sum((q-self.func(p))*self.t(p)[:,::-1]*[-1.,1.],axis=1)
        return p,e
    def corte(self,f,e):
        xy=self.plano(f.seg,e);linea=LineString(xy)
        out=[]
        for ss in f.seg:
            v=LineString([EJE.xy(ss,-6),EJE.xy(ss,6)])
            p=linea.intersection(v)
            if p.is_empty:out.append(np.nan);continue
            if p.geom_type!='Point':
                p=min(p.geoms,key=lambda x:x.distance(v.interpolate(6)))
            out.append(float((np.array(p.coords[0])-EJE.xy(ss))@(EJE.xy(ss,1.)-EJE.xy(ss))))
        return np.array(out)
class Muestra(Datos):
    def __init__(self,w,radio):
        self.w=w;self.axis=EjeAux(radio)
        self.s,self.e=self.axis.coords(w.xy)
        # La ventana de control sigue el eje auxiliar. El ajuste solo emplea los puntos del vuelo.
        self.dh=w.z-M.suelo(self.axis.func(self.s))
        self.primario=(w.c==2)&(w.h>=5200)&(abs(self.dh)<.4)
def probar(w):
    regiones={
       'paso_plaza':[25.,38.5,-1.45,3.40,.95],
       'codo':[35.,48.,-2.35,2.,-.30],
       'salida':[42.,56.,-2.25,2.55,.0],
       'recta':[52.,69.,-1.70,3.,.60],
       'curva_alta':[63.,82.,-1.72,3.15,.63],
       'abside':[75.,87.,-1.,3.40,1.10],
       'plataforma':[84.,91.,-1.15,3.45,1.15]}
    resultado={k:dict(ventana=v,ensayos=[])for k,v in regiones.items()}
    for radio in [0.,1.2,2.5,4.5]:
        d=Muestra(w,radio)
        for n,seg in regiones.items():
            f=Franjas(d,seg,dz=1.50,dc=3.25)
            try:p=f.ajustar()
            except AssertionError:
                resultado[n]['ensayos'].append(dict(radio_m=radio,n=len(f.e),incidencia='No converge el ajuste base. Sin propuesta.'))
                continue
            q,e=f.cuadratica()
            pb,ct,r=f.radial(p,.25,bordes=True)
            # El arrastre del eje suavizado se elimina al medir en la normal original.
            metros=f.seg[(f.seg%1.<1.e-7)&(f.seg>seg[0]+1.00)&(f.seg<seg[1]-1.00)]
            v=f.curva(p)
            mask=(f.seg>seg[0]+1.)&(f.seg<seg[1]-1.)
            reserva=[];fallos=[]
            for u in np.arange(seg[0],seg[1],1.):
                k=(f.s>=u)&(f.s<u+1)
                try:x=f.ajustar(k)
                except AssertionError:
                    fallos.append(float(u))
                    continue
                reserva.append(abs(f.curva(x)-v))
            cambios=np.max(reserva,axis=0)
            proy=np.column_stack([d.axis.corte(f,t)for t in [v,q,ct,ct-pb[-2],ct+pb[-1]]])
            valid=mask&np.isfinite(proy).all(axis=1)
            lineas=np.column_stack((f.seg[valid],proy[valid],cambios[valid])).round(5)
            h=dict(radio_m=radio,n=len(f.e),omisiones_sin_convergencia=fallos,rmse_v_m=errors(f.residuos(p))['rmse_m'],rmse_cuadratica_m=errors(e)['rmse_m'],
                rmse_laterales_m=errors(r)['rmse_m'],anchura_seccion_m=round(float(sum(pb[-2:])),4),cambios_verticales_cm=(pb[-4:-2]*100).round(2),
                pendientes_centro_pct=np.array([(p[-2]-p[-1])*100,(p[-2]+p[-1])*100]).round(2),
                diferencia_v_cuadratica_m=qs(abs(v[mask]-q[mask])),variacion_al_retirar_un_metro_m=qs(cambios[mask]),lineas=lineas)
            resultado[n]['ensayos'].append(h)
            print(radio,n,len(f.e),h['pendientes_centro_pct'],h['anchura_seccion_m'],h['cambios_verticales_cm'],h['diferencia_v_cuadratica_m'][2],h['variacion_al_retirar_un_metro_m'][-1],flush=True)
    return dict(referencia='Orientación de las secciones para el contraste. El eje OSM y las cotas del juego quedan intactos. La dirección de referencia es la de una convolución gaussiana sobre puntos del eje a cada 5 cm. Las líneas calculadas se expresan sobre las normales del eje original.',
        lineas_campos=['s','e_fondo_v','e_fondo_cuadratica','e_fondo_con_bandas','e_lado_derecho','e_lado_izquierdo','maximo_cambio_fondo_v_retirando_un_metro'],sectores=resultado)
if __name__=='__main__':
    d=probar(Nube(sys.argv[1]))
    if '--guardar'in sys.argv:guardar('Orientacion.json',d)
