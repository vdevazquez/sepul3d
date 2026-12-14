"""Separación entre la rasante del Vado y los pisos de Alfonso VI.
Compara en memoria distintas interpolaciones con los planos del portal y los ecos.
"""
from perfiles import *
from collections import Counter
from scipy.spatial import cKDTree
from itertools import product
import hashlib
calle=p25[bajo(p25)]
casas={i:sh.Polygon(cat[i][1][0],cat[i][1][1:]) for i in [554,555,556]}
comun_geo=sh.union_all(list(casas.values()))
q_low,err=plano(calle,10.,80.)
def low(x,y):return float(q_low[0]+q_low[1]*(x-10.)+q_low[2]*(y-80.))
def zdem(x,y):
 return float(grid[round(305-2*y),round(305+2*x)])
def z_liso(x,y):
 # Conservar la menor de las cotas. Restringir al interior del recorte.
 return min(zdem(x,y),low(x,y))
def valor(q,c):
    xyz=np.array(q['vertices'])
    t=np.array(q['triangulos'])[:,:3]
    old=ground(c);z=old.copy();v=np.zeros(len(c),bool)
    for tri in xyz[t]:
        lo=tri[:,:2].min(0);hi=tri[:,:2].max(0)
        p=np.where(np.logical_and(c>=lo-1.e-6,c<=hi+1.e-6).all(1))[0]
        if len(p)==0:continue
        d=(c[p]-tri[0,:2])@np.linalg.inv(tri[1:,:2]-tri[0,:2])
        a=np.c_[1.-d.sum(1),d];m=a.min(1)>=-1.e-6
        z[p[m]]=a[m]@tri[:,2]
        v[p[m]]=True
    return z,old,v
def poligono(t):
    return sh.Polygon(np.array(t)[:,:2])
def controlar(m):
    V=np.array(m['vertices'])
    t=np.array(m['triangulos'])[:,:3]
    tris=V[t]
    cc=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    assert np.all(cc[:,2]>1.e-6)
    assert abs(cc[:,2].sum()/2-len(m['celdas'])*.25)<1.e-6
    edges=Counter((int(i),int(j)) for tri in t for i,j in zip(tri,np.roll(tri,-1)))
    boundary=[(i,j)for i,j in edges if(j,i)not in edges]
    assert max(edges.values())==1
    k=np.unique(np.array(boundary))
    assert len(k)==len(boundary)
    assert len(np.unique(t))==len(V)
    assert np.max(abs((V[k,:2]*2).round()-V[k,:2]*2))<1.e-7
    assert np.max(abs(V[k,2]-ground(V[k,:2])))<1.e-5
    assert np.max(abs(np.linalg.norm(V[np.array(boundary)[:,0],:2]-V[np.array(boundary)[:,1],:2],axis=1)-.5))<1.e-7
    cells=set(map(tuple,m['celdas']))
    for i,p in enumerate(V):
        if max(abs((p[:2]*2).round()-p[:2]*2))<1.e-7 and i not in k:
            f,c=round(305-p[1]*2),round(305+p[0]*2)
            assert all((f+dx,c+dy) in cells for dx,dy in product([-1,0],repeat=2))
    d=V[:,2]-ground(V[:,:2]);nodo=(np.max(abs((V[:,:2]*2).round()-V[:,:2]*2),axis=1)<1.e-7)
    changed=nodo&(abs(d)>1.e-6)
    a=np.degrees(np.arctan2(np.linalg.norm(cc[:,:2],axis=1),cc[:,2]))
    sel=sh.contains_xy(comun_geo,tris[:,:,:2].mean(1)[:,0],tris[:,:,:2].mean(1)[:,1])
    area_calle=float(cc[~sel,2].sum()/2)
    return dict(n_vertices=len(V),n_caras=len(t),n_interiores_modificados=int(changed.sum()),n_auxiliares=int((~nodo).sum()),
                intervalo_cambio_nudo_m=numericos(d[changed]),intervalo_cambio_extra_m=numericos(d[~nodo]),n_borde=len(k),
                inclinacion_max_deg=round(float(a.max()),3),aprox_m2_inclinacion_mayor_45=round(float(cc[a>45,2].sum()/2),4),
                area_m2=len(m['celdas'])*.25,area_estimada_calle_m2=round(area_calle,4))
def celda(x,y):return (int(np.floor(305.-2*y)),int(np.floor(305.+2*x)))
def make(nombre,x0,y0,x1,y1,args,regla):
    ancho=round((x1-x0)*2);alto=round((y1-y0)*2)
    V=[];T=[];C0=[];I={}
    def reg(p):
        x,y,z=p;key=(float(x),float(y))
        if key in I:
            idx=I[key]
            assert abs(V[idx][2]-z)<1.e-6,(V[idx],z)
            return idx
        I[key]=len(V);V.append([round(float(x),7),round(float(y),7),round(float(z),7)])
        return I[key]
    def nodo(x,y):
        if x0<x<x1 and y0<y<y1:h=regla(x,y)
        else:h=zdem(x,y)
        return reg([x,y,h])
    def extra(x,y):
        if not y0<y<y1:return None
        if x not in args:return None
        v=args[x](y)
        if v is None:return None
        u,h=v
        return reg([u,y,h])
    def cara(a,b,c):T.append([a,b,c,0])
    for i,j in product(range(ancho),range(alto)):
        x=x0+i*.5;y=y0+j*.5
        C0.append(list(celda(x+.25,y+.25)))
        sw=nodo(x,y);se=nodo(x+.5,y);ne=nodo(x+.5,y+.5);nw=nodo(x,y+.5)
        b=extra(x,y);t=extra(x,y+.5)
        if b is None and t is None:
            cara(sw,se,ne);cara(sw,ne,nw)
        elif b is not None and t is not None:
            cara(sw,b,t);cara(sw,t,nw);cara(b,se,ne);cara(b,ne,t)
        elif b is None:
            cara(sw,se,ne);cara(sw,ne,t);cara(sw,t,nw)
        else:
            cara(sw,b,nw);cara(b,ne,nw);cara(b,se,ne)
    m={'id':nombre,'origen':[437250,4572050,900],'crs':'EPSG:25830','celdas':sorted(C0),'vertices':V,'triangulos':T}
    return m
def umbral(m):
    res={}
    for nombre,centro,ancho,z in [('madera',2.31,1.356,75.48),('derecha',8.80,1.336,75.29)]:
        st=np.linspace(centro-ancho/2,centro+ancho/2,91)-np.linalg.norm(np.array(cat[556][1][0][0])-np.array(cat[556][1][0][1]))
        out={}
        for d in [.04,.10,.15,.24,.5]:
            co=xy(st,d+np.zeros_like(st));Z,Y,F=valor(m,co)
            out[str(d)]={'anterior_sobre_base_m':numericos(Y-z),'propuesta_sobre_base_m':numericos(Z-z),
                         'desnivel_antes_m':round(float(np.ptp(Y)),4),'desnivel_despues_m':round(float(np.ptp(Z)),4)}
        res[nombre]=out
    return res
def contacto(m):
    out={};celdas=set(map(tuple,m['celdas']))
    for nombre,pts in [('2025',p25),('2018',h18)]:
        use=np.array([celda(x,y)in celdas for x,y in pts[:,:2]])
        f=pts[use]
        r={}
        for tag,codes in [('suelo',[2,11]),('c3',[3]),('indefinidos',[1]),('edificio',[6])]:
            t=f[np.isin(f[:,3],codes)&(f[:,2]<79.)];Z,Y,F=valor(m,t[:,:2])
            r[tag]=dict(n=len(t),delta_directo=numericos(Z-Y),err_abs_previo=numericos(abs(Y-t[:,2])),err_abs_prueba=numericos(abs(Z-t[:,2])))
        out[nombre]=r
    return out
def informe(m):
    return {'control':controlar(m),'ecos':contacto(m),'umbrales':umbral(m)}
def pendiente(m):
 V=np.array(m['vertices']);T=np.array(m['triangulos'])[:,:3];tri=V[T]
 xyz=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 ang=np.degrees(np.arctan2(np.linalg.norm(xyz[:,:2],axis=1),xyz[:,2]))
 q=np.array([sh.Polygon(t[:,:2]).difference(comun_geo).area for t in tri])
 return {'exterior_m2':round(float(q.sum()),5),'desnivel_mayor_45_m2':round(float(q[ang>45].sum()),6),'pendiente_extrema_grados':round(float(ang[q>1.e-4].max()),4),
         'desnivel_mayor_65_m2':round(float(q[ang>65].sum()),6),'nudos_fuera':int((~sh.contains_xy(comun_geo,V[:,0],V[:,1])).sum())}
def perfil(m):
 firstT=np.linalg.norm(np.array(cat[556][1][0][0])-np.array(cat[556][1][0][1]))
 u=np.linspace(2.31-.678,2.31+.678,139)-firstT
 f=np.array([.04,.1,.16,.22,.32,.45,.60,.8,1.0,1.2,1.5,1.8,2.0]);U,D=np.meshgrid(u,f)
 xyv=xy(U,D);z,base,changed=valor(m,xyv.reshape((-1,2)))
 return [[float(d),*np.round([min(b),max(b),min(r),max(r)],4)]for d,b,r in zip(f,base.reshape(U.shape),z.reshape(U.shape))]
def franja(x=9.68,e=9.1,nombre='Pie0556'):
 # Entre x=9,00 y x=e la diagonal y ambos planos quedan idénticos.
 def altura_media(y):
    q0=float(ground(np.array([[e,y]]))[0])
    z=low(x,y)
    return q0+(9.5-e)*(z-q0)/(x-e)
 m=make(nombre,9.5,80.5,11.,82.5,{9.5:lambda y:(x,low(x,y))},z_liso)
 V=m['vertices'];F=m['triangulos']
 for q in V:
    if q[0]==9.5 and q[1]in (81.,81.5,82.):q[2]=round(altura_media(q[1]),7)
 def reg(x,y):
    for n,v in enumerate(V):
        if abs(x-v[0])<1.e-7 and abs(y-v[1])<1.e-7:return n
    V.append([round(x,7),round(y,7),round(float(ground(np.array([[x,y]]))[0]),7)])
    return len(V)-1
 for y in (80.5,81.,81.5,82.):
    m['celdas'].append(list(celda(9.25,y+.25)))
    sw=reg(9,y);se=reg(9.5,y);ne=reg(9.5,y+.5);nw=reg(9,y+.5)
    k=reg(e,y+(e-9.))
    def tri(i,j,k):F.append([i,j,k,0])
    if y>80.5:
        b=reg(e,y)
        tri(sw,b,k);tri(b,se,k)
    else:tri(sw,se,k)
    if y<82.:
        t=reg(e,y+.5)
        tri(sw,k,t);tri(sw,t,nw)
        tri(k,ne,t)
    else:tri(sw,k,nw);tri(nw,k,ne)
    tri(k,se,ne)
 m['celdas'].sort()
 return m
def grad(m):
 V=np.array(m['vertices']);T=np.array(m['triangulos'])[:,:3];tri=V[T]
 xyz=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 incl=np.linalg.norm(xyz[:,:2],axis=1)/xyz[:,2]
 area=np.array([sh.Polygon(t[:,:2]).difference(comun_geo).area for t in tri])
 ancho=np.array([sh.Polygon(t[:,:2]).difference(comun_geo.buffer(.274)).area for t in tri])
 return [float(incl[area>1.e-7].max()),float(incl[ancho>1.e-7].max()),float(ancho[incl>1.685].sum())]
def alturas(m):
 # Se evalúan todas las clases y todos los puntos de 2025.
 v=valor(m,p25[:,:2]);h=p25[v[2]]
 eco=abs(v[0]-v[1])[v[2]]
 return {'en_planta':len(h),'menores_79':int((h[:,2]<79).sum()),'clase2':int((h[:,3]==2).sum()),'diferencia':numericos(eco[(h[:,2]<79)]),'celdas_ocupadas':len(set(celda(x,y)for x,y in h[h[:,2]<79,:2]))}
def informe_completo(m):
 r=informe(m);r['perfiles']=perfil(m);r['exterior']=pendiente(m);r['cambios_en_apoyos']=alturas(m);r['gradiente']=grad(m)
 return r

def auxilio(p):
    # Dos grupos de comprobación. En la esquina 0554 y en el umbral 0556
    # se mantiene separada la clase 1 de la 2 y no se asignan alturas por color.
    res={}
    for tag,o in [('esquina',C4),('portal',xy(1.20,.07))]:
        datos={}
        for fecha,h in [('2018',h18),('2025',p25)]:
            r=np.linalg.norm(h[:,:2]-o,axis=1)
            arr=h[(r<1.52)&(h[:,2]<79.)]
            tt={}
            for code in [1,2,3,4,6,11]:
                m=arr[:,3]==code
                if not np.any(m):continue
                pt=arr[m]
                dist=np.linalg.norm(pt[:,:2]-o,axis=1)
                new,old,inside=valor(p,pt[:,:2])
                tt[str(code)]={'n':len(pt),'d_m':numericos(dist),'alturas_m':numericos(pt[:,2]),
                               'error_anterior_m':numericos(old-pt[:,2]),'error_propuesta_m':numericos(new-pt[:,2])}
            datos[fecha]=tt
        res[tag]=datos
    return res

def ejecutar():
    # Se separan las dos superficies de observación. Solo se toca la banda entre ambas.
    # El corte occidental mantiene las dos superficies planas de cada triángulo original hasta x = 9,10.
    # x = 9,68 corresponde a la arista izquierda del portal aproximada a 10 cm del muro.
    ini=make('estudio',9.5,80.5,11.,82.5,{9.5:lambda y:(9.625,low(9.625,y))},z_liso)
    final=franja()
    resumen={}
    for clave,m in [('estrecha',ini),('propuesta',final)]:
        r=informe_completo(m)
        resumen[clave]=r
        print(clave,r['control'],r['umbrales']['madera']['0.1'])
    compara=[]
    for b in np.arange(965,976,1):
        m=franja(b/100)
        r=informe_completo(m)
        compara.append(dict(x=float(b/100),gradiente_max_exterior=r['gradiente'][0],
                        desnivel_m=r['umbrales']['madera']['0.1']['desnivel_despues_m'],
                        residuo_p50_m=r['ecos']['2018']['suelo']['err_abs_prueba'][2]))
    resumen['pruebas_ubicacion_inferior']=compara
    for k,v in [('madera',2.31),('derecha',8.80)]:
        p=xy(v-np.linalg.norm(np.array(cat[556][1][0][0])-np.array(cat[556][1][0][1])),0.)
        resumen[k]={'eje':p.round(7).tolist(),'T':T.tolist(),'N':N.tolist()}
    resumen['proximidad']=auxilio(final)
    prueba=resumen['propuesta']
    assert prueba['cambios_en_apoyos']['menores_79']==5
    assert prueba['cambios_en_apoyos']['clase2']==4
    assert max(map(abs,prueba['cambios_en_apoyos']['diferencia']))<1.e-6
    assert prueba['gradiente'][0]<1.6
    assert prueba['umbrales']['madera']['0.1']['desnivel_despues_m']<.05
    assert prueba['ecos']['2018']['suelo']['err_abs_prueba'][-1]<.12
    for k,m in [('Pie0556',final),('Estrecha',ini)]:
        guardar(k+'.json',{q:m[q]for q in ['celdas','vertices','triangulos']})
    resumen['lotes']={k:hashlib.sha256((C/(k+'.json')).read_bytes()).hexdigest()for k in ['Pie0556','Estrecha']}
    resumen['suelo2025']=hashlib.sha256((g.parent/'Nube/suelo2025.json').read_bytes()).hexdigest()
    resumen['modelo']=hashlib.sha256((C/'Control/Alfonso_H05.glb').read_bytes()).hexdigest()
    resumen['criterio']='Resumen Q, en metros salvo indicación. Se guarda mínimo, percentil 5, mediana, percentil 95 y máximo. Las cuatro muestras C2 y la C3 de 2025 en la banda alta se conservan sobre el plano de origen.'
    guardar('Control.json',resumen)
    guardar('Nivel.json',niveles())
if __name__=='__main__':ejecutar()
