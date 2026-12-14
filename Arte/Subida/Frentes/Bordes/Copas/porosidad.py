"""Evalúa visibilidad en la dirección del barrido y separación de suelo, muro y marcha.
Ninguna imagen de consulta se usa para formar texturas. La máscara viene del motor.
"""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from shapely import contains_xy,distance,points
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
import sys,json,hashlib,subprocess,base64,argparse
from estratos import B,R,Nube,leer,save,M,resumen,norma,oculta
def sup(archivo):
    a=archivo if isinstance(archivo,dict)else json.loads(subprocess.check_output(['node','--disable-warning=MODULE_TYPELESS_PACKAGE_JSON',str(R/'geometria.mjs'),archivo]))
    vv=a['ramas']
    xy=np.array(vv['xyz'])
    ind=np.array(vv['tri']).reshape(-1,3)
    hoja=a['hoja'];pi=np.array(hoja['tri']).reshape(-1,3);uv=np.array(hoja['uv']).reshape(-1,2)
    alpha=np.frombuffer(base64.b64decode(a['alpha']),np.uint8).reshape((a['tam'],a['tam']))>86
    return dict(data=a,arbol=xy,index=ind,corteza=xy[ind],hoja=pi,tex=uv[pi],alpha=alpha)
def obtener(q,i=0,tam=1.):
    nivel=q['data']['niveles'][i]
    hoja=np.concatenate(nivel['grupos'],axis=0)
    if tam!=1.:
        c=hoja[:,4:5]
        hoja=(hoja-c)*tam+c
    return hoja[:,q['hoja']].reshape(-1,3,3),hoja.reshape(-1,3)
def pendiente(w):
    f=w.v[(w.r==1)&(w.m>=2)&(w.s>=2.4)&(w.s<24.85)&(w.e>-2.4)&(w.e<1.6)]
    u={int(a[5]):a for a in f}
    pares=[]
    for b in w.v[(w.m>=2)&(w.r==w.m)]:
        a=u.get(int(b[5]))
        if a is None or a[2]-b[2]<1.35:continue
        d=a[:3]-b[:3]
        pares.append(d[:2]/d[2])
    pend=np.asarray(pares)
    return dict(n=len(pend),intervalo_dX_dY_por_m_ascendente=np.quantile(pend,[0,.05,.5,.95,1],axis=0).round(7))
def proy(p,dir):
    return p[...,:2]-(p[...,2:3]-103)*dir
def det(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def intersecciones(ray_xy,dir,caras,uv=None,alpha=None):
    """Cota más alta por rayo. Relleno opaco o textura muestreada en el texel más cercano."""
    tri=proy(caras,dir)
    altos=np.full(len(ray_xy),-900.)
    c=tri.mean(axis=1)
    radio=np.max(norma(tri-c[:,None]),axis=1)
    inds=cKDTree(ray_xy).query_ball_point(c,radio+1.e-7)
    n=np.fromiter(map(len,inds),dtype=int,count=len(inds))
    if n.sum()==0:return altos
    i=np.repeat(np.arange(len(tri)),n);k=np.concatenate(inds).astype(int)
    a=tri[i,0];b=tri[i,1]-a;d=tri[i,2]-a;e=ray_xy[k]-a
    den=det(b,d);den[np.abs(den)<1.e-9]=np.nan
    l=det(e,d)/den;m=det(b,e)/den
    toca=(l>=0)&(m>=0)&(l+m<=1)
    i,k,l,m=i[toca],k[toca],l[toca],m[toca]
    pesos=np.stack((1-l-m,l,m),axis=1)
    z=(caras[i,:,2]*pesos).sum(axis=1)
    if uv is not None:
        indices=np.minimum(len(alpha)-1,((uv[i%len(uv)]*pesos[...,None]).sum(axis=1)*len(alpha)).astype(int))
        hit=alpha[indices[:,1],indices[:,0]]
        k=k[hit];z=z[hit]
    np.maximum.at(altos,k,z)
    return altos
def base(w):
    data=pendiente(w)
    dir=np.array(data['intervalo_dX_dY_por_m_ascendente'][2])
    # Delimitar con puntos observados, antes de excluir muestras oscuras, bajas, duplicadas o aisladas.
    cita=oculta(w)
    cp=w.v[cita,:3]
    proyect=proy(cp,dir)
    zrel=cp[:,2]-M.suelo(cp[:,:2])
    cortes=[2.4,5.25,10.05,12.74,16.75,24.85]
    first=w.v[(w.r==1)]
    xy=proy(first[:,:3],dir)
    dist,k=cKDTree(proyect).query(xy)
    cerca=dist<.80
    positivo=(first[:,3]>=4)&(first[:,3]<=5)
    viable=cerca&(cita[w.r==1]|((first[:,3]==2)|(first[:,3]==6)|(first[:,3]==1)))
    # Eliminar rayos que chocan con tejado más alto que la copa próxima.
    viable&=positivo|(first[:,2]<cp[k,2]-.30)
    first,xy,k=first[viable],xy[viable],k[viable]
    positivo=positivo[viable]
    sector=np.searchsorted(cortes[1:],w.s[cita][k])
    return dict(primero=first,xy=xy,direccion=dir,positivo=positivo,sector=sector,pendiente=data,contexto=cita,eco=cp,altura=zrel)
def medidas(positiva,modelo,dif):
    tp=positiva&modelo;fp=~positiva&modelo
    fn=positiva&~modelo;tn=~positiva&~modelo
    pct=lambda m:round(np.mean(m)*100,2)
    return dict(rayos=len(positiva),positivos=int(positiva.sum()),bloqueados_modelo=int(modelo.sum()),porosidad_observada_pct=pct(~positiva),porosidad_modelo_pct=pct(~modelo),
                tp=int(tp.sum()),fp=int(fp.sum()),fn=int(fn.sum()),tn=int(tn.sum()),coincidencia_bruta_pct=pct(positiva==modelo),
                interseccion_sobre_union_pct=round(tp.sum()/(positiva|modelo).sum()*100,2),error_altura_contacto_m=resumen(dif[tp]))
def comparar(d,q,nivel=0,escala=1.):
    caras,_=obtener(q,nivel,escala)
    alto=intersecciones(d['xy'],d['direccion'],caras,q['tex'],q['alpha'])
    madera=intersecciones(d['xy'],d['direccion'],q['corteza'])
    top=np.maximum(madera,alto);p=d['primero'];y=d['positivo']
    # Un retorno previo en suelo o en edificio descarta un contacto de prueba situado más abajo.
    hit=(top>0)&(y|(top>p[:,2]+.025))
    total=medidas(y,hit,top-p[:,2])
    aux=[]
    for j in range(5):
        a=d['sector']==j
        aux.append(medidas(y[a],hit[a],top[a]-p[a,2]))
    total.update(tramos=aux,triangulos=len(caras)+len(q['corteza']),hojas=len(caras)//len(q['hoja']),contacto_solo_rama=int((hit&(alto<0)).sum()))
    return total
def seguridad(vv):
    assert np.isfinite(vv).all()
    xy=vv[:,:2];z=vv[:,2];piso=M.suelo(xy)
    bu=unary_union([Polygon(M.huella(i))for i in [506,507]])
    rec=leer('Recinto.json')
    intp=Polygon(rec['bolsa_segregada'])
    cr=Polygon(rec['cierre_bruto'])
    zonas=contains_xy(bu,*xy.T)
    ext=~contains_xy(intp,*xy.T)
    muro=contains_xy(cr,*xy.T)
    eje=LineString(M.eje)
    dist=distance(eje,points(xy))
    c=leer('Cierre/Vistas_nativo.json')['recorridos']
    ojos=np.array([t['pose'][:3]for r in c for t in r['estaciones']])
    def minv(a):return float(np.round(a.min(),5))if len(a)else None
    h=z-piso
    t=leer('Formas.json')['Cierre']
    senda=[];alto=[]
    for i in range(len(t['tramos'])):
        senda.extend(np.linspace(*t['posiciones'][i:i+2],64,endpoint=False))
        alto.extend(np.linspace(*t['alto'][i:i+2],64,endpoint=False))
    limitado=np.array(alto)[cKDTree(senda).query(xy[muro])[1]]
    delta=z[muro]-limitado
    return dict(vertices=len(vv),x_min_m=minv(xy[:,0]),x_antes_de_menos_35_25=int((xy[:,0]<-35.25).sum()),
            dentro_bu=int(zonas.sum()),dentro_muro=int((delta<.0).sum()),hasta_coronacion_m=minv(delta),
            altura_mas_baja_interior_m=minv(h[~ext]),altura_mas_baja_exterior_m=minv(h[ext&~muro]),puntos_exteriores_bajo_2m=int((ext&~muro&(h<2.)).sum()),
            distancia_minima_horizontal_eje_m=minv(dist),ojos=len(ojos),distancia_minima_al_ojo_m=minv(cKDTree(vv).query(ojos)[0]))
def confirmar(w,caso,guardar=False):
    d=base(w);q=sup(caso)
    resultados=[]
    for j,nv in enumerate(q['data']['niveles']):
        c=comparar(d,q,j)
        _,p=obtener(q,j)
        c.update(distancia=nv['m'],seguridad=seguridad(p));resultados.append(c)
        print(nv['m'],*[c[k]for k in ['rayos','positivos','bloqueados_modelo','porosidad_observada_pct','porosidad_modelo_pct','coincidencia_bruta_pct','interseccion_sobre_union_pct','triangulos','hojas']])
        print('por tramos',[(t['porosidad_observada_pct'],t['porosidad_modelo_pct'])for t in c['tramos']])
        print(c['seguridad'])
    b=seguridad(q['arbol']);print('ramas',b)
    stats=dict(lectura='Comparación dependiente de la misma nube empleada para el volumen. Registra el primer contacto, sin simular la energía ni el diámetro del haz. La textura usa el texel más próximo de la máscara del juego. La geometría se comprueba por vértices.',fuentes=leer('Copas/Lectura.json')['credito'],
               modelo=caso,sha256_json=hashlib.sha256((R/caso/'Ramaje.json').read_bytes()).hexdigest(),sha256_js=hashlib.sha256((R/caso/'ramaje.js').read_bytes()).hexdigest(),pendiente=d['pendiente'],
               criterio='Análisis de los primeros ecos en la vecindad de 80 cm del grupo vegetal proyectado a cota local 103 m. Positivo si la clase es 4 o 5 en el sector de Lectura.json. Los negativos se restringen a 1, 2 o 6 situados 30 cm por debajo de un positivo próximo. Se descartan los impactos simulados por detrás del primer negativo.',
               sectores='El primer eco se asigna al tramo del positivo más próximo en la proyección. Los intervalos son los de Lectura.json.',
               madera=b,ramaje_triangulos=len(q['corteza']),cobertura_opaca_hoja_pct=round(q['alpha'].mean()*100,2),niveles=resultados)
    if guardar:save(caso+'/Geometria.json',stats)
    return stats
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('nube',type=Path);p.add_argument('caso',choices=['Version','Curva'])
    p.add_argument('--guardar',action='store_true')
    a=p.parse_args()
    confirmar(Nube(a.nube),a.caso,a.guardar)
