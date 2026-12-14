"""Cotejo geométrico de la toma de Pelayo2 de 2002. Fotografías bajo CC BY-SA.
Sin suponer correspondencia previa entre posiciones ópticas y estaciones del vuelo."""
from datos import *
from optica import Camara,cruce,CAM,APOYO_E
from scipy.optimize import least_squares,brentq
j=leer(OP/'Ajustes.json')['E']
O,U,W=[np.array(x)for x in leer(OP/'Geometria.json')['ejes']['E']]
def sez(xyz):
    q=xyz[...,:2]-O
    return np.stack([q@U,q@W,xyz[...,2]],axis=-1)
def xyz(sez):
    xy=O+sez[...,0,None]*U+sez[...,1,None]*W
    return np.concatenate([xy,sez[...,2,None]],axis=-1)
F30=dict(fotografo='Pelayo2',fecha='2002-08-21',titulo='SepIglSalvador 21.8.2002',
    licencia='https://creativecommons.org/licenses/by-sa/3.0/',
    fuente='https://commons.wikimedia.org/wiki/File:SepIglSalvador_21.8.2002.jpg',
    sha256='d5ea71e7824830991e09ef723bfd4c67085b7c3f30f5c4cf1cf7c4ece307513f',ancho_px=960,alto_px=1440,
    transformacion='Lecturas en píxeles de la imagen de 960 px. Estudio y adaptación de las observaciones CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/. Sin remuestrear la foto como textura.')
IMG=Path(os.environ.get('FOTO30',str(D/'SepIglSalvador_21.8.2002.jpg')))
CAM[30]=([-7.,42.,101.,24.,11.,0.],1440,1250,380,'Pelayo')
# El anillo y la zona baja de la portada quedan ocultos por un árbol y un vehículo.
# Se emplea el arranque visible del arco, no el arranque del suelo.
GCP={
 'N teja de encuentro':(200.,534.,3.8),
 'S alero nave':(185.,338.,3.1),
 'S hombro nave':(223.,308.,2.9),
 'S torre':(597.,130.,2.7),
 'N torre':(806.,161.,2.7),
 'S cornisa lateral':(223.,460.,4.4),
 'Remate espadaña':(394.,240.,2.5),
 'Base espadaña':(394.,288.,2.9),
 'S arco portada':(63.,690.,4.7),
 'N arco portada':(196.,691.,4.4),
 'Clave portada':(129.,632.,2.9)}
LINEAS=[
 [2,599,137,611,324,2.4],
 [2,614,344,621,514,2.6],
 [2,803,167,814,342,2.4],
 [2,819,364,831,529,2.6],
 [2,840,550,852,706,2.8],
 [2,198,357,200,530,2.4],
 [2,223,318,223,455,2.7],
 [0,597,131,806,161,3.7],
 [1,515,235,597,131,4.9]]
# Extremo de cada canto en la rampa lisa de la derecha. Orden ascendente en el
# encuadre, aún sin asignar a la progresiva de 2025. En la parte alta se ocultan.
LIMITE_D=np.array([[778,1209],[506,1095],[345,1018],[260,969],[205,933],[181,905],[171,887],[173,868],[185,852],[203,840],[229,830],[254,820]],float)
# Confluencia del eje del sumidero con las traviesas inferiores, desde la más cercana.
VALLE=np.array([[365,1258],[195,1126],[87,1043],[33,984]],float)
def homologos(aj):
    h={k:np.array(w['ajustado'])for k,w in aj['controles'].items()}
    aux={int(n):Camara(np.r_[v['centro_sez'],v['angulos']],[v['f'],v['k']],int(n),np.array(v['centro_px'])-[480,CAM[int(n)][1]/2])for n,v in aj['camaras'].items()}
    for k,_,obs in APOYO_E:
        p=cruce(aux,obs)
        if p is not None and p[1]>1.5:h[k]=p[0]
    return h
def camara(z,centro=(0.,0.)):
    return Camara(np.array(z[:6]),z[6:],30,np.array(centro))
def orientar(aj,centro=(0.,0.),f=1250.,sf=390.,sk=.032,excluir=(),fl=1.,ampliar=None,inicio=None,dibujar=False):
    puntos=homologos(aj);obs=[k for k in GCP if k in puntos and k not in excluir]
    gp=np.array([puntos[k]for k in obs])
    v=np.array([GCP[k]for k in obs]);l=np.array(LINEAS,float)
    def err(z,mudo=False):
        c=camara(z,centro)
        pix=c.proyectar(gp)-v[:,:2]
        e=c.lineas(l[:,1:3],l[:,3:5],l[:,0].astype(int))
        if mudo:return pix,e
        return np.r_[(pix/v[:,2,None]).ravel(),e*fl/l[:,5],(z[6]-f)/sf,z[7]/sk,ampliar(c)if ampliar else []]
    init=np.r_[CAM[30][0],f,0.] if inicio is None else inicio
    q=least_squares(err,init,loss='soft_l1',f_scale=2.,x_scale='jac',max_nfev=200,
        bounds=([-42,18,84,-30,-20,-16,640,-.13],[27,105,113,75,42,16,2600,.13]))
    c=camara(q.x,centro);pix,e=err(q.x,True)
    pos=xyz(c.o);s,e1=recta(pos[None,:2])[0];piso=interp(base_grid(),pos[None,:2])[0]
    ds=np.linalg.norm(pix,axis=1)
    r=dict(excluidos=list(excluir),centro=red(centro),parametros=red(q.x,8),posicion_xyz=red(pos),pk_y_e=red([s,e1]),
        ojo_sobre_el_suelo=round(pos[2]-piso,5),coste=round(q.cost,4),error_px={k:red(d,2)for k,d in zip(obs,pix)},
        error_lineas_px=red(e,3),mediana_px=round(np.median(ds),3),p90_px=round(np.quantile(ds,.9),3))
    if dibujar:
        print('controles',len(gp),r)
    return c,r
def posiciones(c,obs,zref):
    r=c.rayos(obs);a=xyz(c.o);u=xyz(c.o+r)-a
    def residual(t,k):
        p=a+t*u[k]
        return p[2]-zref(p[:2][None])[0]
    res=[]
    for k in range(len(obs)):
        t=np.arange(.5,48.,.1)
        x=a+t[:,None]*u[k]
        h=x[:,2]-zref(x[:,:2])
        cc=np.where((h[:-1]>=0)&(h[1:]<=0))[0]
        if len(cc)==0: res.append([np.nan]*5);continue
        i=cc[0]
        q=brentq(residual,t[i],t[i+1],args=(k,))
        p=a+q*u[k];s,e=recta(p[None,:2])[0];d=dV(s,e)
        res.append([s,e,d,p[2],len(cc)])
    return np.array(res)
def barrido(zref,modelo):
    c,r=orientar(j['comun'],dibujar=True)
    for obs in [LIMITE_D,VALLE]:
        print(posiciones(c,obs,zref).round(3))
    print('Centros de prueba',np.c_[PUNTOS,ejeV(PUNTOS)])
    for d in [0.,-1.4,-2.]:
        xy=mundoV(PUNTOS,d);g=np.c_[xy,zref(xy)]
        print('d=',d, c.proyectar(sez(g)).round(1))
    grupos={k:(q,{})for k,q in j.items()}
    for clave,kw in dict(sin_lineas=dict(fl=0.),corregido_A=dict(centro=[12.,18.]),
       corregido_B=dict(centro=[-12.,-18.]),f_corta=dict(f=916.),f_larga=dict(f=1600.),
       sin_campana=dict(excluir=['Remate espadaña','Base espadaña']),sin_arco=dict(excluir=['S arco portada','N arco portada','Clave portada']),
       sin_torre_F30=dict(excluir=['S torre','N torre']),pinhole=dict(sk=.00001)).items():
        grupos[clave]=(j['comun'],kw)
    out={}
    for k,(a,kw)in grupos.items():
        q,v=orientar(a,**kw)
        limits=posiciones(q,LIMITE_D,zref);vall=posiciones(q,VALLE,zref)
        print(k,np.round(v['pk_y_e'],2),round(v['ojo_sobre_el_suelo'],2),round(v['mediana_px'],2),round(v['parametros'][6],1),np.round(limits[[0,3,6,9],0],1),np.round(limits[[0,3,6,9],2],1))
        v.update(derecha=np.where(np.isfinite(limits),limits.round(4),None).tolist(),centro_optico=np.where(np.isfinite(vall),vall.round(4),None).tolist())
        out[k]=v
    salvar('Orientacion_'+modelo+'.json',dict(entrada=F30,control=GCP,lineas=LINEAS,extremos_d=LIMITE_D,valle=VALLE,variaciones=out))
if __name__=='__main__':
    assert sha(IMG)==F30['sha256']
    g=base_grid()
    barrido(lambda xy:interp(g,xy),'base')
