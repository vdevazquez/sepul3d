"""Cubiertas escalonadas. Cada cuerpo debe estar respaldado por clase edificio.
Los cortes candidatos siguen los frentes o las normales y líneas de cota
de los planos medidos. Selección en el subconjunto de ajuste de la nube.
"""
from red import *
def giros(poly,planos):
    ang=[]
    # Pendientes y perímetros locales. Reunir hipótesis paralelas.
    for ring in [poly.exterior,*poly.interiors]:
        for v in np.diff(np.asarray(ring.coords),axis=0):
            if np.linalg.norm(v)>.64:ang.append((np.linalg.norm(v),np.arctan2(v[1],v[0])))
    for j,g in enumerate(planos[:7]):
        if np.linalg.norm(g[:2])>.065:ang.append((6./(1+j*.7),np.arctan2(g[1],g[0])))
    usados=[]
    for _,a in sorted(ang,reverse=True):
        if any(abs(np.sin(2*(a-b)))<.081 for b in usados):continue
        usados.append(a)
        n=np.array([np.cos(a),np.sin(a)])
        yield n;yield np.array([-n[1],n[0]])
        if len(usados)>=6:return
def candidatos(q,G,ns,corte=16):
    # Coste de ambas mitades al probar planos solos y pares.
    Y=matriz(q)@G.T
    z=q[:,2]
    def opciones():
        for j in range(len(G)):yield Y[:,j]
        for j,k in itertools.combinations(range(min(10,len(G))),2):
            a=Y[:,j];b=Y[:,k]
            if np.count_nonzero(a<b-.052)<5 or np.count_nonzero(a>b+.052)<5:continue
            yield np.minimum(a,b);yield np.maximum(a,b)
    delta=robusto(np.stack(list(opciones()),1)-z[:,None])
    buenos=np.sum(delta<.275,axis=0)
    delta=delta[:,buenos>=max(7,len(z)*.023)]
    if not delta.size:return []
    total=delta.sum(0)
    def evaluar(n):
        pos=q[:,:2]@n
        ids=np.argsort(pos)
        a=pos[ids]
        d=delta[ids].cumsum(axis=0)[:-1]
        coste=d.min(axis=1)+(total-d).min(axis=1)
        opciones=[]
        for j in range(3):
            indices=coste[corte-1:len(q)-corte]
            if not len(indices):break
            k=indices.argmin()+corte-1
            if coste[k]>total.min()-max(3.,.017*len(q)):break
            valor=(a[k]+a[k+1])*.5
            ganancia=total.min()-coste[k]
            if a[k+1]-a[k]>.0001:opciones.append((ganancia,np.r_[n,-valor]))
            coste[abs(a[:-1]-valor)<.64]=np.inf
        return opciones
    lista=[r for n in ns for r in evaluar(n)]
    lista.sort(key=lambda t:-t[0])
    formas=[];ejes=[]
    for ahorro,r in lista:
        mask=matriz(q)@r<0
        if any(min(np.sum(a!=mask),np.sum(a==mask))<max(5,.038*len(q)) for a in formas):continue
        formas.append(mask);ejes.append((ahorro,r))
        if len(ejes)>=4:break
    return ejes
def clasificar(q,G,n=8):
    Y=matriz(q)@G.T
    z=q[:,2]
    k=abs(Y-z[:,None])
    # Prioridad al plano con mayor apoyo. Suprimir candidatos casi idénticos.
    falta=np.ones(len(q),bool)
    ids=[]
    for _ in range(n):
        s=np.maximum(0,1-(k[falta]/.148)**2).sum(axis=0)
        j=s.argmax()
        if s[j]<7. or j in ids:break
        ids.append(j)
        falta&=k[:,j]>.136
        if not falta.any():break
    if not len(ids):return None
    h=G[ids]
    opciones=[]
    for signo in [-1,1]:
        modelo=signo*Y[:,ids]
        for m in range(1,min(len(ids),4)+1):
            for ix in itertools.combinations(range(min(6,m+2,len(ids))),m):
                if not 0 in ix:continue
                c=robusto(signo*np.min(modelo[:,ix],axis=1)-z)
                score=np.sum(c)+.008*len(q)*(m-1)+.72*(m-1)
                opciones.append((float(score),h[list(ix)],(tuple(range(m)),),signo,c))
    mejor=min(opciones,key=lambda t:t[0])
    return mejor
def calcular(q,g,cuenta=True):
    ini=clasificar(q,g)
    if ini is None:return None
    coste,G,grupos,signo,c=ini
    if cuenta and coste>max(.055*len(q),7):
        mas=[]
        for t,l in adicionales(q,g[:8]):
            x,p,ids,f,e=adoptar(q,g,t,l)
            if len(q)<12*len(p):continue
            d=robusto(e)
            val=d.sum()+.008*len(q)*(len(p)-1)+.72*(len(p)-1)+.92*(len(ids)-1)
            mas.append((val,p,ids,f,d))
        if mas:
            coste,G,grupos,signo,c=min([ini]+mas,key=lambda t:t[0])
    return {'planos':G.round(8).tolist(),'grupos':grupos,'forma':signo,'n':len(q),'gasto':round(float(coste),4)}
def derivar(q,g,pol,prof=0):
    # Reordenar por soporte, conservando el ajuste del conjunto.
    pesos=(abs(matriz(q)@g.T-q[:,2,None])<.126).sum(axis=0)
    g=g[np.argsort(-pesos,kind='stable')[pesos[np.argsort(-pesos,kind='stable')]>=9]]
    if not len(g):return None
    modelo=calcular(q,g)
    if modelo is None or prof>=5 or len(q)<42 or len(g)<2 or modelo['gasto']<max(6.,len(q)*.058):return modelo
    splits=candidatos(q,g,giros(pol,g),corte=max(17,int(.044*len(q))))
    if not splits:return modelo
    candidatos_modelos=[]
    for _,r in splits:
        mask=matriz(q)@r<0
        costes=[calcular(b,g,False)for b in (q[mask],q[~mask])]
        if None in costes:continue
        c=sum(t['gasto'] for t in costes)
        candidatos_modelos.append((c,r,mask))
    if not candidatos_modelos:return modelo
    mejor,divisor,a=min(candidatos_modelos,key=lambda t:t[0])
    izquierda=derivar(q[a],g,pol,prof+1)
    derecha=derivar(q[~a],g,pol,prof+1)
    if izquierda is None or derecha is None:return modelo
    coste=izquierda['gasto']+derecha['gasto']+4.3+.0123*len(q)
    if modelo['gasto']<coste:return modelo
    return dict(corte=divisor.round(10).tolist(),hijos=[izquierda,derecha],n=len(q),gasto=round(coste,4))
def hojas(datos):
    if 'hijos' not in datos:yield datos;return
    for hijo in datos['hijos']:yield from hojas(hijo)
def evaluar_recortes(X,datos):
    if datos.get('anexos'):
        z=evaluar_recortes(X,{k:v for k,v in datos.items()if k!='anexos'})
        for t in datos['anexos']:
            m=contains_xy(Polygon(t['anillo']),X[:,0],X[:,1])
            z[m]=X[m]@t['plano']
        return z
    if 'hijos'not in datos:return evaluar_planos(X@np.array(datos['planos']).T,datos['grupos'],datos['forma'])
    a=X@datos['corte']<0
    z=np.empty(len(X))
    z[a]=evaluar_recortes(X[a],datos['hijos'][0])
    z[~a]=evaluar_recortes(X[~a],datos['hijos'][1])
    return z
def informe(i,datos,q):
    p=huella(i)
    it,ic,_=separacion(i,q)
    a=q[it,:3];b=q[ic,:3]
    R=a[:,2]-evaluar_recortes(matriz(a),datos)
    C=b[:,2]-evaluar_recortes(matriz(b),datos)
    u=soporte(a,b)
    con=abs(C[u])
    van=abs(R)<.24
    X=testigos(p)
    d=cKDTree(a[van,:2]).query(X)[0]
    h=dict(n_partes=len(list(hojas(datos))),puntos=len(a),apoyados=int(np.sum(van)),distancia=stats(d),
        n_total=len(q),ajuste=stats(abs(R)),compatible=stats(con),error=round(float(robusto(R).mean()),4),calibracion=stats(abs(C)))
    try:
        comprobar(np.mean(van)>.695,'poco respaldo')
        comprobar(len(con)>=max(4,len(C)*.53)and np.median(con)<.115 and np.mean(con>.54)<.12 and np.percentile(con,87)<.291,'calibración')
        comprobar(max(d)<2.57 and np.percentile(d,95)<1.76,'zona sin respaldo')
        comprobar(np.mean(abs(C)<.38)>.65,'dispersión')
        reunidos=np.vstack([a,b])
        incierto=abs(np.r_[R,C])>.75
        if np.any(incierto):
            t=reunidos[incierto]
            t=t[distance(points(t[:,:2]),p.boundary)>.65]
            if len(t):comprobar(max(cKDTree(t[:,:2]).query_ball_point(t[:,:2],1.2,return_length=True))<9,'otra concentración')
        k='posible'
    except Aplazar as a:k=str(a)
    h['resumen']=k
    return h
def barrer(origen,destino,lista=None):
    inicio=time.monotonic()
    destino.mkdir(exist_ok=True,parents=True)
    A=leer(origen/'A/Planos.json')
    B=leer(origen/'B/Resultado.json')
    pos=[int(i) for i in B if B[i]!='ajustada'and i in A]
    resultados={};reg={};cu=Counter();s=Counter()
    with np.load(origen/'Nuevas.npz')as f:
        for i in lista or sorted(pos,key=lambda k:-A[str(k)]['area_m2']):
            p=huella(i)
            q=f[str(i)];it,_,_=separacion(i,q)
            g=np.array(A[str(i)]['todos'])
            d=derivar(q[it,:3],g,p)
            if d is None:continue
            r=informe(i,d,q)
            k=r['resumen'];cu[k]+=1;s[k]+=p.area
            resultados[i]=d;reg[i]=r
            if len(reg)<17 or len(reg)%20==0:print(len(reg),i,r['n_partes'],r['error'],k,'tiempo',round(time.monotonic()-inicio,1),cu,flush=True)
            if len(reg)%20==0:escribir(destino/'Cuerpos.json',resultados)
    escribir(destino/'Cuerpos.json',resultados);escribir(destino/'Aptitud.json',reg)
    print(cu,{k:round(s[k]) for k in s},round(time.monotonic()-inicio,1))
if __name__=='__main__':barrer(Path(sys.argv[1]),Path(sys.argv[2]),list(map(int,sys.argv[3:])))
