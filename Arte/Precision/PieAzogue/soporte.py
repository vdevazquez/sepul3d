"""Evidencia local del corredor y de las dos vistas de control. Cotas relativas a 900 m."""
from proponer import *
from itertools import groupby
from PIL import Image

def datos(nombre):
    with (D/(nombre+'.csv')).open(encoding='utf-8-sig')as r:return list(csv.DictReader(r,delimiter=';'))

pieza=leer(D/'Pie0583.json')
m=dem.copy()
for x,y,z in pieza['vertices']:m[indice(x,y)]=z
cambio=m-dem
def focos():
    rows=datos('Transversales_actual')
    out=[]
    for lado in [-1,1]:
        r=[q for q in rows if int(q['lado'])==lado]
        for k,g in groupby(enumerate(r),key=lambda q:int(round(float(q[1]['pk'])*10))-q[0]):
            comp=[j for i,j in g]
            t=max(comp,key=lambda row:float(row['pendiente']))
            out.append([f'B{len(out)+1:02d}',lado,comp[0]['pk'],comp[-1]['pk'],len(comp),*list(map(float,[t[k] for k in ['pendiente','x','y','z','cota_eje']]))])
    fuera=[('Alfonso',9.5,78.38),('umbral',10.28,80.16),('esquina',3.07,66.87),('codo',3.48,68.01),('A05_punta',3.7325,68.7704),
           ('A05_eje',4.5,69.5),('532_alto',24.8,23.5),('585_alto',6.9,53.8)]
    out.extend([[k,'','','','','',x,y,red(tri([[x,y]],dem)[0]),'']for k,x,y in fuera])
    return out

def extraer(ruta):
    d=np.load(ruta)
    x,y,z,c=(d[k].astype(float)for k in 'xyzc')
    t=(x>-35)&(x<65)&(y>-22)&(y<105)
    obs=np.vstack([x[t],y[t],z[t],c[t]]).T
    kd=cKDTree(obs[:,:2]);s=np.flatnonzero(obs[:,3]==2);k2=cKDTree(obs[s,:2])
    ids=set()
    for f0 in focos():
        p=f0[6:8]
        dist,i=k2.query(p)
        ids.add(s[i])
        ids.update(kd.query_ball_point(p,1.1))
    # Recorte adicional de los dos planos del portal izquierdo de Alfonso VI 1.
    a,b=obs[:,:2].T
    ids.update(np.flatnonzero((a>=6)&(a<=12)&(b>=72)&(b<=82.5)))
    indices=sorted(ids)
    tabla('Ecos_corredor.csv',[['indice_npz','x','y','z','clase'],*[[k,red(x),red(y),red(z),int(c)]for k,(x,y,z,c)in zip(np.flatnonzero(t)[indices],obs[indices])]])

def banda(eco):
    kd=cKDTree(eco[:,:2]);s=eco[eco[:,3]==2];k2=cKDTree(s[:,:2])
    tab=[['id','lado','pk0','pk1','normales','pendiente','x','y','z','z_eje','d_clase2','x_clase2','y_clase2','z_clase2']]
    claves=[1,2,3,4,5,6,12]
    for k in claves:tab[0]+=[f'n_{k}',f'min_{k}',f'max_{k}']
    for f0 in focos():
        p=f0[6:8];dist,i=k2.query(p)
        t=f0+[red(dist),*s[i,:3]]
        u=eco[kd.query_ball_point(p,1.1)]
        for k in claves:
            h=u[u[:,3]==k,2]
            t.extend([len(h),h.min(),h.max()] if len(h)else [0,'',''])
        tab.append(t)
    tabla('Banda.csv',tab)
    return dict(n_recortados=len(eco),n_focos=len(tab)-1,radio_m=1.1)

def portal(eco):
    s=eco[eco[:,3]==2,:3]
    x,y,z=s.T
    # Parejas de pasadas sobre el escalón aparente. Conservar emparejamientos
    # solo si comparten Y a 10 cm, sin unir arbitrariamente los dos niveles.
    a=s[(9<x)&(x<9.3)&(y>74)&(y<80.1)]
    b=s[(9.75<x)&(x<10.02)&(y>74)&(y<80.1)]
    parejas=[(p,q) for p in a for q in b if abs(p[1]-q[1])<=.1]
    parejas.sort(key=lambda t:t[0][1])
    tab=[['x_alto','y_alto','z_alto','x_bajo','y_bajo','z_bajo','dxy','dz','c2_entre_10cm','otros_entre_10cm']]
    for p,q in parejas:
        xx,yy,zz,cc=eco.T
        dentro=(xx>p[0]+.005)&(xx<q[0]-.005)&(abs(yy-(p[1]+q[1])*.5)<=.10)&(zz<78)
        tab.append([*p,*q,red(np.linalg.norm((p-q)[:2])),red(p[2]-q[2]),sum(dentro&(cc==2)),sum(dentro&(cc!=2))])
    tabla('Alfonso.csv',tab)
    pares=np.array(tab[1:]);d=pares[:,7];xy=pares[:,6]
    z=(x>=8.22)&(x<=10.55)&(y>=77)&(y<=80.31)
    # Posición longitudinal y saliente tomados de modelo_alfonso.py y paño.py, sin Blender.
    a,b,c=np.array(parts[556][1][0])[[1,0,6]]
    u0=np.linalg.norm(b-a);u1=np.linalg.norm(c-b)
    v=(c-b)/u1;w=(b-a)/u0
    rot=lambda p:np.array([p[1],-p[0]])
    n=rot(v);t=(rot(w)+n)/(1+np.dot(v,w))
    U=np.linspace(2.31-1.356/2,2.31+1.356/2,137)-u0
    puntos=b+U[:,None]*v+.145*(t+(n-t)*U[:,None]/u1)
    Z=tri(puntos,dem)
    tabla('Umbral.csv',[['u','x','y','z_terreno','sobre_z_75_48'],*[[red(u+u0),*map(red,p),red(h),red(h-75.48)]for u,p,h in zip(U,puntos,Z)]])
    assert np.array_equal(Z,tri(puntos,m))
    margen=np.min(np.linalg.norm(puntos[:,None,:]-s[None,:,:2],axis=2),axis=1)
    lectura=tri(s[z,:2],dem)-s[z,2]
    return dict(parejas=len(pares),sin_eco_intermedio_bajo_78=int(sum(np.sum(pares[:,8:],axis=1)==0)),
         distancias_m=[red(xy.min()),red(np.median(xy)),red(xy.max())],desnivel_m=[red(d.min()),red(np.median(d)),red(d.max())],
         error_aparente_ambos_lados=stats(lectura),umbral_m=75.48,muestras_umbral=len(Z),
         recubrimiento_umbral_m=[red(Z[i]-75.48)for i in [0,len(Z)//2,-1]],distancia_clase2_m=[red(min(margen)),red(max(margen))])

def proyectar_foto(p):
    x,y,z,f,th,v=leer(G/'control_restitucion.json')['camara_local_xyz_fpx_azimutrad_centrov_px']
    xx,yy,zz=(np.array(p)-[x,y,z]).T
    X=math.sin(th)*xx-math.cos(th)*yy;Y=math.cos(th)*xx+math.sin(th)*yy
    return np.c_[480+f*X/Y,v-f*zz/Y]
def firme():
    a05=sh.Polygon(next(a['puntos']for a in leer(G/'firmes.json')if a['id']=='A05'))
    vertices=np.array(pieza['vertices'])[:,:2]
    caras=sh.polygons(vertices[np.array(pieza['triangulos'])[:,:3]])
    zona=sh.intersection(caras,a05)
    test=sh.get_coordinates(zona)
    delta=tri(test,cambio)
    xy=test[np.argmin(delta)]
    controles=np.array([p['vertice'] for p in leer(G/'control_umbrales.json')['puntos_firme']])
    assert not np.any(tri(controles,cambio))
    xy0=np.array([[3.07,66.87],[3.3,67.1],xy,[5.0268,68.7923]])
    proy=np.c_[xy0,tri(xy0,m)]
    return dict(area_A05_m2=red(a05.area),area_A05_en_pieza_m2=red(sum(sh.area(zona))),max_cambio_m=red(delta.min()),XY_m=xy.tolist(),
                controles_intactos=len(controles),XYZ_m=proy.round(6).tolist(),proyeccion_foto_px=proyectar_foto(proy).round(2).tolist(),
                antes_m=tri(xy0,dem).round(6).tolist(),ensayo_m=tri(xy0,m).round(6).tolist())

def escenas():
    tab=[['fotograma','u','v','capa','tipo','nombre','coplanar','x','y','z','nx','ny','nz','z_base_en_xy','z_ensayo_en_xy']]
    ref,ens=[leer(D/(s+'.json'))for s in ('Referencia','Ensayo')]
    web=leer(D/'Integrado.json')
    def dif(a,b):
        d=np.abs(np.array(Image.open(a),dtype=int)-np.array(Image.open(b),dtype=int)).max(axis=2)
        i,j=np.where(d>5)
        return dict(n_pix_mayor5=len(i),maximo=int(d.max()),limites_px=[int(k)for k in (min(j),min(i),max(j),max(i))]if len(i)else None)
    cambios={}
    for t,b in ref['fotogramas'].items():
        a=ens['fotogramas'][t]
        assert all(a[k]==b[k]for k in ['p','i','pk','camara','fov'])
        cambios[t]={'original_vs_repeticion':dif(D/f'f00{t}.jpg',D/f'Referencia{t}.jpg'),
                    'repeticion_vs_ensayo':dif(D/f'Referencia{t}.jpg',D/f'Ensayo{t}.jpg')}
        cambios[t]['ensayo_vs_integrado']=dif(D/f'Ensayo{t}.jpg',D/f'Integrado{t}.jpg')
        for etiqueta,lecturas in [('referencia',b['lecturas']),('ensayo',a['lecturas']),('integrado',web['fotogramas'][t]['lecturas'])]:
            for p in lecturas:
                exterior= p['tipo']=='suelo' and t=='2600'
                pos=[p['xyz'][:2]]
                z=[red(tri(pos,h)[0])for h in (dem,m)]if exterior else ['','']
                tab.append([t,*p['pixel'],etiqueta,p['tipo'],'/'.join(p['nombre']),'/'.join(p['coincidentes']),*p['xyz'],*p['normal'],*z])
    tabla('Rayos.csv',tab)
    return cambios

if __name__=='__main__':
    if len(sys.argv)>1:extraer(sys.argv[1])
    eco=np.loadtxt(D/'Ecos_corredor.csv',delimiter=';',skiprows=1)[:,1:]
    info=dict(banda=banda(eco),alfonso=portal(eco),firme=firme(),comparacion=escenas())
    print(json.dumps(info,indent=1));guardar('Contraste.json',info)
