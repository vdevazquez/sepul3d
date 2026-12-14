"""Contraste de faldones en 0542 con LiDAR de 2025, en XY del Catastro.
Las aristas exteriores son las del parcelario de trabajo. Se añade solo el vuelo.
La superficie del faldón inferior se mantiene donde se adosa al volumen alto 0539.
Uso: python faldones.py <tesela_437_4573.laz>
"""
from pathlib import Path
from collections import Counter
import math,sys,hashlib,json
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import shapely as sh
from shapely.ops import split
sys.dont_write_bytecode=True
from control import geom,aqui,leer,archivo,rango,triangulos,corte_vertical
D=np.array(leer(aqui.parents[2]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')[542][1][0])
V=sh.Polygon(D)
P=geom/'Planeamiento'
# Aproximaciones iniciales identificadas sobre perfiles de orientación. Los
# dos últimos faldones tocan las dos direcciones de muro del lateral oriental.
inicio=np.array([[.26,-.25,91.6],[-.27,.32,86.67],[.13,.22,89.0],[-.19,.24,89.46],[-.16,.16,89.20]])
def clase(q,p):
    A=valores(q,p)
    v=altura(A)
    return np.argmin(abs(A-v[:,None]),axis=1)
def valores(q,p):
    return np.c_[q[:,0]-33,q[:,1]+27,np.ones(len(q))]@p.T
def altura(A):
    return np.minimum(A[:,0],np.maximum(A[:,1],np.min(A[:,2:],axis=1)))
def elev(q,p):return altura(valores(q,p))
def ajustar(q,n=5):
    def resid(par):
        # Compatibilidad de las cotas en el vértice entre los dos últimos
        # paños. No se supone un valor absoluto en el punto sin retornos.
        p=par.reshape((n,3))
        d=elev(q,p)-q[:,2]
        if n==4:return d
        z=valores(D[30:31],p)[0][3:5]
        return np.r_[d,10*(z[0]-z[1])]
    r=least_squares(resid,inicio[:n].ravel(),loss='soft_l1',f_scale=.025)
    assert r.success
    return r.x.reshape(n,3)
def muestra(p):
    near=p[(p[:,0]>16)&(p[:,0]<48)&(p[:,1]>-33)&(p[:,1]<-19)]
    en=near[sh.contains_xy(V,near[:,0],near[:,1])]
    q=en[(en[:,2]>87.49)&(en[:,2]<90.)]
    return en,q[np.lexsort(q[:,:3].T)]
def contrastar(q,n):
    p=ajustar(q,n)
    idx=clase(q,p)
    ext=elev(q,p)-q[:,2]
    ensayos={}
    for lado in [1,2]:
        celda=np.floor(q[:,:2]/lado).astype(int)
        grupo=(celda[:,0]*3+celda[:,1]*2)%5
        pendientes=[];res=np.zeros_like(ext)
        for k in range(5):
            oculto=(grupo==k)
            b=ajustar(q[~oculto],n)
            pendientes.append(b)
            res[oculto]=elev(q[oculto],b)-q[oculto,2]
        vm=np.array([elev(D,b)for b in pendientes])
        ensayos[str(lado)]=dict(n=[int(np.sum(grupo==k))for k in range(5)],errores_abs_m=rango(abs(res)),sobre_025_m=int(np.sum(abs(res)>.25)),
            amplitud_cota_entre_cinco_ajustes_m=rango(np.ptp(vm,axis=0)))
    return p,dict(planos=p.round(8).tolist(),n=len(q),n_por_faldon=np.bincount(idx,minlength=n).tolist(),
        pendientes_pct=(100*np.linalg.norm(p[:,:2],axis=1)).round(2).tolist(),errores_abs_m=rango(abs(ext)),sobre_025_m=int(np.sum(abs(ext)>.25)),
        mayores_residuos_xyz_m=q[abs(ext)>.25,:3].round(4).tolist(),reserva_por_celda_m=ensayos)
def testigos(q):
    # Muestreo de área en cuadrícula local de 10 cm. Se discrimina la proyección
    # de la construcción superior, de la parte expuesta a la vista cenital.
    x,y=np.meshgrid(np.arange(16.05,48.,.10),np.arange(-32.95,-19.,.10))
    dentro=sh.contains_xy(V,x,y)
    xy=np.c_[x[dentro],y[dentro]]
    alt,sha=triangulos(P/'Castillo29C.glb')
    t=alt[(np.max(alt[:,:,2],axis=1)>90.)&(np.max(alt[:,:,0],axis=1)>16.)&(np.min(alt[:,:,1],axis=1)<-19.)]
    z=corte_vertical(t,xy)
    por_encima=z>90.
    d=cKDTree(q[:,:2]).query(xy)[0]
    def area(g):
        return dict(n=int(g.sum()),area_m2=round(float(g.sum())*.01,2),hasta_un_metro_m2=round(float((g&(d<=1.)).sum())*.01,2),
            de_uno_a_dos_m2=round(float((g&(d>1.)&(d<=2.)).sum())*.01,2),mas_de_dos_m2=round(float((g&(d>2.)).sum())*.01,2),distancia_al_mas_cercano_m=rango(d[g]))
    z0=xy[~por_encima];dd=d[~por_encima]
    c0=np.argmax(dd)
    return dict(paso_m=.1,area_DGC_m2=round(V.area,5),expuesta=area(~por_encima),bajo_Castillo=area(por_encima),sha256_Castillo=sha,
                centro_muestra_expuesta_menos_proxima_xy_m=z0[c0].round(4).tolist())
def xyzS(v):return [round(float(i),6)for i in v]
def aleros():
    # Frente del cuerpo bajo. En 33 se respeta el encuentro con el alero de 0541.
    fin=[(34,33,.201,87.988,87.988),(33,32,.201,87.998,87.998),(32,31,.201,87.961,87.961),
         (31,30,.194,87.960,87.800),(30,29,.162,87.800,87.851)]
    a=[]
    for i,j,d,h,k in fin:
        o=D[i];v=D[j]-o;l=np.linalg.norm(v);t=v/l;n=np.r_[t[1],-t[0]]
        a.append((o,t,n,l,d,h,k))
    return a
L=aleros()
def punto_eje(v):return v[0]+v[4]*v[2]
def perimetro():
    q=[punto_eje(L[0])]
    for a,b in zip(L,L[1:]):
        x=np.linalg.solve(np.stack([a[1],-b[1]],axis=1),punto_eje(b)-punto_eje(a))
        q.append(punto_eje(a)+x[0]*a[1])
    q.append(punto_eje(L[-1])+L[-1][1]*L[-1][3])
    return sh.Polygon(np.vstack((D[:30],q[::-1],D[34:])))
F=perimetro()
assert F.is_valid and F.contains(V)
def recortar(p):
    # Dividir primero en la intersección exacta de planos y unir las celdas que
    # pertenecen al mismo faldón. Se mantienen las limas y las aristas de DGC.
    partes=[F]
    for i in range(len(p)):
        for j in range(i):
            a=p[i]-p[j];n=a[:2];v=np.array([n[1],-n[0]])/np.linalg.norm(n)
            u=np.array([33,-27])-a[2]*n/(n@n)
            recta=sh.LineString([u-100*v,u+100*v])
            partes=[h for g in partes for h in split(g,recta).geoms if h.area>1.e-7]
    clas=clase(np.array([g.representative_point().coords[0]for g in partes]),p)
    a=[]
    for j in range(len(p)):
        g=sh.union_all([g for g,i in zip(partes,clas)if i==j],grid_size=.00001)
        a.append(g.simplify(.00002, preserve_topology=True))
    return a
def valores541():
    # Cortes de geometría sobre el límite común con 541. Usar vértices publicados.
    t,sha=triangulos(geom/'Techos/Casco_2025.glb')
    s=t.reshape((-1,3))
    o=D[0];u=D[34]-o;u=u/np.linalg.norm(u)
    e=s[:,:2]-o
    r=np.c_[e@u,e@np.r_[-u[1],u[0]],s[:,2]]
    z=np.unique(r[(abs(r[:,1])<.00005)&(r[:,0]>=-.0001)&(r[:,0]<=6.8555)&(r[:,2]>84.)][:,[0,2]].round(5),axis=0)
    assert len(z)>=4
    return z,sha
def ajustar_bordes(q,p,r,detalle=False):
    # La teja efectiva sube ligeramente con respecto a la base del faldón de fondo.
    # Unión gradual con el canalón existente y con los retornos de Casco_2025.
    Z=elev(q,p)
    N=0.*Z;S=0.*Z
    for o,t,n,l,v,h,k in L:
        u=(q-o)@t
        d=(q-o)@n
        fuera=np.maximum.reduce([0*u,-u,u-l])
        w=np.maximum(0,1.-np.hypot(d-v,fuera)/(.32 if detalle else .77))**1.5
        yy=q+(v-d)[:,None]*n
        dZ=(h+(k-h)*np.clip(u/l,0,1))-elev(yy,p)
        S+=w*np.clip(dZ,-.20,.20)
        N+=w
    Z+=S/np.maximum(N,1)
    o=D[0];t=D[34]-o;T=t/np.linalg.norm(t);n=np.r_[-T[1],T[0]]
    u=(q-o)@T;v=(q-o)@n
    w=np.maximum(0,1.-abs(v)/.46)**2
    normal=elev(q-v[:,None]*n,p)
    if detalle:
        # Alinear la cara de apoyo occidental con la de 0541. Los 16 cm
        # iniciales, a menor cota que la cubierta plana de referencia, exigen
        # una transición en el espesor de la propia teja.
        w*=np.clip((u+.32)/.32,0,1)*np.clip((r[-1,0]+.12-u)/.12,0,1)
        Z+=w*(np.interp(u,r[:,0],r[:,1])+.015-Z)
        return np.maximum(Z,87.677)
    Z+=w*np.clip(np.interp(u,r[:,0],r[:,1])-normal,-.33,.18)
    return np.maximum(Z,87.702)
def transversal(distancia):
    # Paralela continua a la cara del muro. Incluye los encuentros a inglete.
    q=[L[0][0]+L[0][2]*distancia-.52*L[0][1]]
    for (a,u,n,*_),(b,v,m,*_) in zip(L,L[1:]):
        x=np.linalg.solve(np.stack([u,-v],axis=1),b-a+distancia*(m-n))
        q.append(a+n*distancia+u*x[0])
    a,u,n,l,*_=L[-1]
    q.append(a+n*distancia+u*(l+.52))
    return sh.LineString(q)
def detalle_aleros(G):
    for d in [-.025,-.185]:
        r=transversal(d)
        G=[h for g in G for h in split(g,r).geoms if h.area>1.e-7]
    return G
def triangulacion(G,p,r,detalle=False):
    # Contorno compartido y unión de las limas. El lado mayor de las caras
    # se subdivide sin dejar extremos libres en el interior de la malla.
    vert=[];idx={}
    def indice(x,y):
        k=round(x,5),round(y,5)
        if k not in idx:idx[k]=len(vert);vert.append(k)
        return idx[k]
    faces=[]
    if detalle:
        # Incluir los tres cambios de inclinación del borde común.
        siguiente=D[0]+(D[34]-D[0])*r[1:-1,:1]/r[-1,0]
        G=detalle_aleros(G)
    for g in G:
        assert g.geom_type=='Polygon' and len(g.interiors)==0
        q=np.array(g.exterior.coords)[:,:2]
        contour=[]
        for a,b in zip(q[:-1],q[1:]):
            ab=b-a
            n=max(1,int(np.ceil(np.linalg.norm(ab)/(1.11 if detalle else .875))))
            pasos=[t/n for t in range(n)]
            if detalle:
                for v in siguiente:
                    u=np.dot(v-a,ab)/np.dot(ab,ab)
                    if 0.<u<1. and np.linalg.norm(a+ab*u-v)<.00001:pasos.append(u)
            contour.extend([a+ab*t for t in sorted(pasos)])
        s=sh.Polygon(contour)
        for t in sh.constrained_delaunay_triangles(s).geoms:
            tri=[indice(*v)for v in t.exterior.coords[:-1]]
            if not t.exterior.is_ccw:tri.reverse()
            faces.append(tri)
    def unico(t):
        return [tuple(sorted((t[j],t[j-1])))for j in range(3)]
    def claves():
        counts=Counter(k for t in faces for k in unico(t))
        assert max(counts.values())==2
        return counts
    for _ in range(60):
        # Dividir un lado por cara y actualizar su vecino en la misma ronda.
        V0=np.array(vert)
        previo=claves()
        libres=[];ocupado=set()
        conexion={k:[]for k in previo}
        for j,t in enumerate(faces):
            for k in unico(t):conexion[k].append(j)
        for (u,v),nm in sorted(conexion.items(),key=lambda z:-np.linalg.norm(V0[z[0][0]]-V0[z[0][1]])):
            if np.linalg.norm(V0[u]-V0[v])<(1.365 if detalle else 1.17):break
            if any(j in ocupado for j in nm):continue
            w=indice(*((V0[u]+V0[v])/2))
            for j in nm:
                f=faces[j]
                a,b=(u,v)if f[(f.index(u)+1)%3]==v else (v,u)
                c=next(i for i in f if i not in (u,v))
                faces[j]=[a,w,c];libres.append([w,b,c])
                ocupado.add(j)
        if not libres:break
        faces.extend(libres)
    qq=np.array(vert)
    contours=[e for e,v in claves().items()if v==1]
    direct=[(f[j-1],f[j])for f in faces for j in range(3)if tuple(sorted((f[j-1],f[j])))in contours]
    long=sum(np.linalg.norm(qq[a]-qq[b])for a,b in direct)
    assert abs(long-F.length)<.001,(long,F.length)
    pts=np.c_[qq,ajustar_bordes(qq,p,r,detalle)-.031]
    a,b,c=qq[np.array(faces)].transpose((1,0,2))
    area=((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])*.5
    assert min(area)>1.e-7 and abs(sum(area)-F.area)<.001
    malla=dict(puntos=pts.round(6).tolist(),limite=direct,tri=faces)
    if detalle:
        line=transversal(-.025)
        proximidad=sh.distance(line,sh.points(qq))
        # Donde la visera sale del muro se adelgaza hasta llegar al canalón.
        # Dos aros de aristas fijan la zona de transición dentro de la pared.
        distancia=np.where(sh.contains_xy(V,*qq.T)|(proximidad>.36),proximidad,0.)
        w=np.maximum(0.,1.-distancia/.15)
        fondo=np.minimum(87.37*(1.-w)+(pts[:,2]-.047)*w,pts[:,2]-.042)
        # Comprobar también el inglete del ángulo del reloj. La distancia a
        # la paralela interior allí supera el vuelo perpendicular de los paños.
        salida=~sh.contains_xy(V.buffer(.00003),*qq.T)
        assert np.all(fondo[salida]>87.49) and not np.any(fondo>88.04)
        malla.update(fondo=fondo.round(6).tolist())
    return malla
def segmentos(g):
    if g.geom_type=='LineString':
        if g.length>.038:yield g
    elif hasattr(g,'geoms'):
        for c in g.geoms:yield from segmentos(c)
def teja(G,p,r,detalle=False):
    # La dirección del canal se obtiene por la pendiente de cada plano.
    # La anchura de las hileras y el radio no están levantados.
    las=[]
    for i,g in enumerate(G):
        n=p[i,:2].copy();n/=np.linalg.norm(n)
        t=np.r_[n[1],-n[0]]
        v=np.asarray(g.exterior.coords)
        x=v@t;y=v@n
        a,b=float(min(x)),float(max(x))
        nfilas=max(1,round((b-a)/.201))
        for x in np.linspace(a,b,nfilas,endpoint=False)+(b-a)*.5/nfilas:
            linea=sh.LineString([t*x+n*(min(y)-2),t*x+n*(max(y)+2)])
            for tr in segmentos(g.intersection(linea)):
                P=np.array(tr.coords)[[0,-1]]
                if np.linalg.norm(P[1]-P[0])<.09:continue
                q=np.linspace(P[0],P[1],17)
                z=ajustar_bordes(q,p,r,detalle)-.026
                line=np.c_[q,z]
                ids=[0,len(line)-1]
                # Introducir una articulación si la cota corregida del extremo lo exige.
                for k in range(4):
                    err=np.abs(z-np.interp(np.arange(len(z)),ids,z[ids]))
                    if max(err)<.047:break
                    ids=sorted(ids+[int(np.argmax(err))])
                las.append(dict(tramo=i,puntos=line[ids].round(5).tolist()))
    bordes=[]
    for i,g in enumerate(G):
        for j,a in enumerate(G[:i]):
            if i==4 and j==3:continue
            for parte in segmentos(g.intersection(a)):
                if parte.length<.23:continue
                q=np.array(parte.coords)
                z=ajustar_bordes(q,p,r,detalle)
                bordes.append(dict(planos=[i,j],puntos=np.c_[q,z].round(5).tolist()))
    return dict(hileras=las,encuentros=bordes)
def demostrar(datos,detalle=False):
    en,q=muestra(datos)
    z4,k4=contrastar(q,4);z5,k5=contrastar(q,5)
    resp=testigos(q)
    pa=recortar(z5)
    R,h=valores541()
    print('Referencia oeste',R.round(4))
    f=triangulacion(pa,z5,R,detalle)
    forma=teja(pa,z5,R,detalle)
    total=sum(len(l['puntos'])-1 for l in forma['hileras'])
    print('Puntos, triángulos, aristas, hileras, segmentos, limas',len(f['puntos']),len(f['tri']),len(f['limite']),len(forma['hileras']),total,len(forma['encuentros']))
    control=dict(origen='Metros en ETRS89/UTM30N con traslación de la base. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © Dirección General del Catastro, producto derivado sin carácter oficial.',
        formula='Z = mín(A, máx(B, mín(C,D,E))), omitir E en el primer ajuste. Cada plano es a·(x−33) + b·(y+27) + c. Errores medidos sobre la superficie de ajuste sin hileras y antes del enlace suave con canalones.',
        valores='Series de cuatro cifras en orden mínimo, mediana, percentil 95 y máximo. Las ventanas de reserva son grupos de celdas según (3·i+2·j) módulo 5. Se usan todas las clases de vuelo.',
        eco=len(en),n=len(q),n_altos=int(np.sum(en[:,2]>=90)),n_bajos=int(np.sum(en[:,2]<=87.49)),cuatro=k4,cinco=k5,cobertura=resp,area_m2=round(F.area,6),faldones_m2=[round(float(g.area),6)for g in pa],limite_541=R.tolist(),sha256_casco=h)
    if not detalle:
        (aqui/'Ajuste_542.json').write_text(json.dumps(control,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    else:
        assert control==leer(aqui/'Ajuste_542.json')
    data=dict(cuerpo=f,**forma)
    path=aqui/('Perfiles_542D.json'if detalle else 'Perfiles_542.json')
    if path.exists():
        # GEOS puede enumerar los mismos triángulos en otro orden. Para que el
        # material de cada cara sea reproducible, conservar solo una permutación
        # existente que coincida en cada punto y en toda cara, con su orientación.
        previo=leer(path)['cuerpo']
        def conjunto(cuerpo,k):
            puntos=cuerpo['puntos']
            if k=='puntos':return Counter(map(tuple,puntos))
            if k=='limite':return Counter(tuple(sorted(tuple(puntos[i])for i in l))for l in cuerpo[k])
            def canonica(l):
                t=tuple(tuple(puntos[i])for i in l)
                return min(t[j:]+t[:j]for j in range(3))
            return Counter(map(canonica,cuerpo[k]))
        if all(conjunto(f,n)==conjunto(previo,n)for n in ('puntos','limite','tri')):
            data['cuerpo']=previo
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
if __name__=='__main__':demostrar(archivo(Path(sys.argv[1])), 'D' in sys.argv[2:])
