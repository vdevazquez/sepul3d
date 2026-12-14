"""Lectura frontal y ocupación indicativa sobre los datos públicos, sin generar una colisión de motor.
Los originales 2025 y 2018 se pasan por línea de comandos. Con solo el recorte de juego se coteja la variante centimétrica de 2025.
"""
from pathlib import Path
import hashlib,json,sys,struct
import numpy as np
from shapely.geometry import Point,LineString,Polygon,MultiPoint
import shapely as sh
from scipy.optimize import least_squares
D=Path(__file__).resolve().parent
P=D.parents[2]
def leer(f):return json.loads(Path(f).read_text(encoding='utf-8'))
def guardar(f,z):Path(f).write_text(json.dumps(z,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def res(x):return np.round(x,6).tolist()
def r(x):return round(float(x),6)
def niveles(d):return dict(n=len(d),min_med_max_m=res(np.quantile(d,[0,.5,1])) if len(d) else None)
def nube(laz,huella,sector=(5,32,68,89)):
    x0,x1,y0,y1=sector
    import laspy
    assert sha(laz)==huella
    piezas=[]
    with laspy.open(laz) as lectura:
        for g in lectura.chunk_iterator(400000):
            x=np.asarray(g.x)-437250
            y=np.asarray(g.y)-4572050
            m=(x>x0)&(x<x1)&(y>y0)&(y<y1)&~np.asarray(g.withheld,bool)
            if not m.any():continue
            piezas.append(np.column_stack([x[m],y[m],np.asarray(g.z)[m]-900,np.asarray(g.classification)[m],
                np.asarray(g.gps_time)[m],np.asarray(g.return_number)[m],np.asarray(g.number_of_returns)[m],np.asarray(g.intensity)[m]]))
    return np.vstack(piezas)
def recorte(sector=(5,32,68,89)):
    x0,x1,y0,y1=sector
    f=P/'Arte/Nube/puntos.xyzc'
    n=f.stat().st_size//10
    x,y,z=np.cumsum(np.fromfile(f,dtype='<i2',count=3*n).reshape(3,n),axis=1,dtype=np.int64)*.01
    c=np.fromfile(f,dtype='u1',offset=9*n,count=n)
    m=(x>x0)&(x<x1)&(y>y0)&(y<y1)
    return np.column_stack([x[m],y[m],z[m],c[m]])
s=np.asarray(leer(P/'Arte/Nube/suelo2025.json'))
def suelo(x,y):
    i,j=(152.5-y)*2,(152.5+x)*2
    a,b=np.floor(i).astype(int),np.floor(j).astype(int)
    u,v=i-a,j-b
    return np.where(u+v<=1,(1-u-v)*s[a,b]+u*s[a+1,b]+v*s[a,b+1],
             (u+v-1)*s[a+1,b+1]+(1-u)*s[a,b+1]+(1-v)*s[a+1,b])
src=P/'BaseOriginal/Base_Sepulveda'
parts=leer(src/'Volumenes_Catastro.json')
vias=leer(src/'Calles_OSM.json')
A,B=np.array(parts[554][1][0])[[0,5]]
w=np.linalg.norm(B-A);t=(B-A)/w;n=t[[1,0]]*[1,-1]
def uv(q):return (q[:,:2]-A)@np.array([t,n]).T
def ocupacion(g,anterior):
    # Candidatos en el rellano ante el número 1. La plaza supera dos niveles.
    x,y,z,c=g[:,:4].T
    m=(x>9.65)&(x<12.3)&(y>74.7)&(y<77.99)
    dz=z-suelo(x,y)
    baja=g[m&(dz>.18)&(dz<.8)&(c==3)]
    alta=g[m&(dz>.90)&(c==4)]
    piso=g[m&(dz<.12)&(c==2)]
    otros=g[m&(dz<.16)&(c!=2)]
    H=MultiPoint(baja[:,:2]).convex_hull
    # Sensibilidad al vacío de muestreo. La extensión se acota por el C2 más próximo.
    dist=H.distance(MultiPoint(piso[:,:2]))
    poligonos={}
    for nombre,a in [('interior',0),('intermedio',dist*.50),('limite',max(0,dist-.001))]:
        h=H.buffer(a,join_style='mitre')
        aristas={meta[-1]:dict(via=via,hueco_m=r(h.distance(LineString(v)))) for via,_,v,*meta in vias if meta[-1]in ['31729919','32451172','32451179','222653968']}
        poligonos[nombre]=dict(puntos=res(h.exterior.coords[:-1]),area_m2=r(h.area),expansion_m=r(a),margen_suelo_m=r(h.distance(MultiPoint(piso[:,:2]))),ejes=aristas)
    d=dict(criterio='Envolventes de lectura. Los polígonos se excluyen del juego y de la colisión activa.',
        ventana_xy_m=[[9.65,74.7],[12.3,77.99]],diferencia_sobre_rejilla_m=dict(C3=[.18,.8],C4_min=.90,C2_max=.12),
        z_base=niveles(baja[:,2]),z_superior=niveles(alta[:,2]),z_calle=niveles(piso[:,2]),hueco_calle_m=r(dist),
        superiores_interiores=int(sum(H.covers(Point(v))for v in alta[:,:2])),
        comprobacion_alta=dict(criterio='Prisma de prueba sobre cinco pulsos, sin reproducir el objeto',puntos=res(MultiPoint(alta[:,:2]).convex_hull.buffer(.15,quad_segs=3).exterior.coords[:-1])) ,
        residuales=len(otros),hueco_residuales_m=r(H.distance(MultiPoint(otros[:,:2]))),
        base_z_min_por_calle=r(min(piso[:,2])),base_z_max_por_C3=r(max(baja[:,2])),cota_maxima_C4=r(max(alta[:,2])),
        reserva_observacional=poligonos)
    if anterior is not None:
        m=sh.contains_xy(H.buffer(.075),*anterior[:,:2].T)
        j=anterior[m];e=j[:,2]-suelo(*j[:,:2].T)
        d['2018']=dict(n=len(j),por_encima_de_18cm=int(sum(e>.18)),diferencia_rejilla=niveles(e))
    return d
def campanas(args,sector=(5,32,68,89)):
    if len(args)>=2:
        p=leer(P/'Arte/Precision/Teselas_2025.json')[0]['sha256']
        h=nube(args[0],p,sector)
        y=nube(args[1],'459f36d26eb48644b53defd12e322a8b109398cff7403ac629ce88ea81122900',sector)
        return h,y,dict(origen='LAZ',sha256_2025=p,sha256_2018=sha(args[1]))
    return recorte(sector),None,dict(origen='Centimétrico del proyecto',sha256_2025=sha(P/'Arte/Nube/puntos.xyzc'))
def programa(args):
    h,y,out=campanas(args)
    out.update(sistema='EPSG 25830. Sumar [437250,4572050,900] m a las posiciones locales.',huella_rejilla=sha(P/'Arte/Nube/suelo2025.json'),ocupacion=ocupacion(h,y))
    return out
if __name__=='__main__':
    if len(sys.argv) not in (1,2,4):raise SystemExit('Uso: python base.py [437_4573.laz 436_4574.laz] [verificacion.json]')
    data=programa(sys.argv[1:])
    if len(sys.argv)>1:guardar(sys.argv[-1],data)
    else:print(json.dumps(data,ensure_ascii=False,indent=1))
