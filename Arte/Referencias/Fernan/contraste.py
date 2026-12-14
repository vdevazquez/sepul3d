"""Control de la rasante de Fernán González con tres tomas.
Sin argumentos se usa el recorte centimétrico de la tercera cobertura incluido con el proyecto.
Con dos LAZ se coteja el vuelo original de 2025 y las dos pasadas de 2018.
"""
from rasante import *
import hashlib
from scipy.optimize import least_squares
from scipy.interpolate import LinearNDInterpolator
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def cargar(f,h):
    import laspy
    assert sha(f)==h
    bloques=[]
    with laspy.open(f) as r:
        for b in r.chunk_iterator(400000):
            x=np.asarray(b.x)-437250
            y=np.asarray(b.y)-4572050
            m=(abs(x+25)<19)&(abs(y-71)<21)&~np.asarray(b.withheld,dtype=bool)
            if not m.any():continue
            bloques.append(np.column_stack([x[m],y[m],np.asarray(b.z)[m]-900,np.asarray(b.classification)[m],np.asarray(b.gps_time)[m]]))
    return np.vstack(bloques)
def cm():
    f=P/'Arte/Nube/puntos.xyzc'
    n=f.stat().st_size//10
    pos=np.fromfile(f,dtype='<i2',count=3*n).reshape(3,n)
    x,y,z=np.cumsum(pos,axis=1,dtype=np.int64)*.01
    m=(abs(x+25)<19)&(abs(y-71)<21)
    c=np.fromfile(f,dtype='u1',offset=9*n,count=n)
    return np.column_stack([x[m],y[m],z[m],c[m]])
def local(x):return np.column_stack((uv(x[:,:2]),x[:,2:]))
def cifras(err):
    return dict(n=len(err),p05_p50_p95_m=np.round(np.percentile(err,[5,50,95]),5).tolist(),
                mediana_abs_m=round(float(np.median(abs(err))),5),p95_abs_m=round(float(np.percentile(abs(err),95)),5),
                extremo_abs_m=round(float(max(abs(err))),5))
def modelo(w):
    x,y,z=w[:,:3].T
    M=np.column_stack([x,y,np.ones_like(x),x*x,x*y])
    return least_squares(lambda p:M@p-z,np.linalg.lstsq(M,z,rcond=None)[0],loss='soft_l1',f_scale=.032).x
def estimar(w,p):
    x,y,z=w[:,:3].T
    return z-(p[0]*x+p[1]*y+p[2]+p[3]*x*x+p[4]*x*y)
def comprobar(vuelos):
    g,m,_=plan(bloques())
    assert json.loads(json.dumps(g))==leer(D/'Pie0571.json')
    vv=np.array(g['vertices'])
    h=LinearNDInterpolator(m,vv[:,2])
    out=dict(malla_sha256=sha(D/'Pie0571.json'),vuelos={},controles={})
    for label,datos,tipo in vuelos:
        w=local(datos)
        a,b,z,c=w[:,:4].T
        d=b-paso(a)
        contexto=(a>=0)&(a<=14.29)&np.isin(c,tipo)
        alto=contexto&(d> -2.30)&(d<-.36)
        inferior=contexto&(a>=1.55)&(d>.44)&(d<2.10)
        reg={}
        for k,cond in [('calle_alta',alto),('costado_bajo',inferior)]:
            trozo=w[cond]
            if not len(trozo): continue
            u,v,yz=trozo[:,:3].T
            antes=yz-base(u,v)
            luego=yz-h(xy(u,v))
            reg[k]=dict(original=cifras(antes),ensayo=cifras(luego))
        if label.startswith('2025') and tipo==[2]:
            vv=w[alto]
            refit=modelo(vv)
            out['ajuste_recalculado']=refit.tolist()
            if label.endswith('LAZ'):assert np.max(abs(refit-coef))<1e-6
            pred=[]
            for j in range(0,16,2):
                sel=(vv[:,0]>=j)&(vv[:,0]<j+2)
                if sel.any():pred.extend(estimar(vv[sel],modelo(vv[~sel])))
            out['controles']['reserva_sucesiva_2m']=cifras(np.asarray(pred))
        if tipo!=[3]:
            # Selección por cercanía al pretil. Es una lectura de apoyo, no un contraste independiente.
            delta=z-np.interp(a,newtr[:,0],newtr[:,2])
            r=(a>=0)&(a<=14.31)&(abs(d)<.58)&(abs(delta)<.40)&~np.isin(c,[7,12])
            reg['retornos_en_banda_de_coronacion']=cifras(delta[r])
            # Alturas del muro de la cancela. Las bandas se solapan en la esquina.
            lineas=np.array([[3.437,-.301],[4.475,2.709],[.067,4.514]])
            reg['recinto']=[]
            for p,q in zip(lineas,lineas[1:]):
                L=np.linalg.norm(q-p)
                t=(q-p)/L;normal=np.array([-t[1],t[0]])
                u=(w[:,:2]-p)@t;v=(w[:,:2]-p)@normal
                inside=(u>=0)&(u<=L)&(abs(v)<.68)&~np.isin(c,[7,12])&(z>87.31)&(z<87.91)
                reg['recinto'].append(dict(n=int(sum(inside)),p05_p50_p95_m=np.round(np.percentile(z[inside],[5,50,95]),4).tolist()))
        out['vuelos'][label]=reg
    return out
if __name__=='__main__':
    if len(sys.argv)>=3:
        h25=leer(P/'Arte/Precision/Teselas_2025.json')[0]['sha256']
        v=cargar(sys.argv[1],h25)
        anterior=cargar(sys.argv[2],'459f36d26eb48644b53defd12e322a8b109398cff7403ac629ce88ea81122900')
        opciones=[('2025-09-13 C2 LAZ',v,[2]),('2025-09-13 C3 LAZ',v,[3]),
            ('2018-08-15 C2 C11',anterior[anterior[:,4]<220e6],[2,11]),('2018-09-13 C2 C11',anterior[anterior[:,4]>220e6],[2,11])]
    else:
        v=cm();opciones=[('2025-09-13 C2 cm',v,[2]),('2025-09-13 C3 cm',v,[3])]
    r=comprobar(opciones)
    if len(sys.argv)>3:guardar(Path(sys.argv[3]),r)
    print(json.dumps(r,ensure_ascii=False,indent=1))
