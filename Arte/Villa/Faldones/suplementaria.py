"""Cruce auxiliar. El vuelo anterior se usa únicamente en la auditoría."""
from complemento import *
def apoyar(origen,destino,carpeta,lista=None):
    inicio=time.monotonic()
    destino.mkdir(exist_ok=True,parents=True)
    D=leer(origen/'D/Resultado.json')
    gr=np.load(carpeta/'Cotas.npy')*.01
    m=[];audit=[];razones={};c=Counter();s=Counter()
    with np.load(origen/'Nuevas.npz')as nube,np.load(origen/'Auxiliares.npz')as activos:
        for i in lista or regiones()[0]:
            p=huella(i)
            if D[str(i)]=='ajustada':continue
            try:
                f=nube[str(i)];g=activos[str(i)]
                comprobar(len(g)>=12 and len(g)+len(f)>=32,'faltan ecos de apoyo')
                q,split=ordenar(i,f,g)
                it,ic,iv=split
                c1=q[it,:3]
                G=planos(c1,17,11)
                comprobar(len(G)>0,'sin planos')
                d=derivar(c1,G,p)
                comprobar(d is not None,'sin expresión')
                cub,info=evaluar_control(i,p,d,q,gr,'2025 y ecos auxiliares',split=split)
                # Ante conflicto con una agrupación de la clase 6 prevalece la duda.
                v,t,l=[np.array(cub[k])for k in ('xyz','caras','borde')]
                a0,b0,_=separacion(i,f)
                estable=f[np.r_[a0,b0],:3]
                if len(estable)>=8:
                    geom=caras((v,t,l,cub['piso'],None))
                    if cub.get('medianeras'):geom=np.concatenate([geom,v[np.array(cub['medianeras'])]])
                    dist=distancia3d(geom,estable)
                    comprobar(np.median(dist)<.194 and np.mean(dist<.79)>.845,'conflicto con clase edificio')
                info['edificio']=len(f);info['auxiliares']=dict(Counter(map(int,g[:,7])))
                m.append(cub);audit.append(info)
                k='ajustada'
            except Aplazar as a1:k=str(a1)
            c[k]+=1;s[k]+=p.area;razones[i]=k
            if len(razones)%50==0:print(len(razones),len(m),round(time.monotonic()-inicio,1),flush=True)
    (destino/'Mallas.json').write_text(json.dumps(m,separators=(',',':'),allow_nan=False))
    escribir(destino/'Registro.json',audit)
    escribir(destino/'Resultado.json',razones)
    print(c)
    print({k:round(s[k])for k in s})
    print('Sin ecos de clase edificio',[(z['parte'],z['auxiliares'])for z in audit if z['edificio']==0])
if __name__=='__main__':apoyar(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),list(map(int,sys.argv[4:])))
