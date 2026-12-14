"""Contraste de diagonales en las cuatro bandas del cierre. Foto de consulta externa con SHA comprobada."""
from medir import *
from scipy.ndimage import map_coordinates,gaussian_filter1d
from PIL import Image
import argparse
def medir(imagen):
    t=leer(D/'Escaparate.json')
    w=t['ancho_m'];h=t['alto_m'];cam=np.array(t['camara_medida'])
    barrotes=np.array(t['reja'])
    # Medias de los tres canales para localizar trazos, sin extraer ni remuestrear fotografías para el diseño.
    def luz(x,z):
        X,Y=np.broadcast_arrays(np.array(x),np.array(z))
        A=proyectar(cam,np.stack([(X-.5)*w/h,np.ones_like(X)*(.080-.081)/h,Y],axis=-1))
        return map_coordinates(imagen,np.stack([A[...,1],A[...,0]],axis=0),order=1,mode='nearest')
    q=np.round(np.r_[np.arange(.19,.331,.02),np.arange(.67,.811,.02)],4)
    u=barrotes[:-1,None]+np.diff(barrotes)[:,None]*q
    escalon=.001
    v=np.arange(1001)*escalon
    s=luz(u[...,None],v)
    eje=gaussian_filter1d(s,1.4,axis=-1)
    fondo=gaussian_filter1d(s,15.,axis=-1)
    sigma=np.sqrt(1+gaussian_filter1d((s-fondo)**2,15.,axis=-1))
    contraste=(fondo-eje)/np.maximum(18.,sigma)
    signo=np.array([-1,1])[None,:,None]
    # En el primer grupo se busca una tijera que arranca de los barrotes pares.
    # El segundo invierte las pendientes a ambos lados de cada barrote.
    x=np.arange(len(barrotes)-1)
    dist=np.array([q,1-q])
    curvos=[signo*dist[(x+j)%2,None,:]for j in [1,0]]
    def muestras(m,z,d,datos):
        lineas=m[:,None,None,None]+z[:,None,None,None]*d
        L=np.rint(lineas/escalon).astype(int)
        return datos[np.arange(len(x))[:,None,None],np.arange(len(q)),L]
    # Una reja extensible de cuatro niveles sugiere la misma longitud de biela y un paso vertical común.
    # Buscar por milésimas de la altura del marco. Las pendientes inversas nunca intervienen en el ajuste.
    niveles=np.arange(100,921)
    alturas=np.arange(48,96)
    perfil=np.zeros((1001,100))
    for k in range(0,len(niveles),44):
        m,z=np.meshgrid(niveles[k:k+44],alturas,indexing='ij')
        valores=muestras(m.ravel()*.001,z.ravel()*.001,curvos[0],contraste)
        perfil[m.ravel(),z.ravel()]=valores.mean(axis=(1,2,3))
    inicial,paso,alto=np.meshgrid(np.arange(115,188),np.arange(211,250),alturas,indexing='ij')
    centros=[inicial+j*paso for j in range(4)]
    puntuacion=sum(perfil[m,alto]for m in centros)
    puntuacion[centros[-1]>910]=-1000
    k=int(puntuacion.argmax())
    z=alto.ravel()[k]
    bandas=[]
    for centro in centros:
        k0=np.array([centro.ravel()[k]*.001]);k1=np.array([z*.001])
        rastro=[]
        for d in curvos:
            pred=muestras(k0,k1,d,contraste)[0]
            limite=np.minimum(.014,.46*k1[0]*abs(1-2*q))
            a=muestras(k0,k1,d,eje)[0]
            desvio=limite/k1[0]
            lados=.5*(muestras(k0,k1,d+desvio,eje)[0]+muestras(k0,k1,d-desvio,eje)[0])
            deltas=(lados-a).mean(axis=-1)
            rastro.append(dict(trazas=int(deltas.size),trazas_mas_oscuras=int((deltas>0).sum()),
                diferencia_con_laterales_0a255=resumen(deltas),contraste_medio=r(pred.mean())))
        bandas.append(dict(centro=r(k0[0]),semialto=r(k1[0]),extremos=res([k0[0]-k1[0],k0[0]+k1[0]]),
            serie_pares=rastro[0],serie_impares=rastro[1]))
    return bandas
def programa():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('foto',type=Path)
    ap.add_argument('--salida',type=Path,default=D/'Tijeras.json')
    a=ap.parse_args()
    e=leer(D/'Cotejo.json')
    assert e['huella_foto_consulta']==sha(a.foto)
    with Image.open(a.foto)as im:
        assert im.size==(600,711)
        imagen=np.asarray(im,dtype=float).mean(axis=-1)
    bandas=medir(imagen)
    total={k:sum(b[k]['trazas_mas_oscuras']for b in bandas)for k in ('serie_pares','serie_impares')}
    datos=dict(fuente='El Pregonero de Sepúlveda, artículo 11045 publicado el 17/06/2026. Hash de referencia en Cotejo.json.',
        metodo='En cada una de las once luces se examinan por separado las dos pendientes de cada familia. Se ensaya una misma separación entre niveles y la misma altura de biela. El ajuste utiliza las líneas que nacen en barrotes pares. Se mide la luminancia de cada traza y su fondo inmediato sin cambiar el ajuste para las que nacen en los impares.',
        limites='Cada traza se compara con dos paralelas a 0,014 alturas de marco como máximo. Las coincidencias no son independientes. Influyen el herraje, la perspectiva, los reflejos, las sombras y la carpintería posterior.',
        referencia=sha(a.foto),plano_m=.080,bandas=bandas,trazas_oscuras_de_88=total)
    guardar(a.salida,datos)
    print(total)
    for k in bandas:print(k['centro'],k['semialto'],[k[n]['trazas_mas_oscuras']for n in total])
if __name__=='__main__':programa()
