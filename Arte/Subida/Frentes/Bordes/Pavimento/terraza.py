"""Cotas de las dos superficies y arranque oriental de El Salvador.
La cartografía CP solo aporta un sistema horizontal de referencia.
Los dos planos de apoyo y el remate se ajustan por separado sobre los ecos del vuelo.
"""
from canal import *
from limites import read,local,CP
from shapely.geometry import Polygon
from scipy.spatial import cKDTree
import gzip,csv
P0=np.array([-56.868,42.0015])
def validar(archivo):
    v=read(archivo,'.cadastralparcel.gml',CP);coincidencias=[]
    for n in v.iterfind('.//{*}CadastralParcel'):
        p=np.array(local(n.find('.//{*}exterior//{*}posList').text)[:-1])
        j=np.argmin(norma(p-P0))
        if norma(p[j]-P0)>.0001:continue
        if not all(Polygon(p).covers(Polygon(M.huella(i)).centroid)for i in (394,395,396)):continue
        q=p[[(j-i)%len(p)for i in range(-1,4)]]
        assert norma(q[0]-[-60.2785,36.6215])<.0001
        coincidencias.append(q.round(4))
    assert len(coincidencias)==1
    return coincidencias[0]
def altura(s,e,nudos,params):
    return CubicSpline(nudos,params[:-1],bc_type='natural')(s)+e*params[-1]
def cantidad(k):return int(np.count_nonzero(k))
def ajuste(s,e,z,k,nudos,d=.025):
    X=np.column_stack([matriz(s[k],nudos),e[k]])
    p=minimo(X,z[k],d)
    return p
def q(v,n=4):return np.round(v,n)
def cortes(s,e,z,mask,nudos,f):
    u=np.arange(nudos[0],nudos[-1],1.)
    errores=[]
    movimientos=[]
    x=np.linspace(u[0],nudos[-1],len(u)*5+1)
    for i in u:
        dentro=mask&(s>=i)&(s<i+1.)
        if not dentro.any():continue
        k=mask&~dentro
        p=ajuste(s,e,z,k,nudos)
        r=z[dentro]-altura(s[dentro],e[dentro],nudos,p)
        dif=altura(x,0,nudos,p)-altura(x,0,nudos,f)
        errores.extend(r)
        movimientos.append([float(i),cantidad(dentro),float(np.max(abs(dif)))])
    return dict(error=errors(np.array(errores)),cambio_maximo_al_borde_m=q(np.array(movimientos)[:,-1].max()),en_s=q(np.array(movimientos)[np.argmax(np.array(movimientos)[:,-1]),0]))
def zona(s,e,z,mask,nudos):
    p=ajuste(s,e,z,mask,nudos)
    dz=z-altura(s,e,nudos,p)
    return dict(n=cantidad(mask),nudos_s_m=q(nudos,6),coeficientes_z_y_pendiente_transversal=q(p,6),error=errors(dz[mask]),al_omitir_un_metro=cortes(s,e,z,mask,nudos,p))
def params(mod):return mod['nudos_s_m'],mod['coeficientes_z_y_pendiente_transversal']
def extremo(g,v,j):
    z=v[g]
    return q(np.quantile(z,j)) if len(z)else None
def inicio(w,T):
    s=(w.xy-T.l[0])@T.t[0];e=-(w.xy-T.l[0])@T.n[0]
    est=np.arange(-6,5.)
    salida=[]
    for j in est:
        k=(s>=j)&(s<j+1)&(w.c==2)
        b=k&(e>=-1.55)&(e<-.66)
        a=k&(e>=.00)&(e<1.50)
        xy=T.xy(j+.5)
        so,eo=EJE.se(xy[None,:])
        Z1=extremo(b,w.z,.50);Z2=extremo(a,w.z,.50)
        salida.append(dict(s=float(j),xy_centro=q(xy),s_osm=q(so[0]),e_osm=q(eo[0]),n_interior=cantidad(b),n_exterior=cantidad(a),alta=Z1,baja=Z2,diferencia=q(Z1-Z2)if None not in [Z1,Z2]else None))
    return salida
class Terraza:
    def __init__(self,w,cp):
        self.w=w;self.c=cp
        self.T=T=Tramo(cp[1:-1])
        self.s,e=T.se(w.xy)
        self.e=-e
        self.L=T.s[-1]
        self.sector=(self.s>.1)&(self.s<self.L-.1)
        self.nudos=np.linspace(0.,self.L,13)
        self.interior=self.altos(-1.55,-.62,True)
        self.sup=zona(self.s,self.e,w.z,self.interior,self.nudos)
        self.dz=w.z-altura(self.s,self.e,*params(self.sup))
        self.pie=self.sector&(w.c==2)&(self.e>.42)&(self.e<1.95)&(self.dz< -1.1)
        self.candidatos=self.sector&(self.e>=-.12)&(self.e<=.46)&(w.r==1)&(self.dz>.22)&(self.dz<1.55)
        self.cuello=self.candidatos&(self.e>=-.06)&(self.e<=.35)&(self.dz>.32)&(self.dz<=.93)&(w.m==1)&(w.h>=3500)
    def altos(self,vmin,vmax,simple):
        return self.sector&(self.w.c==2)&(self.e>vmin)&(self.e<vmax)&((self.w.m==1)if simple else True)
    def caracterizar(self):
        w,T,s,e,dz=self.w,self.T,self.s,self.e,self.dz
        sectores=[(0.2,10.6,4),(18.,32.9,5),(36.,47.6,5)]
        bajos={};superior=[];corona=[]
        zsup=np.linspace(0,self.L,151)
        for vmin,vmax,multi,nt in [(-1.60,-.53,True,13),(-1.60,-.75,True,13),(-1.55,-.62,False,13),(-1.55,-.62,True,10),(-1.55,-.62,True,16)]:
            k=self.altos(vmin,vmax,multi)
            nudos=np.linspace(0,self.L,nt)
            p=ajuste(s,e,w.z,k,nudos)
            v=abs(altura(zsup,0.,*params(self.sup))-altura(zsup,0.,nudos,p))
            superior.append(dict(e=[vmin,vmax],solo_simples=multi,nudos=nt,n=cantidad(k),cambio_m=qs(v)))
        for i,(a,b,n)in enumerate(sectores):
            region=(s>=a)&(s<b)&self.pie
            modelo=zona(s,e,w.z,region,np.linspace(a,b,n))
            t=np.linspace(a,b,int((b-a)*5)+1)
            alto=altura(t,-1.,*params(self.sup));bajo=altura(t,1.,*params(modelo))
            diferencia=alto-bajo
            modelo.update(solo_simples=cantidad(region&(w.m==1)),perfiles_campos=['s','z_en_e_menos_1','z_en_e_mas_1','desnivel'],perfiles=q(np.c_[t,alto,bajo,diferencia]),desnivel_m=qs(diferencia))
            variantes=[]
            for mm,lo,hi in [(False,.55,1.70),(False,.45,1.5),(True,.42,1.95)]:
                k=region&(e>lo)&(e<hi)
                if mm:k=k&(w.m==1)
                if cantidad(k)<n*2:continue
                p=ajuste(s,e,w.z,k,np.linspace(a,b,n))
                d=altura(t,1.,np.linspace(a,b,n),p)-bajo
                variantes.append(dict(e=[lo,hi],solo_simples=mm,n=cantidad(k),cambio_en_e_1_m=qs(abs(d))))
            modelo.update(sensibilidad=variantes)
            bajos[i]=modelo
        casos=[]
        for a,b in [(0.,2.),(2.,10.),(10.,15.),(15.,21.),(21.,32.),(32.,40.),(40.,45.),(45.,47.6)]:
            k=(s>=a)&(s<b)&self.sector
            alto=k&(w.m==1)&(abs(dz)<.085)&(e>-.85)&(e<.1)
            bajo=k&self.pie
            rem=k&self.cuello
            salientes=k&self.candidatos&(dz>=1.)
            h=k&self.candidatos&(e<-.06)&(dz<.40)
            casos.append(dict(s=[a,b],extremo_interior_m=extremo(alto,e,.95),extremo_pie_m=extremo(bajo,e,.05),n_pie=cantidad(bajo),n_remate=cantidad(rem),remate_sobre_extrapolacion_m=qs(dz[rem])if rem.any()else None,
                remate_lateral_m=qs(e[rem])if rem.any()else None,
                salientes_campos=['s','e','sobre_cota_alta','intensidad','n_retornos'],salientes=q(np.column_stack([v[salientes]for v in [s,e,dz,w.h,w.m]])),n_resalte_interior=cantidad(h)))
        # El ajuste de la coronación solo usa pulsos simples. El espesor y la sección siguen abiertos.
        for a,b,n in [(2.,10.,4),(15.,39.8,7),(40.,45.2,3)]:
            k=self.cuello&(s>=a)&(s<b)
            nudos=np.linspace(a,b,n)
            f=zona(s,e,dz,k,nudos)
            f.update(posicion=[a,b],clases={int(j):cantidad(k&(w.c==j))for j in np.unique(w.c[k])},intensidad=qs(w.h[k]))
            t=np.linspace(a,b,int((b-a)*3)+1)
            alto=altura(t,.1,*params(self.sup))+altura(t,.1,*params(f))
            f.update(perfil_s_z_sobre_e_010=q(np.c_[t,alto]))
            corona.append(f)
        # Describir huecos de observación sin rellenarlos con cotas de la otra cara.
        def huecos(k):
            ord=np.sort(s[k]);t=np.where(np.diff(ord)>1.)[0]
            return [q([ord[j],ord[j+1],ord[j+1]-ord[j]])for j in t]
        # Comparación de los puntos de pantalla con los ejes y los niveles estimados.
        vistas={}
        for nombre,toma in json.loads((R/'Vistas.json').read_text()).items():
            for punto in toma['puntos']:
                if punto['pendiente_grados']<55:continue
                x,y,h=punto['xyz']
                uu,ee=T.se(np.array([[x,y]]));u=uu[0];e0=-ee[0]
                h1=altura(u,-1.,*params(self.sup))
                h2=None
                for a,b,k in sectores:
                    if a<=u<b:
                        h2=altura(u,1.,*params(bajos[sectores.index((a,b,k))]))
                vistas[nombre+'_'+punto['id']]=dict(xyz=[x,y,h],s=q(u),e=q(e0),plataforma_en_menos_un_metro=q(h1),pie_en_mas_un_metro=q(h2)if h2 is not None else None)
        return dict(sistema='ETRS89 / UTM 30N. Origen local 437250, 4572050 y cota 900. La abscisa S crece desde la esquina sureste al noroeste. E positiva hacia el exterior, a la derecha de la línea.',
            CP_firma=CP,CP_contexto=self.c,referencia=T.l,abscisas=q(T.s,6),arranque=inicio(w,T),
            plataforma=self.sup,variantes_alta=superior,pie=bajos,remate=corona,zonas=casos,
            intervalos_sin_eco_mayores_1m=dict(campos=['inicio','fin','longitud'],pie=huecos(self.pie),alta=huecos(self.interior),remate=huecos(self.cuello)),
            puntos_pantalla=vistas,credito='Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, INSPIRE CP, 21/08/2026. Producto derivado sin carácter oficial. © Colaboradores de OpenStreetMap, ODbL 1.0, eje 292662915 para situar el arranque.')
    def puntos(self):
        k=self.sector&(self.e>=-1.65)&(self.e<2.1)
        mask=np.select([self.interior,self.pie,self.cuello,self.candidatos],[1,2,3,4],0)
        with (R/'Terraza.csv.gz').open('wb')as salida:
            with gzip.GzipFile(filename='',fileobj=salida,mode='wb',mtime=0)as f:
                x=np.column_stack([self.s,self.e,self.w.z,self.dz,self.w.c,self.w.h,self.w.r,self.w.m,mask])[k]
                f.write(b's,e,z,delta_alta,clase,intensidad,retorno,total,grupo\n')
                for a,b,c,d,e,g,h,i,j in x:f.write(('%.4f,%.4f,%.4f,%.4f,%i,%i,%i,%i,%i\n'%(a,b,c,d,e,g,h,i,j)).encode())
if __name__=='__main__':
    m=Terraza(Nube(sys.argv[1]),validar(sys.argv[2]))
    v=m.caracterizar()
    for r in [v['plataforma'],*v['pie'].values(),*v['remate']]:
        print(r['n'],r['error'],r['al_omitir_un_metro'],r.get('desnivel_m',''))
    print(v['intervalos_sin_eco_mayores_1m'])
    for k,a in v['puntos_pantalla'].items():print(k,a)
    if '--guardar' in sys.argv:guardar('Terraza.json',v);m.puntos()
