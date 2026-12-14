"""Despiece de la superficie levantada. Las bandas de color se mantienen
fuera de la colisión, desplazadas solo unos milímetros de la rasante.
"""
from calle import *
from rampa import borde
def guardar(nombre,datos):
    (fuera/(nombre+'.json')).write_text(json.dumps(datos,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf-8')
def extraer_malla(verts,caras):
    pt,ids=np.unique(caras,return_inverse=True)
    t=ids.reshape(-1,3).tolist()
    aristas=Counter((k,j) for f in t for k,j in zip(f,f[1:]+f[:1]))
    borde=[(i,j)for i,j in aristas if (j,i)not in aristas]
    assert max(aristas.values())==1 and len({i for i,j in borde})==len(borde)
    return dict(puntos=verts[pt].round(6).tolist(),caras=t,borde=borde)
def emision():
    cur=leer(fuera/'Calzada.json')
    bas=leer(casa/'Ortigales/Calzada.json')
    pts=np.array(cur['vertices']);t=np.array(cur['triangulos'])[:,:3]
    J=np.asarray(cur['franjas'])
    u,v=uv(pts[t].mean(axis=1)).T
    # Respeto de las dos aberturas del pretil y del rellano del nº 4.
    piezas={}
    def bloque(nombre,a):
        piezas[nombre]=extraer_malla(pts,t[a&(J>0)])
    paso=(u>53.16)&(u<60.055)
    acera=((u>14.18)&(u<53.16))|((u>60.055)&(u<70.43))
    bloque('acera',acera&(J>=16)&(J<=21))
    bloque('bordillo',acera&(J>=22)&(J<=23))
    bloque('entrada',paso&(J<=23))
    bloque('porton',(u>7.238)&(u<14.18)&(J<=23))
    bloque('lateral',(u<7.238)&(J<=23))
    bloque('asfalto',J>=24)
    # Continuar el asfalto con la misma muestra lateral en el eje y en
    # la junta del lado de Ortigales. Mantener el armazón bajo el pretil.
    def proyectar(q):
        t=xy(q)
        y=altura(t)
        for zona in [f,g]:
            a=zona(t,False)
            y=np.where(np.isfinite(a),a,y)
        return np.c_[t,y]
    f=localizador(cur);g=localizador(bas)
    # Rodadas del costado del taller. La fotografía 1601 fija la partición
    # de la franja. Solo se dispone de pocas trazas verdes en el vuelo.
    rng=np.random.default_rng(40227787)
    def cauce(z):
        return np.interp(z,[28.33,30.23,31.54,34.,36.6,37.94,38.94],[9.28,9.43,9.514,9.777,10.06,10.642,12.21])
    def ribera(z):
        return np.interp(z,[28.88,29.52,30.56,36.825,37.3],[11.066,11.156,11.318,12.173,12.18])
    def margen(z):
        return eje_cuenca(z)+.357
    def franja(nombre,t,traza):
        n=4
        series=[];caras=[]
        for i,z in enumerate(t):
            a,b=traza(z)
            for u in np.linspace(a,b,n):series.append((u,-z))
            if i:
                for j in range(n-1):
                    k=(i-1)*n+j
                    caras.extend([[k,k+1,k+n+1],[k,k+n+1,k+n]])
        e=proyectar(series)
        cara=np.array(caras)
        r=.5*np.linalg.det(e[cara[:,1:],:2]-e[cara[:,0:1],:2])
        assert r.min()>1e-4,(nombre,r.min())
        piezas[nombre]=extraer_malla(e,caras)
        return e[::n],e[n-1::n]
    # Cerrar el hueco entre el final de la cuadrícula fina y los portales
    # de la parte 810. El plano de pared es la recta del plano catastral.
    xs=estaciones()
    eje=xs[(xs>=53.16)&(xs<=60.055)]
    filas=11
    atras=[[x,y]for x in eje for y in np.linspace(-34.402+(x-53.733)*.3707,-31.13,filas)]
    caras=[]
    for i in range(len(eje)-1):
        for j in range(filas-1):
            k=i*filas+j
            caras.extend([[k,k+1,k+filas+1],[k,k+filas+1,k+filas]])
    piezas['anteportal']=extraer_malla(proyectar(atras),caras)
    brotes=[]
    for j,(a,b) in enumerate([(29.039,36.498),(28.715,37.868),(29.726,37.183)]):
        def seccion(z):
            t=np.clip(min((z-a)/.865,(b-z)/.51),.031,1.)
            if j==0:
                u=margen(z)-.018
                return u,u+t*(.542+rng.uniform(-.135,.083)+np.interp(z,[35.,36.5],[0,.144]))
            if j==1:
                u=cauce(z)+rng.uniform(-.059,.061)
                ancho=t*(.411+.024*np.sin(4*z)+rng.uniform(-.153,.076))
                return u-.512*ancho,u+.488*ancho
            u=ribera(z)+.035
            return u-t*(.535+rng.uniform(-.122,.046)),u
        t=np.linspace(a,b,int((b-a)*6)+1)
        ini,fin=franja('mancha'+str(j),t,seccion)
        m=rng.uniform(a,b,78 if j!=1 else 94)
        iz=uv(ini)[:,0];de=uv(fin)[:,0]
        norte=np.interp(m,t,iz);sur=np.interp(m,t,de)
        for pos,k in zip(proyectar(np.c_[rng.uniform(norte,sur),-m]),m):
            u,v=uv(pos.reshape(1,3))[0]
            if j==2 and k<31.069 and u<11.001:continue
            brotes.append([float(u),float(v),float(pos[2]),rng.uniform(.042,.151)])
    guardar('Brotes',np.round(np.array(brotes),5).tolist())
    xs=estaciones()
    N=12
    a=np.stack([[x,y]for x in xs for y in np.linspace(-20.3,borde(x)-.306,N)])
    e=proyectar(a)
    caras=[]
    for i in range(len(xs)-1):
        for j in range(N-1):
            k=i*N+j
            caras.extend([[k,k+1,k+N+1],[k,k+N+1,k+N]])
    piezas['asfalto2']=extraer_malla(e,caras)
    # Rematar el final de la acera junto a la curva hacia el Vado.
    x=np.arange(65.53,69.224,.226)
    f2=proyectar([[u,v]for u in x for v in [-17.487,-17.302,-17.051,-16.39,-15.86,-15.51]])
    m=6
    caras=[]
    for i in range(len(x)-1):
        for j in range(m-1):
            k=i*m+j
            caras.extend([[k,k+1,k+m+1],[k,k+m+1,k+m]])
    piezas['prolongacion']=extraer_malla(f2,caras)
    print([(k,len(w['caras'])) for k,w in piezas.items()])
    guardar('Pavimentos',piezas)
    guardar('Rozas',dict(canaleta=proyectar([[x,-24.68]for x in np.linspace(56.68,60.055,29)]).round(6).tolist(),
        borde_via=proyectar([[x,-24.015]for x in xs if x<=53.016 and x>=14.15]).round(6).tolist(),
        poste=proyectar([[53.545,-28.22]])[0].round(5).tolist(),
        contenedor=proyectar([[15.316,-26.632]])[0].round(5).tolist()))
    # Terreno de lectura local. Todos los contactos definitivos se montan por coser.py.
    cells=set(tuple(k) for k in cur['celdas']+bas['celdas'])
    v={};T=[]
    def k(p):
        c=tuple(p)
        if c not in v:v[c]=len(v)
        return v[c]
    def cuad(i,j):return k([j*.5-152.5,152.5-i*.5,float(casco[i,j])])
    I,J=np.meshgrid(np.arange(115,330),np.arange(286,516))
    u,y=uv(np.stack((J.ravel()*.5-152.25,152.25-I.ravel()*.5),1)).T
    for i,j in zip(I.ravel()[(-1<u)&(u<76)&(y>-44)&(y<-12)],J.ravel()[(-1<u)&(u<76)&(y>-44)&(y<-12)]):
        if (i,j)in cells:continue
        i,j=int(i),int(j)
        a,b,d,e=cuad(i,j),cuad(i+1,j),cuad(i+1,j+1),cuad(i,j+1)
        T.extend([[a,b,e],[b,d,e]])
    for mu in [cur,bas]:
        m=[k(q)for q in mu['vertices']]
        T.extend([m[a],m[b],m[c]]for a,b,c,_ in mu['triangulos'])
    guardar('Barrio',dict(puntos=list(v),caras=T))
if __name__=='__main__':emision()
