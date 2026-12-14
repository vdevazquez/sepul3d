"""Apoyo geométrico de la vegetación protegida por las dos franjas de borde.
Contornos, alturas y porosidad se comprueban. La conexión leñosa no representa un inventario de pies.
"""
from nube import *
from shapely.geometry import LineString
from shapely.ops import unary_union
from scipy.spatial.distance import cdist
RUTA=Polygon(leer(LAD/'ES01_ladera.json')[0]['puntos'])
CASA=unary_union([huella(i)for i in [394,395,396,496,497,498,499,500,501,502,503,504,505,506,507]])
TAPIA=unary_union([Polygon(p['puntos'])for p in leer(LAD/'prismas_ladera.json')])
ALTILLO=unary_union([Polygon(p['puntos'])for p in pretil])
eje=LineString(EJE)
def seleccionar(w):
    # Pertenencia por clasificación, secuencia de ecos y coherencia radiométrica en planta.
    cilindro=w.region(68,94,-11.5,11.5)&~w.edif&~w.pretil
    base=cilindro&w.veg&(w.c>=4)&(w.alt>1.5)
    prueba=base&w.uno&w.multi
    # Se exige que haya algún primer retorno múltiple en el entorno espacial ocupado.
    a=w.xyz[prueba]
    ll=cKDTree(a)
    d0=ll.query(w.xyz[base],k=3)[0]
    e=cKDTree(w.xy[prueba]).query(w.xy[base],k=4)[0]
    p=w.xy[base]
    med= cKDTree(w.xy[w.uno]).query(p,k=17)[1]
    nd=np.median(w.nd[w.uno][med],axis=1)
    grupos=(d0[:,1]<1.1)&(e[:,3]<1.6)&((nd>.19)|((d0[:,2]<.99)&(nd>.06)))
    sel=np.zeros_like(base);sel[base]=grupos
    return sel
def grupos(w):
 # S, E en el marco del último tramo recto, E negativo hacia jardín derecho. Subgrupos sin asignar especie.
 q=[
   ('I72', 72.,79.31,.0,9.4),('I79',79.31,83.78,3.4,10.8),('I84',83.78,90.4,3.4,11.15),
   ('D74',70.0,79.86,-5.3,-.2), ('D81',79.86,85.25,-7.65,-.2),('D86',85.25,89.23,-8.1,-.1),('D90',89.23,93.2,-8.6,-.1)]
 return {a:w.region(s0,s1,e0,e1)for a,s0,s1,e0,e1 in q}
def ortos5():
    g=leer(S/'Tabicas/Ortogonal.json')['cobertura']
    for k in g:
        y=k['año'];f=k['entrada'];o=k['esquina_y_paso_m']
        p=Path(os.environ["ORTOS"])/f if y<=2020 else ART/'Referencias/IGN'/f if y==2023 else S/f
        assert sha(p)==k['sha256'],str(p)
        yield y,o,np.asarray(Image.open(p),float)[:,:,:3],k['sha256']
def crom(v,f,delta=(0.,0.)):
    y,m,px,_=v
    x,y=(f+np.array(delta)).T
    j=np.floor((x-m[0])/m[2]).astype(int)
    i=np.floor((m[1]-y)/m[2]).astype(int)
    assert min(np.min(i),np.min(j))>=0
    a,b,c=px[i,j].T
    exc=(2.*b-a-c)/(2.*b+a+c+1.)
    v=(b-a)/(b+a+1.)
    return dict(verdes=float(np.mean(v>0)),verde_med=round(float(np.median(v)),4),exceso=round(float(np.median(exc)),4),
                px=len(np.unique(np.c_[i,j],axis=0)),verde_exceso=round(float(np.mean(exc>.025)),4))
from scipy.ndimage import maximum_filter
CALZ=RUTA.buffer(.22).union(eje.buffer(.77))
HAB=CASA.buffer(.046)
ALTO=ALTILLO.buffer(.07)
MURO=TAPIA.buffer(.06)
def contiene(geom,p):return contains_xy(geom,p[:,0],p[:,1])
def altura_segura(p):
    h=suelo(p)
    return h+np.where(contiene(HAB,p),999,np.where(contiene(CALZ,p),2.245,np.where(contiene(ALTO,p),1.50,np.where(contiene(MURO,p),.98,.37))))
def veto(p):
    forma=p.shape[:-1];v=p.reshape(-1,3)
    h=altura_segura(v[:,:2])
    return (v[:,2]<h).reshape(forma)
def asegurar(q):
    x,y=np.mgrid[-1.0:1.001:.04,-1.:1.001:.04]
    u=np.c_[x.ravel(),y.ravel()];dis=dim(u)
    m=dis<1.;u=u[m];dis=dis[m]
    m=np.argsort(dis);u=u[m];dis=dis[m]
    p=[]
    # Ventana métrica común para explorar el resguardo alrededor de cada mediana de celda.
    xx,yy=np.mgrid[-65.5:-30.:.05,14.5:52.:.05]
    pp=np.c_[xx.ravel(),yy.ravel()]
    lim=altura_segura(pp)
    arr=maximum_filter(lim.reshape(xx.shape),size=3)
    for x,y,z,r,b,h,cl,n in q:
        a=np.round((u+[x+65.5,y-14.5])/.05).astype(int)
        assert a[:,0].min()>=0 and a[:,1].min()>=0 and a[:,0].max()<arr.shape[0] and a[:,1].max()<arr.shape[1]
        riesgos=arr[a[:,0],a[:,1]]
        m=np.linspace(b,max(b,h-.16),9)
        libre=np.array([dis[riesgos>w].min(initial=.94)-.041 for w in m])
        j=int(np.argmax(np.minimum(libre,.75)*np.minimum(.8,h-m)**.49))
        p.append([float(libre[j]),float(m[j])])
    return np.asarray(p)
def palos(w,seleccionado,base,rango):
    # Un soporte por sector de continuidad. La columna de enlace se infiere del consenso entre
    # los retornos altos, los inferiores y la existencia de más de un retorno por pulso.
    i=base&seleccionado
    altos=w.xy[i];uma=np.median(altos,axis=0)
    g=base&~w.edif&~w.pretil&w.veg&(w.alt>=.9)&(w.alt<3.35)
    g&=(w.v>=3.05)if rango.startswith('I')else(w.v< -2.60)
    g&=w.nd>.125
    idx=np.flatnonzero(g);p=w.xy[idx]
    keep=~contiene(HAB.buffer(.34),p)&~contiene(CALZ.buffer(.31),p)&~contiene(MURO.buffer(.31),p)&~contiene(ALTO.buffer(.25),p)
    idx=idx[keep];p=p[keep]
    assert len(p),rango
    # Medoide observado y cercanía a la mediana de los niveles superiores.
    topcost=np.quantile(cdist(p,altos),.57,axis=1)
    d=cdist(p,p)
    bajo= np.sum((d<.86)*(.55+.45*w.multi[idx]),axis=1)
    pres= np.sum((d<.57)&(abs(w.alt[idx][None,:]-w.alt[idx][:,None])>.58),axis=1)
    dist=dim(p-uma)
    coste=topcost+.66*dist-.053*np.minimum(bajo,11)-.087*np.minimum(pres,4)
    k=np.argmin(coste)
    tramo=p[d[k]<.33];x=np.median(tramo,axis=0)
    if dim(x-p[k])>.12:x=p[k]+(x-p[k])*.12/dim(x-p[k])
    pp=np.r_[x,suelo(x[None,:])[0]-.12]
    return pp,dict(candidatos=cta(keep),apoyos_en_086=cta(d[k]<.86),niveles=cta((d[k]<.57)&(abs(w.alt[idx]-w.alt[idx[k]])>.58)),distancia_mediana_m=round(float(dim(x-uma)),4),anclaje_xyz_inferido=red(pp,4),anclaje_se=red(recta(x[None,:])[0],4),base_dentro_paso=bool(contiene(CALZ,x[None,:])[0]))
def celdas(w,idx,numero,d=.736):
    pos=w.xyz[idx]
    claves,inversa=np.unique(np.floor(pos/d).astype(int),axis=0,return_inverse=True)
    filas=[];resp=[]
    for j in range(len(claves)):
        grupo=idx[inversa==j];n=len(grupo)
        h=w.xyz[grupo];i=grupo[int(np.argmin(dim(h-np.mean(h,axis=0))))]
        x,y,z=w.xyz[i]
        b=max(z-1.06,suelo(w.xy[[i]])[0]+.45)
        alto=np.max(h[:,2])
        if alto-b<.18:continue
        filas.append([x,y,z,min(.682,.405+.074*(n-1)),b,alto,numero,n]);resp.append(i)
    return np.array(filas),np.array(resp)
def unit(a):return a/np.maximum(dim(a)[...,None],1.e-9)
def armazon(p,sector,root,uid):
    # Horquillas por prioridad de paso, próxima distancia, continuidad de tangente y soporte superior.
    rng=np.random.default_rng(4117+sector)
    f=np.quantile(p[:,2],.79)
    alta=f-root[2]
    cabeza=root.copy();cabeza[2]+=alta*(.60 if sector<3 else .46)
    altas=p[p[:,2]>cabeza[2]]
    cabeza[:2]+=(np.median(altas[:,:2],axis=0)-root[:2])*.395
    nv=max(3,int(np.ceil((cabeza[2]-root[2])/.62)))
    ladera=rng.uniform(-.165,.165,2)
    red0=[root];padres=[-1];peso=[0]
    for k in range(1,nv+1):
        t=k/nv
        lado=np.r_[np.sin(t*np.pi)*ladera+rng.uniform(-.037,.037,2),0.]
        v=root*(1-t)+t*cabeza+lado
        if veto(v[None,:])[0]and v[2]>root[2]+.66:v[:2]=root[:2]
        red0.append(v);padres.append(k-1);peso.append(0)
    # El tronco queda necesariamente enterrado al arrancar, sin entrar en el recorrido.
    orden=np.argsort(dim((p-cabeza)*[1.13,1.13,.9]))
    faltan=[];puntas=[]
    for i in orden:
        z=p[i];vs=np.asarray(red0)
        b=vs[1:];c=vs[padres[1:]];d=dim(b-z)
        cos=(unit(z-b)*unit(b-c)).sum(axis=1)
        coste=d+np.maximum(0,b[:,2]-z[2]-.18)*1.27+np.maximum(0,.62-cos)**1.48*.68+np.maximum(0,d-1.35)*.41
        # Filtrar primero las doce conexiones más probables para evitar evaluar ramas imposibles.
        idx=np.argsort(coste)[:12]
        if len(idx)>0:
            k=~veto(np.linspace(b[idx],z,12,axis=1)).any(axis=1);idx=idx[k]
        if not len(idx):faltan.append(int(uid[i]));continue
        j=int(idx[0])+1
        red0.append(z);padres.append(j);peso.append(1);puntas.append(i)
    for k in range(len(red0)-1,0,-1):peso[padres[k]]+=peso[k]
    peso=np.asarray(peso);red0=np.asarray(red0);padres=np.asarray(padres)
    madera=[]
    rr=np.sqrt(np.maximum(peso,1))*.0107
    for k in range(1,len(red0)):
        if peso[k]==0:continue
        prev=padres[k];a=red0[prev];b=red0[k]
        rad=rr[k];fin=rad*.82
        if k<=nv:rad*=1.21 if k==1 else 1.03;fin=rr[k]*.97
        if k>nv and dim(b-a)<.08:continue
        m=2 if k>nv and dim(b-a)>.83 else 1
        curva=np.linspace(a,b,m+1)
        if m>1:
            v=unit(a-red0[padres[prev]])
            curva[1]+=(v-unit(b-a))*.058*dim(b-a)
            if veto(curva).any():curva=np.linspace(a,b,m+1)
        for j in range(m):
            p0,p1=curva[j:j+2];u=unit(p1-p0)
            r0=rad+(fin-rad)*j/m;r1=rad+(fin-rad)*(j+1)/m
            madera.append(red(np.r_[p0-u*min(.012,r0*.44),p1+u*min(.010,r1*.55),r0,r1],5))
    return madera,faltan
def construir():
    w=medir(Vuelo(25));v=medir(Vuelo(18))
    ort=list(ortos5())
    ini=seleccionar(w)
    cultivo=grupos(w);test=grupos(v)
    anclajes=[];evidencia={};plantas=[];indices=[]
    for j,(id,b) in enumerate(cultivo.items()):
        g=b&ini
        idx=np.flatnonzero(g)
        root,soporte=palos(w,ini,b,id)
        a,res=celdas(w,idx,j)
        anclajes.append(root);plantas.extend(a);indices.extend(res)
        pt=v.veg&v.uno&(v.alt>=1.50)&test[id]&~v.edif&~v.pretil
        ev=w.info(g)
        ev.update(soporte=soporte,celdas=len(a),primero_multiple=cta(g&w.multi&w.uno),anterior_2018=dict(total=cta(pt),multiples=cta(pt&v.multi),altura_m=cuant(v.alt[pt]),ndvi=cuant(v.nd[pt])))
        # Píxeles únicos de cada orto, por muestra actual. No confundir sombra con arbolado.
        for y in ort:
            q=w.xy[g&w.uno]
            if 'ortos'not in ev:ev['ortos']={}
            vls=[crom(y,q,(dx,dy))['verdes']for dx in [-.50,0,.50]for dy in [-.50,0,.50]]
            ev['ortos'][y[0]]=dict(**crom(y,q),desplazamiento_medio_metro=cuant(vls))
        evidencia[id]=ev
        print(id,len(a),soporte,flush=True)
    q=np.asarray(plantas)
    limites=asegurar(q)
    den=(limites[:,0]<.17)|(q[:,5]-limites[:,1]<.152)
    q=q[~den];limites=limites[~den]
    pos=q[:,:3].copy();pos[:,2]=np.maximum(limites[:,1]+.07,q[:,5]-.23)
    ramas=[];sin=[]
    for j,(id,b)in enumerate(cultivo.items()):
        k=q[:,6]==j
        a,f=armazon(pos[k],j,anclajes[j],np.flatnonzero(k))
        ramas.extend(a);sin.extend(f)
        evidencia[id].update(aceptados=cta(k)-len(f),sin_enlace=len(f),ramas=len(a))
    credito=CREDITO+' Ortoimágenes PNOA 2014, 2017 y 2020, MA julio de 2023 y expedita 2025. Dirección General del Catastro 40227, producto derivado sin carácter oficial.'
    salida=dict(credito=credito,epsg=25830,origen_local=[437250,4572050,900],vuelo=7531,criterio='Altura mínima 1,50 m en clases 4 y 5. Vecindad 3D de primeros retornos múltiples y confirmación espectral de la vecindad horizontal. Medoides de celdas de 0,736 m. Cota máxima de cada celda limitada al techo observado. Sin relleno del hueco entre ramillas. La asignación a siete sectores es una guía de representación.',campos=['este','norte','altura','radio','mínimo','máximo','sector','n'],copas=red(q,4),resguardo=red(limites,4),ramas=ramas,sin_enlace=sin,nota='Posición de los ejes leñosos y distribución de ramillas interpretativas, sin identificación de especie o número de troncos. No usar como colisión.')
    guardar('Ramaje.json',salida)
    guardar('Evidencia.json',dict(credito=credito,primeros=cta(ini),muestras=sum(o['n']for o in evidencia.values()),follaje=len(q)-len(sin),ramillas=len(ramas),excluidas_por_paso=cta(den),sha=sha(SALIDA/'Ramaje.json'),sectores=evidencia,ortos=[dict(ano=y,sha=s)for y,_,_,s in ort]))
    print('final',len(plantas),len(q),len(sin),len(ramas),flush=True)
if __name__=='__main__':construir()
