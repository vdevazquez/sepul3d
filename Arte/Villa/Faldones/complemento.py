"""Observaciones suplementarias para contrastar candidatos de escaso apoyo.
Se conservan los subconjuntos de la clase 6. La selección por respuesta espectral
NO reclasifica el vuelo. El registro distingue la procedencia de cada estimación.
"""
from concordancia import *
def complemento(base,nir,salida):
    todo,buenas,iniciales=regiones()
    q=leer_muestras(base)
    assert sha(nir)==leer(casa/'Vegetacion/Infrarrojo.json')['sha256']
    inf=np.load(nir,mmap_mode='r')
    # Un retorno, canal rojo e infrarrojo válidos, sin indicio alto de vegetación.
    # No se seleccionan retornos de suelo, edificios, agua ni ruido.
    sel=np.flatnonzero((q['n']==1)&np.isin(q['clase'],[1,3,4,5,12]))
    a=inf[sel].astype('f4');b=q['rgb'][sel,0].astype('f4')
    ndvi=(a-b)/np.maximum(1,a+b)
    sel=sel[(a>0)&(b>0)&(ndvi<.218)&(ndvi>-.33)]
    muestra=q[sel]
    xy=np.c_[muestra['E'],muestra['N']]*.001
    arbol=cKDTree(xy)
    valores={};tabla=Counter()
    for i in todo:
        pol=huella(i)
        c=pol.centroid.coords[0]
        radio=max(np.linalg.norm(np.asarray(pol.exterior.coords)-c,axis=1))
        ids=np.asarray(arbol.query_ball_point(c,radio+.05),dtype=np.int32)
        interior=pol.buffer(-.2,quad_segs=8,join_style='mitre')
        ind=ids[contains_xy(interior,xy[ids,0],xy[ids,1])]
        m=muestra[ind]
        valores[i]=np.c_[xy[ind],m['Z']*.001,m['rgb'],m['linea'],m['clase'],inf[sel[ind]]]
        tabla.update(list(map(int,m['clase'])))
    print('Muestras auxiliares',tabla,flush=True)
    np.savez_compressed(salida/'Auxiliares.npz',**{str(k):v for k,v in valores.items()})
def ordenar(i,f,g):
    # Conservar los tres subconjuntos originales de la clase 6 incluso
    # cuando se completa el ajuste con otras clases de la misma campaña.
    s=separacion(i,f)
    t=separacion(i+4093,g)
    j=tuple(np.r_[a,b+len(f)] for a,b in zip(s,t))
    return np.vstack([f,g[:,:7]]),j
if __name__=='__main__':complemento(*map(Path,sys.argv[1:4]))
