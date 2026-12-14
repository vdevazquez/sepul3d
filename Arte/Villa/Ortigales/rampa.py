"""Restituir la rasante de las dos calles y la rampa en lugar del talud interpolado.
Las líneas se aproximan con los saltos de altura y los cambios de clasificación
del vuelo. Las alturas de calzada, acera, rampa y cota baja se ajustan por separado.
"""
from medidas import *
import shapely as sh
from shapely import constrained_delaunay_triangles
from collections import Counter
import zstandard,base64
def borde(u):
 return np.interp(u,[-14,-8,3.98,7,23,58,66],[-15.46,-16.37,-17.5,-17.67,-17.6,-17.27,-17.18])
def pas(u):
 return np.interp(u,[-14,-8,4,8,24,57,65],[-13.76,-14.85,-15.86,-15.98,-15.83,-15.52,-15.48])
def borde2(u):
 return np.interp(u,[-14,-7,4,9,24,38,61,66],[-12.75,-13.75,-14.27,-14.25,-14.22,-14.07,-13.99,-13.94])
def z_via(u):
 return np.interp(u,[-15,0,9,26,40,52,59,65,68],[68.66,69.58,70.2,71.29,72.19,72.99,73.53,73.98,74.29])
def z_media(u):
 return np.interp(u,[-12,0,4,7,11,15,20,25,30,35,40,48,54,60,63,65,68],
    [65.33,65.41,65.42,65.84,66.30,66.89,67.58,68.32,69.1,69.79,70.5,71.7,72.58,73.57,73.98,74.09,74.31])

def cantil(u):
    return np.interp(u,[-11,-6,-2,.74,2.1,7,23,34.4,36.3,38.5,40.5,52,61.55,62.2,65.61],
        [7.6,5.92,5.92,5.94,8.17,8.21,8.29,8.37,8.39,8.57,11.21,11.29,11.42,11.46,11.50])
# En los dos extremos se conserva la retícula general fuera de la zona medida.
def nodos():
    us=[-6.15,-3,-1.05,.74,2.1,3.415,5.4,6.65,8.49,10.7,12.43,15.03,17.35,18.9,20.4,22,24,25.79,26.99,29,30.85,32.06,34.4,
           35.6,36.3,37.28,38.50,39.12,40.5,42.45,44.2,45.95,47.55,49.8,51.25,52.60,54.29,56.25,57.82,59.31,60.56,61.55,62.20,63.62,64.57,65.53]
    out=[]
    for a,b in zip(us,us[1:]):
        out.extend(np.linspace(a,b,int(np.ceil((b-a)/1.06)),endpoint=False))
    return np.round([*out,us[-1]],5)
def perfiles(p):
    x,y,z=p[:,:3].T
    # Usar el 80 % con una reserva determinista por índice de retorno.
    entero=p[:,4].astype(np.uint32)
    sel=(entero%5)!=1
    via=z_via(x);rampa=z_media(x)
    pared=pas(x);cinta=borde2(x);cal=borde(x)
    detras=cantil(x)
    centro=sel&(x>-8)&(x<66.6)
    def corregir(hip,mask,steep=.19):
        # Tendencia inicial y residuo local mediano sin confundir los niveles de la calle.
        qs=centro&mask&(abs(z-hip)<steep)
        xx=x[qs];e=(z-hip)[qs]
        def evaluar(k,h=1.61):
            yy=e[abs(xx-k)<h]
            if len(yy)<4:yy=e[abs(xx-k)<h*1.6]
            return np.median(yy) if len(yy) else 0.
        return evaluar
    eje=corregir(via,(y>=-22.6)&(y<-19.55))
    pie=corregir(via,(y>=-19.42)&(y<cal-.45))
    ac=corregir(via+.111,(y>cal+.35)&(y<pared-.21))
    ram=corregir(rampa,(y>pared+.22)&(y<cinta-.23))
    calle=corregir(65.366,(y>cinta+.29)&(y<-11.24))
    centro1=corregir(65.33,(y>.54)&(y<3.86))
    centro2=corregir(65.36,(y>=3.65)&(y<5.68))
    cc=corregir(via+.75,(abs(y-cal)<.27))
    pa=corregir(via+1.12,(abs(y-pared)<.19))
    # Cota de pie de trasdós, sin incluir árboles y sin mover la junta de borde.
    def serie(u):
        a,b,c=borde(u),pas(u),borde2(u)
        d=cantil(u)
        ria=z_via(u)
        H=ria+ac(u)+.111;R=z_media(u)+ram(u)
        T=65.366+calle(u)
        L=65.33+centro1(u);P=65.36+centro2(u)
        if u>61.5:
            R=H+(R-H)*np.clip((64.-u)/2.5,0.,1.)
        if u<4.2:
            R=T+(R-T)*np.clip((u-1.6)/2.6,0.,1.)
        # Encuentro septentrional. Al llegar al otro cuerpo la plataforma se prolonga.
        zlow=altura(xy([u,d+.76]))[0]
        fondo=altura(xy([u,13.18]))[0]
        if u<=61.55:
            q=z[(abs(x-u)<1.86)&(y>=d+.25)&(y<d+2.7)&(z<62.12)&(z>59.9)&sel]
            zlow=float(np.median(q)) if len(q)>1 else min(zlow,61.48 if u<1.6 else 60.92)
        elif u<63:zlow=min(zlow,61.44)
        zedge=np.interp(u,[-5,1.77,2.1,34,36.3,38.5,40.5,61,64],[65.32,65.28,65.10,65.13,65.02,65.02,65.31,65.26,65.25])
        # Para evitar triángulos largos dentro de las huellas usamos dos hileras interiores.
        col=[
            [-24.36,altura(xy([u,-24.36]))[0]],[-23.1,ria+eje(u)-.042],[-21.,ria+eje(u)],
            [-19.45,ria+.58*pie(u)+.42*eje(u)],[a-.32,ria+pie(u)],
            [a-.19,H-.017],[a+.15,H],[b-.11,H],[b-.015,H-.003],
            [b+.062,R+.006],[(b+c)*.5,R],[c-.078,R-.006],[c-.021,R-.007],
            [c+.053,T+.009],[c+.5,T+.003],[-12.21,T],[-10.22,T-.018],
            [-7.2,T-.043],[-3.9,L-.035],[-1.28,L-.005],[.66,L],[3.5,(L+P)*.5],[5.41,P]]
        j=np.interp(u,[-5,.74,2.10,34.4,36.3,38.5,40.5,61.55,65.53],[5.58,5.62,6.12,6.35,6.39,6.52,10.03,10.26,10.34])
        col.extend([[j,P-.011],[j+.073,zedge+.015],[(j+d)*.5,zedge],[d-.07,zedge],
            [d+.033,zlow],[d+.41,zlow],[d+.92,zlow],[min(d+1.50,13.07),zlow],[13.18,fondo]])
        # En las superficies que ya quedan correctamente resueltas se respeta la sección
        # anterior. Ninguna muestra cruza a la otra cara de un muro.
        estaciones=list(range(4))+[14,15,16,19,20,21,22,28,29,30]
        apoyo=altura(xy([[u,col[q][0]]for q in estaciones]))
        for q,z0 in zip(estaciones,apoyo):
            if q>=28:
                if abs(z0-zlow)<.52:col[q][1]=z0
                continue
            if abs(z0-col[q][1])<.077:
                col[q][1]=.78*z0+.22*col[q][1]
        assert np.min(np.diff(np.asarray(col)[:,0]))>.017, (u,j,d,col)
        extra=dict(borde=a,paso=b,talud=c,extremo=d,via=ria+eje(u),acera=H,rampa=R,baja=T,plaza=P,
           piedra=ria+.75+cc(u),antepecho=ria+1.12+pa(u),pie=zlow,frente=zedge)
        return [[u,v,h]for v,h in col],extra
    return serie
def tira(d,numero):
    inicio,fin={1:(3,16),2:(22,30),3:(0,d.shape[1])}[numero]
    d=d[:,inicio:fin].copy()
    if numero==1:
        d[:,0,1]=d[:,1,1]-.392
        d[:,-1,1]=d[:,-2,1]+.46
    for j in [0,-1]:
        t=altura(xy(d[:,j,:2]))
        sel=abs(t-d[:,j,2])<(.12 if numero==1 else .27)
        d[sel,j,2]=t[sel]
    N,K=d.shape[:2]
    en=enu(d.reshape(-1,3)).round(6)
    v=en.tolist();tri=[]
    for i in range(N-1):
        for j in range(K-1):
            # El tipo se conserva en las dos caras de la misma franja.
            a=i*K+j;b=a+1;c=a+K+1;e=a+K
            tri.extend([[a,b,c,inicio+1+j],[a,c,e,inicio+1+j]])
    contorno=[*range(K),*(h*K+K-1 for h in range(1,N)),*range(N*K-2,(N-1)*K-1,-1),*(h*K for h in range(N-2,0,-1))]
    pol=Polygon(en[contorno,:2])
    assert pol.is_valid and pol.exterior.is_ccw
    # Se retiran solo celdas completas de 0,50 m, sin redondear las líneas de cambio de pendiente.
    col,row=np.meshgrid(np.arange(610),np.arange(610))
    w=contains_xy(pol.buffer(.857,join_style='mitre'),-152.25+.5*col,152.25-.5*row)
    ids=np.column_stack(np.where(w)).tolist()
    lineas=set()
    for i,j in ids:
        q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
        for a,b in zip(q,q[1:]+q[:1]):
            if (b,a)in lineas:lineas.remove((b,a))
            else:lineas.add((a,b))
    mapa=dict(lineas)
    assert len(mapa)==len(lineas)
    o=min(mapa);cinta=[o]
    while mapa[cinta[-1]]!=o:
        cinta.append(mapa[cinta[-1]])
        assert len(cinta)<=len(mapa)
    assert len(cinta)==len(mapa)
    bordes=[]
    for i,j in cinta:
        bordes.append(len(v));v.append([j*.5-152.5,152.5-i*.5,float(casco[i,j])])
    a=np.asarray(v)[:,:2]
    indices={tuple(p):i for i,p in enumerate(a)}
    correa=Polygon(a[bordes],[a[contorno]])
    assert correa.is_valid and correa.area>0 and len(indices)==len(a)
    for cara in constrained_delaunay_triangles(correa).geoms:
        f=[indices[x]for x in list(cara.exterior.coords)[:3]]
        if not cara.exterior.is_ccw:f.reverse()
        tri.append([*f,0])
    t=np.asarray(tri)[:,:3]
    superficies=.5*np.linalg.det(a[t[:,1:]]-a[t[:,0:1]])
    assert min(superficies)>0 and abs(sum(superficies)-.25*len(ids))<.00001
    aristas=Counter((k,j) for f in t.tolist() for k,j in zip(f,f[1:]+f[:1]))
    assert max(aristas.values())==1 and sum((x,y)not in aristas for y,x in aristas)==len(cinta)
    area=dict(celdas=ids,vertices=v,triangulos=tri)
    return area,dict(m2=sum(superficies),celdas=len(ids),puntos=len(v),triangulos=len(tri),junta=len(cinta),
        area_minima=float(min(superficies)),columnas=K,estaciones=N)
def vado(p):
    # Acceso al testero por el Vado. El borde de la plataforma cambia de dirección
    # y separa el paso a cota de la puerta del terreno que cae hacia el este.
    x,y,z=p[:,:3].T
    out=[]
    apoyo=[85.6,86.6,88.65,90.23,91.51,94.14,97.52,99.36,101.65,103.75]
    ruta=[70.832,70.816,70.802,70.927,71.076,71.488,71.978,72.274,72.567,72.884]
    limite=[4.90,4.92,4.78,4.61,4.28,3.54,3.26,3.22,3.26,3.43]
    pie=[67.86,67.86,68.12,68.28,68.53,69.46,70.16,70.31,70.86,71.14]
    for u in np.linspace(85.84,103.75,43):
        h=np.interp(u,apoyo,ruta);v=np.interp(u,apoyo,limite)
        # Ajuste al vuelo más reciente. Solo se usan puntos a la vista por encima de la plataforma.
        e=(p[:,4].astype(np.uint32)%5!=1)&(abs(x-u)<.69)&(y>.45)&(y<v-.31)&(abs(z-h)<.139)
        if e.sum()>3:h+=np.median((z-np.interp(x,apoyo,ruta))[e])*.75
        bajo=np.interp(u,apoyo,pie)
        col=[[-.12,h+.096],[.55,h+.024],[1.56,h+.012],[2.51,h],
             [v-.23,h-.009],[v-.037,h-.003],[v+.065,bajo+.11],[v+.6,bajo]]
        # El plano de aproximación conserva el bombeo observado de la calle
        # fuera de la franja de caída. La antigua interpolación enterraba la jamba.
        grid=altura(xy([[u,Y]for Y,_ in col]))
        for j in range(6):
            if u>88.21 and abs(col[j][1]-grid[j])<.17:col[j][1]=grid[j]
        out.append([[u,Y,Z]for Y,Z in col])
    return np.array(out)
def montar(p):
    us=nodos()
    f=perfiles(p)
    filas,extras=zip(*(f(u)for u in us))
    d=np.array(filas)
    serie=[dict(u=round(u,5),**{k:round(float(n),6)for k,n in q.items()})for u,q in zip(us,extras)]
    a,b=tira(d,1);c,g=tira(d,2)
    a['celdas'].extend(c['celdas'])
    m=len(a['vertices'])
    a['vertices'].extend(c['vertices'])
    a['triangulos'].extend([[u+m,v+m,w+m,t]for u,v,w,t in c['triangulos']])
    e,h=tira(vado(p),3)
    a['celdas'].extend(e['celdas'])
    assert len({tuple(t)for t in a['celdas']})==len(a['celdas'])
    m=len(a['vertices'])
    a['vertices'].extend(e['vertices'])
    a['triangulos'].extend([[u+m,v+m,w+m,40+t if t else 0]for u,v,w,t in e['triangulos']])
    out={k:b[k]+g[k]+h[k]for k in('m2','celdas','triangulos','puntos','junta')}
    out['perfiles']=[b,g,h]
    return a,serie,out
def publicar(raiz,destino):
    p=np.load(raiz/'eco3.npy')
    area,s,b=montar(p)
    emitir(area,s,b,destino)
def emitir(area,s,b,destino):
    # El contrato que lee la malla común exige terreno=0. La banda de
    # pavimento se usa por separado en el estudio de arquitectura.
    area['franjas']=[t[3] for t in area['triangulos']]
    for t in area['triangulos']:t[3]=0
    datos=(json.dumps(area,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
    z=zstandard.ZstdCompressor(level=18).compress(datos)
    assert zstandard.ZstdDecompressor().decompress(z)==datos
    a={'ejes_uv':[A.tolist(),U.tolist(),V.tolist()],'lienzo':base64.b64encode(z).decode()}
    destino.mkdir(exist_ok=True,parents=True)
    (destino/'Calzada.json').write_bytes(datos)
    escribir(destino/'Perfiles.json',s)
    escribir(destino/'Topografia.json',a)
    b['sha256']=sha(destino/'Calzada.json')
    escribir(destino/'Dominio.json',b)
    print(b)
if __name__=='__main__':publicar(Path(sys.argv[1]),Path(sys.argv[2])if len(sys.argv)>2 else aqui)
