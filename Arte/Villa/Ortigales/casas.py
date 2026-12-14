"""Edificios junto a las dos calles de Ortigales.
Se conservan los seis vértices de cada parte catastral, sin limpiar alineaciones.
La separación entre los dos cuerpos adosados usa los extremos intermedios DGC.
"""
from medidas import *
import itertools
from cuerpos import cubierta,pared,triangulos,LineString,original
from superficie import separacion,validation
from envolvente import distancia3d
from scipy.optimize import least_squares
from vistas import k,k2,proyectar
# Vértices sucesivos en orden antihorario EN, semilla de las vertientes del ajuste.
sectores={
    'Ort1':(836,[0,5,4,3],[[0,.42,78.77],[0,-.415,74.41]]),
    'Ort2':(836,[1,0,3,2],[[0,.395,79.12],[0,-.407,74.73]]),
    'Ort3':(837,[0,5,4,3],[[-.006,.374,81.377],[.004,-.384,77.162]]),
    'Ort4':(837,[1,0,3,2],[[-.002,.371,81.634],[.005,-.37,77.65]]),
    'Vado':(838,[0,5,4,3,2,1],[[.046,-.367,76.898],[-.045,.363,80.728],[.362,.046,53.077],[-.364,-.045,108.79]])}
def posiciones(i,o):
    puntos=partes[i][1][0]
    return np.array([puntos[j]for j in o])
def forma(i,o):
    p=Polygon(posiciones(i,o))
    assert p.exterior.is_ccw
    return p
def gablete(i,o,inicio,muestra):
    pol=forma(i,o)
    def en_planta(f):
        q=xy(f)
        filtro=contains_xy(pol.buffer(-.21,join_style='mitre'),*q.T)
        return f[filtro&(f[:,3]==6),:3]
    actual,control=[en_planta(t)for t in muestra]
    y,a,t=separacion(i,actual)
    centro=uv(pol.centroid.coords)[0]
    def local(q):return np.c_[q[:,:2]-centro,np.ones(len(q))]
    ini=np.array(inicio);ini[:,2]+=ini[:,:2]@centro
    def techo(g,p):return np.min(local(p)@g.reshape(-1,3).T,1)
    def diferencia(c):return techo(c,actual[y])-actual[y,2]
    ajuste=least_squares(diferencia,ini.ravel(),loss='cauchy',f_scale=.048)
    assert ajuste.success
    g=ajuste.x.reshape(-1,3).copy()
    def z(q):return techo(ajuste.x,uv(q))
    # Una línea auxiliar por intersección conserva los quiebros en toda la triangulación.
    lineas=[]
    for j,k in itertools.combinations(range(len(g)),2):
        if j>=2:continue
        n=g[j]-g[k]
        a0=centro-n[:2]*n[2]/(n[:2]@n[:2])
        r=np.array([-n[1],n[0]])/np.linalg.norm(n[:2])
        lineas.append(LineString(xy([a0+48*r,a0-48*r])))
    mall=cubierta(pol,z,lineas)
    base={836:64.46,837:64.36,838:63.44}[i]
    E=triangulos(mall,base)
    def control_h(h):
        p=enu(h)
        m1=abs(z(p)-p[:,2])
        m2=validation(np.array(mall['puntos']),np.array(mall['tri']),p)
        assert np.max(abs(m1-m2))<.00008,(i,np.max(abs(m1-m2)))
        d=distancia3d(E,p)
        return dict(vertical=stats(m2),distancia=stats(d),mayor_punto_enu=p[d.argmax()].round(4).tolist())
    g[:,2]-=g[:,:2]@centro
    return dict(parte=i,indices=o,area=round(pol.area,6),base=base,planos=g.round(10).tolist(),malla=mall,
        puntos_ajuste=len(y),calibracion=control_h(actual[a]),reserva=control_h(actual[t]),cubierta06=original(enu(actual[t]),[i]),
        contraste2018=control_h(control))
# Rectángulos observables, en píxeles. La altura de las partes ocultas se deja explícita.
# Restitución de los dos frentes que ocupan el primer plano de cada fotografía.
rectangulos={
 'Ort4':[
    ('persiana',[253,190,294,256]),('entrada',[324,190,359,294]),('estrecha',[374,190,387,229]),
    ('estrecha',[435,190,445,225]),('entrada',[456,190,477,276]),('reja',[488,190,505,232])],
 'Ort3':[
    ('oscura',[532,191,545,239]),('miel',[566,191,576,233]),('oscura',[594,191,603,233]),('miel',[617,191,624,231])],
 'Vado':[('doble',[412,215,481,310]),('oculta',[351,103,387,148])]}
def editar(bloque,k1,puentes):
    i,o=bloque['parte'],bloque['indices']
    p=posiciones(i,o);X=uv(p)
    nombres=['calle','este','patio','oeste']if i!=838 else ['este','esquina','norte','vado2','vado1','alfonso']
    f={t:[[a.tolist(),b.tolist()],[]]for a,b,t in zip(p,np.roll(p,-1,axis=0),nombres)}
    informe=[]
    def hueco(edge,eje,centro,forma,z,w,h,d,motivo,guia=None,est='parcial'):
        A,B=f[edge][0];a,b=uv([A,B]);L=np.linalg.norm(b-a)
        x=(centro-a[eje])/(b[eje]-a[eje])*L
        assert (w/2+.033<x<L-w/2-.033),(k1,edge,centro,x,L)
        f[edge][1].append([forma,round(float(x),5),z,round(float(w),4),h,d])
        informe.append(dict(tramo=edge,hueco=forma,metodo=motivo,lectura_px=guia,observacion=est,enu=np.r_[A+(np.array(B)-A)*x/L,z].round(5).tolist()))
    def restituir(etiqueta,box,eje='calle',cam=k,pos=0):
        x,y,X,Y=box
        v=uv(f[eje][0])
        a=proyectar(cam,[x,y],*v)[1:];b=proyectar(cam,[X,Y],*v)[1:]
        n=(a[pos]+b[pos])/2
        w=round(float(np.linalg.norm((b-a)[:2])),3)
        return n,w,round(float(b[2]),3),round(float(a[2]-b[2]),3)
    if k1 in ('Ort3','Ort4'):
        for tipo,ar in rectangulos[k1]:
            u,w,z,h=restituir(tipo,ar)
            if tipo=='entrada':
                piso=min(puentes,key=lambda q:abs(q['u']-u))
                assert abs(u-piso['u'])<.26
                z=piso['umbral'];h=round(76.203-z,4)
                u=(u+piso['u'])*.5
            hueco('calle',0,u,tipo,z,w,h,.235 if tipo=='entrada'else .186,'Proyección sobre paramento. Las puertas arrancan en la cota del tablero.',ar,'contorno visible')
        if k1=='Ort3':
            for centro,x,w in [(48.96,551,.90),(46.55,577,.57),(44.59,595,.48),(41.255,619,1.00)]:
                # El pretil oculta la profundidad y las bases. Se limita la lectura a los huecos distinguibles.
                if x in (551,577):continue
                hueco('calle',0,centro,'baja',72.23,w,1.21,.18,'Remate visible detrás del antepecho, base estimada',[x,265 if x==595 else 258])
        else:
            for v,t,z,w,h,guia in [(-5.,'ranura',78.48,.152,.49,[658,95]),(-4.77,'estrecha',72.51,.49,.79,[650,187]),
                 (-9.15,'estrecha',72.61,.48,.85,[727,193]),(-4.78,'estrecha',69.41,.48,.80,[647,244])]:
                hueco('oeste',1,v,t,z,w,h,.148,'Testero observado en la vista hacia el Vado. El hueco superior también se reconoce desde Alfonso VI.',guia)
    if k1=='Vado':
        for edge,(tipo,ar)in zip(['vado1','vado2'],rectangulos['Vado']):
            v,w,z,h=restituir(tipo,ar,edge,k2,1)
            if tipo=='doble':z=70.827
            hueco(edge,1,v,tipo,z,w,h,.166,'Ajuste desde el espacio de acceso por el Vado',ar,'marco visible'if tipo=='doble'else 'lado izquierdo tapado por el árbol')
        hueco('alfonso',0,75.16,'alta',74.025,1.165,2.067,.166,'Cota del paso que viene de Alfonso VI y alero visible en escorzo',[596,120])
    if k1=='Ort2':
        for u,w,h,guia in [(34.33,.825,1.18,[667,248]),(31.3,.45,.79,[681,245]),(29.04,.456,.856,[691,241]),(25.91,.83,1.14,[701,239]),(22.84,1.024,1.19,[710,236])]:
            hueco('calle',0,u,'lejano',round(73.461-h,3),w,h,.146,'Lectura oblicua lejana con rectificación por las dos aristas exteriores del alzado.',guia)
    # Una entrada donde existe un paso elevado. No se repiten ventanas del bloque vecino.
    if k1 in ('Ort1','Ort2','Ort3'):
        for t in puentes:
            x=t['u']
            if t['parte']!=i or not X[1,0]<x<X[0,0]:continue
            w={'AV23':.98,'AV21':1.01,'AV19':.97,'AV17':1.02,'AV15':.984,'AV13':.958,'AV11':1.03,'AV09':.983}[t['id']]
            z=t['umbral']
            hueco('calle',0,x,'portal',z,w,2.205 if i==836 else 2.227,.195,'Final de '+t['id']+' en las dos nubes. Forma y fondo aproximados.',est='tamaño provisional')
    for edge,(_,l)in f.items():
        for a,b in itertools.combinations(l,2):
            assert abs(a[1]-b[1])>(a[3]+b[3])*.5+.03 or a[2]+a[4]<b[2]or b[2]+b[4]<a[2],(k1,edge,a,b)
    cuerpo=pared(bloque['malla'],bloque['base'],f)
    return dict(frentes=f,cuerpo=cuerpo,lecturas=informe)
def generar(dato):
    datos=[np.load(dato/f) for f in ('eco3.npy','eco18.npy')]
    puentes=leer(aqui/'Accesos.json')['pasos']
    registros={}
    for n,(i,q,sem) in sectores.items():
        b=gablete(i,q,sem,datos)
        b.update(editar(b,n,puentes))
        registros[n]=b
        print(n,b['parte'],b['cuerpo']['vanos'],b['reserva']['distancia'],b['contraste2018']['distancia']['p95'])
    for i in [836,837,838]:
        assert abs(sum(v['area']for v in registros.values()if v['parte']==i)-huella(i).area)<1e-5
    info=dict(origen=[437250,4572050,900],marco={'origen':A.tolist(),'u':U.tolist(),'v':V.tolist()},
        cuerpos=registros,camaras=leer(aqui/'Camaras.json')['camaras'])
    escribir(aqui/'Casas.json',info)
if __name__=='__main__':generar(Path(sys.argv[1]))
