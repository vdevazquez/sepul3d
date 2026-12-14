"""Alzado individual sobre la coronación de Borde, sin repetición de módulo."""
from analizar import *
from shapely.geometry import Polygon, Point
secciones=[a for a in ficha['secciones']if a['integrar']]
abscisas=np.array([q['u']for q in secciones])
corona=np.array([q['coronacion']for q in secciones])
O=origen_xy
N=n.copy()
T=t.copy()
def frontal(a):return np.array([np.interp(a,abscisas,c)for c in corona.T])
def vec(a):
 q=frontal(a)
 W0=(q[:2]-O)@N+.008
 W1=np.interp(a,[.5,5,11,17,21.5],[.705,.719,.765,.812,.837])
 return np.array([q[0]+.008*N[0],q[1]+.008*N[1],q[2]-.086]),np.array([*(q[:2]+(W1-W0+.008)*N),q[2]-.086])
ini=abscisas[0]
ultimo=abscisas[-1]
def perfil():
    bajos=[]
    for i in range(len(filas)+1):
        a=(0 if i==0 else filas[i-1]['u_ultimo'])
        h=(limite if i==len(filas)else filas[i]['u_primero'])
        j=np.flatnonzero(b&(u>a)&(u<h))
        assert len(j)>0
        bajos.append({'n':len(j),'u0':r(min(u[j])),'u1':r(max(u[j])),'z':r(np.median(z[j]))})
    piezas=[]
    prev=ini
    for i,f in enumerate(filas):
        # Localizar cada arista entre el último pulso de un nivel y el primero del otro.
        l0,l1=bajos[i]['u1'],f['u_primero']
        r0,r1=f['u_ultimo'],bajos[i+1]['u0']
        inicio=max((l0+l1)*.5,ini)
        fin=min((r0+r1)*.5,ultimo)
        if inicio>prev:
            piezas.append({'tipo':'entre','id':'B%02d'%i,'a':r(prev),'b':r(inicio),'z':bajos[i]['z'],'n':bajos[i]['n']})
        assert inicio<fin
        piezas.append({'tipo':'alto','id':f['id'],'a':r(inicio),'b':r(fin),'z':f['z_med'],'n':f['n_alto'],'cotas_arista_izq':[l0,l1],'cotas_arista_der':[r0,r1],'corte_extremo':bool(fin>=ultimo or inicio<=ini)})
        prev=fin
    cortes=np.unique(np.round(np.r_[abscisas,[p['a']for p in piezas],[p['b']for p in piezas]],6))
    xys=np.array([vec(a)for a in cortes])
    tramos=[]
    for i,(a,h)in enumerate(zip(cortes,cortes[1:])):
        pieza=next(p for p in piezas if p['a']<(a+h)/2<p['b'])
        tramos.append({'a':r(a),'b':r(h),'id':pieza['id'],'altura':pieza['z'],'x0':i,'x1':i+1})
    # Envolventes de control para el motor, sin desplazar el pie, sin tapar el paso bajo.
    cajas=[]
    for i,(a,h)in enumerate(zip(abscisas,abscisas[1:])):
        A,B=vec(a)
        C,E=vec(h)
        Z=max(k['z']for k in piezas if k['a']<h and k['b']>a)
        puntos=[list(map(r,p[:2]))for p in [A,C,E,B]]
        cajas.append({'id':'Merlones','puntos':puntos,'alto':r(Z-A[2]),'Zsuperior':Z,'Zinferior':r(min(A[2],C[2])),'elemento':'parapeto y resaltes observados · tramo '+str(i+1)})
    base=Polygon(np.concatenate([xys[:,0,:2],xys[::-1,1,:2]]));assert base.is_valid
    castastro=Polygon(ficha['solape_norte']['huella_local'])
    assert base.distance(castastro)>1
    # Verificar la ocupación volumétrica frente a terreno observado y al tablero de 2025.
    inside=[]
    for j in np.where((c==2)&(u>=ini)&(u<=ultimo)&(w>-.50)&(w<1.1))[0]:
        if not base.contains(Point(O+u[j]*T+w[j]*N)):continue
        floor=vec(u[j])[0][2]
        inside.append({'u':r(u[j]),'w':r(w[j]),'z':r(z[j]),'z_bajo_base_m':r(floor-z[j])})
    assert all(p['z_bajo_base_m']>0 for p in inside)
    # Intersección vertical en los dos labios y en cinco paralelas sobre las caras de Borde.
    archivo=D.parents[2]/'Nube/Borde.json'
    borde=json.loads(archivo.read_text())
    pts=np.array(borde['vertices'])
    caras=np.array([t0[:3]for t0 in borde['triangulos']if t0[3]==0])
    xy=pts[caras]
    tri=xy[xy[:,:,2].max(axis=1)>85.5]
    qa=np.linspace(ini,ultimo,2101)
    extremos=np.array([vec(a)for a in qa])
    linea=extremos[:,0,None,:]*(1-np.linspace(0,1,7)[None,:,None])+extremos[:,1,None,:]*np.linspace(0,1,7)[None,:,None]
    muestras=linea.reshape(-1,3)
    radios=np.empty(len(muestras));radios.fill(np.nan)
    alto=np.array([next(q['z']for q in piezas if q['a']-1e-8<=a<=q['b']+1e-8)for a in qa])
    for q in tri:
        pt=muestras[:,:2];a,l,h=q
        idx=np.flatnonzero(np.all(pt>=q[:,:2].min(axis=0)-1e-7,axis=1)&np.all(pt<=q[:,:2].max(axis=0)+1e-7,axis=1))
        if not len(idx):continue
        M=(q[1:,:2]-a[:2]).T
        if abs(np.linalg.det(M))<1e-10:continue
        weights=(pt[idx]-a[:2])@np.linalg.inv(M).T
        ok=np.all(weights>=-1e-6,axis=1)&(weights.sum(axis=1)<=1+1e-6)
        radios[idx[ok]]=a[2]+weights[ok]@(q[1:,2]-a[2])
    diferencia=radios-muestras[:,2]
    libre=np.repeat(alto,7)-radios
    # Las muestras limítrofes pueden quedar en la malla regular si el empalme se cierra oblicuo.
    resumen={'n':len(muestras),'ausentes':int(np.isnan(diferencia).sum()),'por_debajo_m':r(np.nanmin(diferencia)),'insercion_max_m':r(np.nanmax(diferencia)),'vuelo_min_m':r(np.nanmin(libre)),'c2_en_planta':inside,'separacion_0585_m':r(base.distance(castastro)),'superficie_m2':r(base.area)}
    print(resumen)
    print('anchos',[(p['id'],r(p['b']-p['a']))for p in piezas])
    assert resumen['por_debajo_m']>=0 and resumen['vuelo_min_m']>.12
    v={'metodo':'Resalto con altura mediana y lados a mitad de intervalo entre dos observaciones de distinto nivel. Comienza en 0,5 m y termina en 21,5 m. Borde sur y norte de estudio truncados. El intradós se solapa 86 mm con la plataforma para evitar huecos.','apoyo':resumen,'borde_sha256':hashlib.sha256(archivo.read_bytes()).hexdigest(),'base':np.round(xys,7).tolist(),'u':cortes.tolist(),'tramos':tramos,'segmentos':piezas}
    (D/'Alzado.json').write_text(json.dumps(v,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
    (D/'mobiliario_merlones.json').write_text(json.dumps(cajas,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':perfil()
