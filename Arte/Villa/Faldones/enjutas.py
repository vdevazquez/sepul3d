"""Envolventes locales de planos. Los términos se ordenan con la primera muestra.
El techo en dos planos puede ser una cumbrera o una limahoya. Se admiten
intersecciones de varios planos y cuerpos si el modelo continuo explica el vuelo.
"""
from planos import *
def evaluar_planos(Y,grupos,signo):
    return signo*np.maximum.reduce([(signo*Y[:,ids]).min(axis=1) for ids in grupos])
def costes(Y,z,alto=1.):
    d=Y-z
    return (np.minimum(1,np.abs(d)/.27)**1.62*np.where(d>.0,alto,1)).mean(-1)
def bases_min(n):
    return [idx for k in range(1,min(n+1,6))for idx in itertools.combinations(range(n),k)]
def elegir_grupos(X,g,z,signo):
    Y=signo*(X@g.T);h=z*signo
    n=min(len(g),8)
    # Insistir solo en los subconjuntos que tengan apoyo en el interior.
    sets=bases_min(n)
    T=np.minimum.reduceat(Y.T[np.concatenate(sets)],np.cumsum([0]+[len(q)for q in sets[:-1]]),axis=0)
    coste=np.empty(len(sets))
    limite=max(5,.015*len(h))
    coincide=np.sum(abs(T-h)<.12,axis=1)
    exceso=np.mean(T>h+.28,axis=1)
    permitido=(coincide>=limite)&(exceso<.34)
    if not permitido.any():return []
    S=[s for j,s in enumerate(sets) if permitido[j]]
    T=T[permitido]
    k=np.array([len(s)for s in S])
    # Dividir costes por selección greedy con correcciones de cada pasada.
    todos=[]
    for penal in [1.32,2.85]:
        actual=np.full(len(h),-np.inf)
        ids=[]
        for _ in range(7):
            r=costes(np.maximum(T,actual),h,penal)+.0035*k
            ganador=int(r.argmin())
            if ganador in ids or r[ganador]-.0035*k[ganador]>costes(actual,h,penal)-.007:break
            ids.append(ganador)
            actual=np.maximum(actual,T[ganador])
            if r[ganador]<.024:break
        if not ids:continue
        for _ in range(3):
            y=False
            for j in ids[:]:
                demas=[t for t in ids if t!=j]
                if not demas:continue
                anterior=np.max(T[demas],axis=0)
                c=costes(np.maximum(T,anterior),h,1)+.0035*k
                ganador=int(c.argmin())
                if costes(anterior,h)<=c[ganador]+.006:ids=demas;y=True
                elif c[ganador]+.0001<c[j]:
                    ids=demas+[ganador];y=True
            if not y:break
        todo=[S[j]for j in ids]
        # Los planos ausentes de la salida no deben contaminar el atlas.
        for j in range(len(todo)):
            for v in list(todo[j]):
                if len(todo[j])<=1:break
                resto=[tuple(t for t in r if t!=v)if k==j else r for k,r in enumerate(todo)]
                test=evaluar_planos(Y,resto,1)
                if costes(test,h)<costes(evaluar_planos(Y,todo,1),h)+.0034:todo=resto
        todos.append(todo)
    return todos
def adicionales(pts,g):
    # Recorte determinista para no sobrerrepresentar las huellas grandes.
    h=pts[::1+len(pts)//1750]
    for signo in [-1,1]:
        for q in elegir_grupos(matriz(h),g,h[:,2],signo):yield q,signo
def adoptar(pts,g,grupos,signo):
    ids=sorted({k for t in grupos for k in t})
    p=np.asarray(g[ids])
    s=[tuple(ids.index(k)for k in q) for q in grupos]
    dz=evaluar_planos(matriz(pts)@p.T,s,signo)-pts[:,2]
    c=costes(dz,0)+.0045*(len(ids)-1)+.002*sum(len(j)for j in s)+.004*(len(s)-1)
    return (float(c),p,s,signo,dz)
def comparar(i,datos,q):
    p=huella(i)
    pts=q[:,:3]
    it,ic,iv=separacion(i,pts)
    h=pts[it]
    g=np.array(datos['todos'])
    s=np.array(datos['planos'])
    signo=datos['forma']
    candidatas=[adoptar(h,s,[tuple(range(len(s)))],signo)]
    if len(g)>=3 and candidatas[0][0]>.044:
        candidatas.extend(adoptar(h,g,t,l)for t,l in adicionales(h,g))
    c,grupo,terminos,j,r=min(candidatas,key=lambda a:a[0])
    def medir(pts):return evaluar_planos(matriz(pts)@grupo.T,terminos,j)-pts[:,2]
    f=medir(pts[ic])
    mc=soporte(h,pts[ic])
    dc=stats(abs(f))
    ef=stats(abs(f[mc]))
    info=dict(forma=j,planos=grupo.round(8).tolist(),grupos=terminos,total=len(g),error=round(float(c),5),
       area_m2=round(p.area,3),n_total=len(q),calibracion=dc,compatible=ef,numero=len(grupo))
    return info
def optimizar(origen,salida,lista=None):
    todo,buenas,iniciales=regiones()
    ini=time.monotonic();datos={};sin=[];c=Counter();s=Counter()
    A=leer(origen/'A/Planos.json')
    with np.load(origen/'Nuevas.npz')as f:
        for i in lista or todo+buenas:
            if str(i)not in A:continue
            if len(datos)%100==99:print('Partes',len(datos),round(time.monotonic()-ini,1),c,flush=True)
            q=f[str(i)]
            z=comparar(i,A[str(i)],q)
            datos[i]=z
            if i in buenas:continue
            k='plano'if len(z['planos'])==1 else 'dos' if len(z['planos'])==2 else 'varios'
            n=z['compatible']
            if not n['n']or n['p95']>.29 or z['error']>.19:k='parcial'
            c[k]+=1;s[k]+=huella(i).area
    salida.mkdir(exist_ok=True,parents=True)
    escribir(salida/'Planos.json',datos)
    print(c,{k:round(s[k])for k in s},len(datos),round(time.monotonic()-ini,2))
if __name__=='__main__':optimizar(Path(sys.argv[1]),Path(sys.argv[2]),list(map(int,sys.argv[3:])))
