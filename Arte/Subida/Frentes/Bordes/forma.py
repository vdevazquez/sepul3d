"""Límites de lectura y prismas de prueba. En producción continúan las huellas y el suelo previos."""
from contraste import *
from shapely.ops import unary_union
def trazar(cp,d):
    # Cada nudo parte del lindero CP o de una sección ajustada de LiDAR.
    # El desplazamiento e de la tapia recoge la diferencia entre CP y la coronación observada.
    curva=Tramo(cp['506']['linde']);T={a['tramo']:a['coeficientes']for a in d['Cierre']['tramos']}
    h=lambda t,k:float(T[t][0]+k*T[t][1])
    K=[[.62,.21,h('O1',.62),'O1'],[2.26,.23,h('O1',2.26),'O1'],[3.30,.26,h('O2',3.3),'enlace'],[4.45,.29,h('O2',4.45),'O2'],
       [6.82,.33,h('O2',6.82),'O2'],[8.66,.21,h('O3',8.66),'O3'],[11.57,.42,h('L1',11.57),'enlace'],
       [13.12,.43,h('L1',13.12),'L1'],[15.51,.45,h('L1',15.51),'L1'],[17.17,.37,h('L1',17.17),'L1'],
       [19.03,-.12,97.96,'enlace']]
    for s in curva.s[8:]:
        # Los retornos se mezclan bajo las copas. El remate sigue la tendencia del grupo G.
        e=np.interp(s,[19.03,20.55,21.94,23.12,26.03],[-.12,-.29,-.13,.01,.00])
        K.append([s,e,h('G',s),'G'])
    v=[[*(curva.xy(s,e)),z,tag] for s,e,z,tag in K]
    # Banda de retornos de X -37.5 en el testero, hasta el encuentro con la planta de 0506.
    # El paño neutro de prueba separa esta huella de la calle adyacente.
    T0=d['Testero']['alto']['z']['cuantiles_0_05_50_95_100'][2]
    v=[[-37.456,25.395,T0,'testero'],[-37.457,26.80,T0,'testero'],[-37.343,27.17,101.914,'testero']]+v
    # Encuentro junto a F0507-00-004 según CP. El hueco enrejado queda fuera.
    v.append([-18.62,20.76,v[-1][2],'encuentro'])
    T={q['lado']:q['coeficientes'] for q in d['PI03']['ajustes']}
    h=lambda t,x,y:float(T[t][0]+np.dot(T[t][1:],[x,y] if t=='E'else[y]if t=='O'else[x]))
    # Tres alineaciones de coronación. La pared oriental tiene un ligero cambio de orientación.
    u=[]
    for x,y,t in [(-1.095,1.869,'O'),(-.57,6.43,'O'),(-.08,6.39,'N'),(1.19,6.09,'N'),(3.21,5.63,'N'),
                  (5.81,4.87,'N'),(6.96,4.47,'N'),(6.86,3.98,'E'),(6.47,2.52,'E'),(6.095,.473,'E')]:
        u.append([x,y,h(t,x,y),t])
    return {'Cierre':(v,.455),'Patio':(u,.54)}
def banda(datos,ancho):
    xy=np.array([p[:2]for p in datos]);h=np.array([p[2]for p in datos]);t=Tramo(xy)
    x=[];y=[];tag=[];s=[]
    for i,(a,b) in enumerate(zip(t.s,t.s[1:])):
        k=max(1,int(np.ceil((b-a)/.76)))
        for j in range(k):
            l=a+(b-a)*j/k;s.append(l)
            x.append(t.xy(l));y.append(np.interp(l,t.s,h));tag.append(datos[i+1][3])
    x.append(xy[-1]);y.append(h[-1]);s.append(t.s[-1]);x=np.asarray(x);y=np.asarray(y);s=np.asarray(s)
    N=t.n[np.clip(np.searchsorted(t.s,s+1.e-6,side='right')-1,0,len(t.n)-1)]
    Nprev=t.n[np.clip(np.searchsorted(t.s,s-1.e-6,side='right')-1,0,len(t.n)-1)]
    D=(N+Nprev)/np.sum((N+Nprev)*N,axis=1)[:,None]
    I=x-D*ancho*.5;U=x+D*ancho*.5
    def rep(i):return [U[i],U[i+1],I[i+1],I[i]]
    polys=[Polygon(rep(i))for i in range(len(x)-1)]
    for p in polys:assert p.is_valid and p.area>.007 and abs(p.area-p.convex_hull.area)<1.e-6
    uni=unary_union(polys)
    assert abs(sum(p.area for p in polys)-uni.area)<1e-7
    ground=M.suelo([I,x,U]).reshape(3,-1)
    # La prolongación inferior queda bajo el terreno existente. Se comprueba cada tramo a continuación.
    base=ground.min(axis=0)-.36
    return dict(posiciones=local(x),direcciones=local(D),alto=local(y),base=local(base),ancho=ancho,abscisa=local(s),tramos=tag,
                area_m2=round(uni.area,4),distancia_eje_m=round(uni.distance(LineString(M.eje)),4),libre_m=resumen(y-ground.max(axis=0)))
def perfil(datos,s):
    j=max(0,min(len(datos['tramos'])-1,int(np.searchsorted(datos['abscisa'],s,side='right')-1)))
    u=(s-datos['abscisa'][j])/(datos['abscisa'][j+1]-datos['abscisa'][j])
    def at(k):
        a,b=datos[k][j:j+2]
        return a*(1-u)+b*u
    return at('posiciones'),at('direcciones'),at('alto'),at('base')
if __name__=='__main__':
    cp=leer('Limites.json')['datos'];d=leer('Contraste.json')
    outputs={k:banda(a,b)for k,(a,b)in trazar(cp,d).items()}
    for k,data in outputs.items():
        print(k,data['area_m2'],data['libre_m'],data['distancia_eje_m'])
        # Se conserva el resguardo exterior de la tapa en los prismas de control. Cotas locales continuas por paño.
        clas=[];sm=[]
        for i,t in enumerate(data['tramos']):
            P=data['posiciones'];N=data['direcciones'];a=data['ancho']/2+.014
            q=np.array([P[i]+N[i]*a,P[i+1]+N[i+1]*a,P[i+1]-N[i+1]*a,P[i]-N[i]*a])
            plano=Polygon(q);assert plano.is_valid and abs(plano.area-plano.convex_hull.area)<.00001
            lo=min(data['base'][i:i+2]);hi=max(data['alto'][i:i+2])
            clas.append(dict(elemento=k+' '+t+' '+str(i),puntos=local(q),Zinferior=lo,Zsuperior=hi,alto=round(hi-lo,5)))
            sm.append(q)
        pu=unary_union([Polygon(q)for q in sm])
        print(k,'Prismas',len(clas),'espacio eje',round(pu.distance(LineString(M.eje)),3))
        if k=='Cierre':
            print('Separación a la reja',pu.distance(LineString([[-18.697,20.264],[-18.947,19.01]])))
        if '--guardar' in sys.argv:guardar('prismas_'+k.lower()+'.json',clas)
    if '--guardar'in sys.argv:guardar('Formas.json',outputs)
