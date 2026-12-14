"""San Bartolomé, separación de dos niveles de terreno.
Las secciones cada 1,25 m conservan el perímetro de la malla de la villa.
En su interior solo cambian la cota y posición de los vértices. La línea de
salto se infiere de los ecos de clase 2, sin mover el eje OSM.
"""
from datos import *
from relieve import evaluar,R,L,paso,calles
from envolvente import distancia3d
from scipy.optimize import least_squares
from shapely import LineString
import sys,csv
x0,x1,y0,y1=232.5,293.75,-58.75,-51.25
def puntos(origen):
    nube=leer_muestras(origen)
    q=nube[nube['clase']==2]
    q=q[np.maximum(abs(q['E']),abs(q['N']))>(L-9)*1000]
    control=np.random.default_rng(140409).random(len(q))<.1
    m=(q['E']>228000)&(q['E']<297000)&(q['N']>-61250)&(q['N']<-49000)
    p=np.column_stack([q[k][m] for k in ('E','N','Z')])*.001
    return p,control[m]
def linea(p):
    # La clasificación sale del tramo de la vía hacia el sur y de la
    # superficie hundida hacia el norte. El hueco varía con el barrido.
    x,y,z=p.T
    alSur=(y>=-58.5)&(y<=-55.6)
    u=p[alSur]
    d,idx=cKDTree(u[:,:1]).query(p[:,:1],25)
    nivel=np.median(u[idx,2],axis=1)
    diferencia=nivel-z
    t=(x>234.4)&(x<291.5)&(y>-56)&(y<-53.2)
    a=t&(abs(diferencia)<.24)
    b=t&(diferencia>.53)
    # Bisagra de margen suave. Los apoyos a ambos lados tienen el mismo peso.
    # En planta el cambio es suave, aunque no sea paralelo a la vía.
    def fun(c):
        def coste(m,s):
            d=(y[m]-np.polyval(c,(x[m]-263.)/29.))*s
            return np.maximum(.048+d,0)
        return np.r_[coste(a,1),coste(b,-1),c[0]*.4,c[1]*.08]
    r=least_squares(fun,[0,.36,-54.78],loss='soft_l1',f_scale=.025)
    return r.x,[int(a.sum()),int(b.sum())]
def cota_local(p,x,y):
    # Plano local robusto, con tope a la extrapolación en el remate.
    dx=p[:,0]-x;dy=p[:,1]-y
    dist=np.hypot(dx,1.27*dy)
    ids=np.argsort(dist)[:24]
    d=dist[ids]
    M=np.c_[np.ones(len(ids)),dx[ids],dy[ids]]
    w=np.exp(-np.square(d/(.94+d[0])))
    z=p[ids,2]
    valor=np.median(z[:10])
    e=z-valor
    for _ in range(5):
        h=w/(1+(e/.135)**2)
        A=M.T*h
        par=np.linalg.solve(A@M+np.diag([.0000001,.02,.08]),A@z)
        e=z-M@par
    return np.clip(par[0],min(z[:6])-.045,max(z[:6])+.045)
def construir(p,grilla):
    c,n=linea(p)
    quiebro=lambda x:np.polyval(c,(x-263)/29.)
    u=p[(p[:,1]<quiebro(p[:,0])-.05)&(p[:,1]>-59.2)]
    v=p[(p[:,1]>quiebro(p[:,0])+.055)&(p[:,1]<-51.2)&(p[:,0]>234.2)&(p[:,0]<292.8)]
    col=np.arange(x0,x1+.01,paso)
    filas=np.arange(y0,y1+.01,paso)
    original=np.stack(np.meshgrid(col,filas,indexing='ij'),axis=-1)
    g=original.reshape(-1,2)
    z=evaluar(grilla,g).reshape(original.shape[:2])
    s=np.insert(np.dstack((original,z)),3,np.dstack((original,z))[:,3],axis=1)
    for i,x in enumerate(col[1:-1],1):
        m=np.clip(min((x-x0)/2.5,(x1-x)/2.5),0,1)
        yy=quiebro(x)
        s[i,3:5,1]=yy+np.array([-.012,.012])
        # Frente norte de la franja. Un segundo corte, junto al lindero
        # abierto entre 0938 y 1019, aparece entre N -51,8 y -51,0. Se
        # acerca el último apoyo interior al borde de la plataforma alta.
        rampa=np.clip(min((x-250)/2.5,(265.-x)/1.75),0,1)
        s[i,6,1]+=.8*rampa
        for j in [1,2,3,4,5,6]:
            y=s[i,j,1]
            sup=j<=3
            f=cota_local(u if sup else v,x,y)
            if j in (1,6):
                a=.4*(1-rampa if j==6 else 1)
                f=f*(1-a)+a*s[i,j,2]
            s[i,j,2]=m*f+(1-m)*s[i,j,2]
    s=s.round(3)
    assert np.min(np.diff(s[1:-1,:,1],axis=1))>.0001
    # En ambos extremos el salto se cierra sobre la arista de la grilla.
    puntos=[];caras=[];indice=[]
    for i,r in enumerate(s):
        ids=[]
        for j,pt in enumerate(r):
            if j>0 and (pt==r[j-1]).all():ids.append(ids[-1])
            else:ids.append(len(puntos));puntos.append(pt)
        indice.append(ids)
        if i:
            a,b=indice[i-1:]
            for j in range(len(r)-1):
                for t in ((a[j],b[j],b[j+1]),(a[j],b[j+1],a[j+1])):
                    if len(set(t))==3:caras.append(t)
    puntos=np.array(puntos);caras=np.array(caras)
    tr=puntos[caras]
    area=np.linalg.det(tr[:,1:,:2]-tr[:,:1,:2])*.5
    assert min(area)>0 and abs(area.sum()-(x1-x0)*(y1-y0))<1e-8
    return s,puntos,caras,c,n
def dentro(p):
    x,y=p[:,:2].T
    return (x>=x0)&(x<=x1)&(y>=y0)&(y<=y1)
def localizar(s,xy):
    t=np.minimum(len(s)-2,np.floor((xy[:,0]-x0)/paso).astype(int))
    u=(xy[:,0]-x0)/paso-t
    a,b=s[t,:,1:],s[t+1,:,1:]
    nivel=a*(1-u[:,None,None])+b*u[:,None,None]
    j=np.clip(np.sum(xy[:,1,None]>nivel[:,:,0],axis=1)-1,0,s.shape[1]-2)
    i=np.arange(len(t))
    d=xy[:,1]-nivel[i,j,0]
    iz=a[i,j+1]-a[i,j];de=b[i,j+1]-b[i,j]
    dz=de[:,1]/np.maximum(.00001,de[:,0])*d
    arriba=d>de[:,0]*u
    delta=np.minimum(0,xy[:,1]-nivel[i,j+1,0])
    dz2=iz[:,1]/np.maximum(.00001,iz[:,0])*delta
    return np.where(arriba,nivel[i,j+1,1]+dz2,nivel[i,j,1]+dz)
def medir(s,Z,q,tris):
    d=cKDTree(calles()).query(q[:,:2])[0]
    cerca=d<1.6
    pre=evaluar(Z,q)-q[:,2]
    post=localizar(s,q[:,:2])-q[:,2]
    d3=distancia3d(tris,q)
    registro={}
    for nombre,m in [('todos',np.ones_like(cerca)),('a_1_6_m_del_eje',cerca),('a_50_cm_del_eje',d<.5)]:
        registro[nombre]=dict(antes=stats(abs(pre[m])),despues=stats(abs(post[m])),distancia_3d_m=stats(d3[m]),mayor_1_m_antes=int(sum(abs(pre[m])>1)),
          mayor_1_m_despues=int(sum(abs(post[m])>1)))
    return registro,np.c_[q+[437250,4572050,900],d,pre,post,d3]
def rasante(s,g):
    eje=LineString(next(v[2] for v in leer(base/'Calles_OSM.json') if str(v[-1])=='292662914'))
    a=np.array([eje.interpolate(float(k)).coords[0] for k in np.arange(0,eje.length,.10)])
    v=a[dentro(a)]
    def f(z):return stats(abs(np.diff(z)/.10))
    return dict(paso_m=.1,longitud_m=round((len(v)-1)*.1,1),pendiente_tramos_antes=f(evaluar(g,v)),pendiente_tramos_despues=f(localizar(s,v)))
def generar(origen,ensayo,final,dst):
    dst.mkdir(parents=True,exist_ok=True)
    p,test=puntos(origen)
    Z=np.load(ensayo/'Cotas.npy')*.01
    s,vc,tc,_,_=construir(p[~test],Z)
    res,det=medir(s,Z,p[test&dentro(p)],vc[tc])
    g=np.load(final/'Cotas.npy')*.01
    S,v,t,c,n=construir(p,g)
    B=S[1:-1,3].copy();B[:,1]=(S[1:-1,3,1]+S[1:-1,4,1])*.5
    z=S[1:-1,3,2]-S[1:-1,4,2]
    prueba=dict(entrada=sha(origen),osm=292662914,caja_m=[x0,x1,y0,y1],puntos_en_banda=len(p),ajuste_control=int((~test).sum()),prueba_dentro=rasante(s,Z),
        contraste=res,uso_final=rasante(S,g),clasificacion=n,coeficientes=c.round(7).tolist(),maximo_desnivel_m=round(float(max(z)),3),
        vertices=len(v),triangulos=len(t),aviso='La línea de salto separa ecos de terreno. Posición transversal, aparejo, barandilla y coronación pendientes de toma local. El contraste usa el mismo vuelo, con retornos reservados antes del ajuste.')
    print(json.dumps(prueba,ensure_ascii=False,indent=2))
    escribir(dst/'Secciones.json',prueba)
    malla=dict(x0=x0,x1=x1,y0=y0,y1=y1,paso=paso,col=S.tolist())
    (dst/'Bartolome.json').write_text(json.dumps(malla,separators=(',',':'))+'\n')
    for f,campos,R in [('Muestras','E N Z distancia_eje_m dz_antes dz_con_borde d3d',det),('Frente','x y cota_alta cota_baja salto_m',np.c_[B,S[1:-1,4,2],z])]:
        with (dst/(f+'.csv')).open('w',newline='',encoding='utf-8-sig')as out:
            w=csv.writer(out,delimiter=';');w.writerow(campos.split());w.writerows(R.round(4))
if __name__=='__main__':
    generar(*map(Path,sys.argv[1:5]))
