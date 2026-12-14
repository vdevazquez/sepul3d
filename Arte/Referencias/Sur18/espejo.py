"""Ensayo de líneas visuales en el cristal del 18. Compara los dos vanos con las mismas óptica y postura."""
from visibilidad import *
sys.path.insert(0,str(R))
from geometria_control import triangulos
e=leer(D/'Escaparate.json')
p=np.array(e['camara_medida'])
h=e['alto_m']
w=e['ancho_m']
fr=e['frente_v_m']
cr=e['cristal_v_m']
z0=e['z_local_m']
def cabecera(u):
    return np.array([u,fr,z0])
def mundo(q):
    return np.c_[xy(q),q[:,2]]
def zvisor(u):
    ojo=cabecera(u)+p[:3]*h
    g=mundo(ojo[None,:])[0]
    return dict(posicion_m=res(g),altura_aparente_sobre_malla_m=r(g[2]-suelo(g[0],g[1])))
def corregir(x,u):
    # Intersección de las columnas de píxel con el horizonte visual. A esta altura el rayo es horizontal.
    rot=camera(p)
    y=p[9]-(p[6]*rot[2,2]+(x-p[8])*rot[0,2])/rot[1,2]
    q=np.c_[x,y]
    vid=resolver(q,p,d=(cr-fr)/h)
    d=vid-p[:3]
    assert np.abs(d[:,2]).max()<1.e-7
    d[:,1]*=-1
    d=d/np.linalg.norm(d,axis=1)[:,None]
    return y,cabecera(u)+vid*h,d
def escenario():
    resultados=[];ids=[];huellas={}
    lotes=['Sur16','Sur17','Sur18','Sur19','Sur24','Esquina25','Plaza821','Plaza834','Este11','Este9','Soportales','Casco']
    for nombre in lotes:
        f=R.parent/'Geometria/Techos/Casco_2025.glb'if nombre=='Casco'else R/(nombre+'_ensayo.glb')
        trias,huellas[nombre]=triangulos(f)
        lim=((trias.max(axis=1)>[34.,-60.,77.5])&(trias.min(axis=1)<[115.,5.,82.])).all(axis=1)
        resultados.append(trias[lim]);ids.extend([nombre]*int(lim.sum()))
    return np.concatenate(resultados),np.array(ids),huellas
def marcas(u,t,ids):
    # La semirrecta termina 1 cm antes del fondo del marco para no contar la carpintería frontal.
    cam=cabecera(u)+p[:3]*h
    px=np.concatenate([np.asarray(a)for a in borde])
    alzado=mundo(cabecera(u)+resolver(px,p,d=.01/h)*h)
    ojo=mundo(np.tile(cam,[len(px),1]))
    cortes=consulta(ojo,alzado,t)
    tramos={}
    for i,j,*_ in cortes:tramos.setdefault(str(ids[j]),set()).add(i)
    return dict(marcas=len(px),con_obstaculo=len({i for i,*_ in cortes}),
        obstrucciones={k:len(v)for k,v in tramos.items()})
def reflejo(u,t,ids):
    x=np.arange(24,576)
    y,q,d=corregir(x,u)
    # Se ignoran herrajes, montantes y otras piezas hasta rebasar el plano exterior de la carpintería.
    inicio=mundo(q+((.115-cr)/d[:,1])[:,None]*d)
    fin=mundo(q+47*d)
    obs=consulta(inicio,fin,t)
    cerca=np.full(len(x),1.);jotas=np.full(len(x),-1)
    for i,j,pt,b in obs:
        if b<cerca[i]:cerca[i]=b;jotas[i]=j
    lugar=np.where(jotas>=0,ids[jotas],'libre a 47 m')
    cotas=np.flatnonzero(lugar[1:]!=lugar[:-1])+1
    corre=np.r_[0,cotas,len(x)]
    piezas=[]
    for ini,fin in zip(corre,corre[1:]):
        if fin-ini>=3:
            piezas.append(dict(desde=int(x[ini]),hasta=int(x[fin-1]),primera_malla=str(lugar[ini])))
    dpp=cabecera(u)
    pos=(np.array([*esquina,dpp[2]+p[2]*h])-dpp)/h
    pos[1]=2*(cr-fr)/h-pos[1]
    lectura=proyectar(p,pos)
    mascara=(x>=96)&(x<=531)
    oculto=mascara&(lugar=='Sur17')
    return dict(horizonte_xy_px=[[int(x[i]),r(y[i])]for i in [0,-1]],
        esquina_17_px=res(lectura),columnas=len(x),tramos_minimo_3_px=piezas,
        zona_central_px=[96,531],con_17_en_zona=int(oculto.sum()),
        porcentaje_zona_con_17=r(100*oculto.sum()/mascara.sum()),
        columna_ultimo_17=int(x[lugar=='Sur17'].max())if np.any(lugar=='Sur17')else None)
def programa():
    m,idx,huellas=escenario()
    d=dict(metodo='La orientación, distancia al vidrio y altura de la toma se mantienen al pasar de un vano al otro. Se comparan visibilidad directa del marco y 552 rayos de reflexión horizontales. La prueba desatiende los herrajes delante del paño de vidrio y corta el trazado a 47 m.',
        limites='Simulación de oclusiones. No se asignan las fachadas lejanas a edificios concretos de la fotografía. La esquina del 17 fue una restricción de ajuste del vano occidental. El este se ensaya con la misma distancia al apoyo de la derecha.',
        mallas=huellas)
    u=e['centro_u_m']
    for nombre,k in [('occidental',u),('oriental',u-(ejes[2,0]-ejes[1,0]))]:
        d[nombre]=dict(centro_u_m=r(k),visor=zvisor(k),contorno=marcas(k,m,idx),reflejo=reflejo(k,m,idx))
        print(nombre,d[nombre])
    guardar(D/'Espejo.json',d)
if __name__=='__main__':programa()
