"""Reproyección de elementos de carpintería y cierre a partir del GLB exportado."""
from medir import *
from union import leer_lote
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import argparse

def frente(lote,material,v):
    """Separa polígonos frontales conexos sin depender de un orden de escritura de caras."""
    parte=lote[material]
    p=(parte['caras']['POSITION']+parte['t'])[:,:,[0,2,1]]*[1,-1,1]
    local=uv(p)
    mantener=np.abs(local[:,:,1]-v).max(axis=1)<.00003
    m=np.concatenate((local[mantener],p[mantener,:,2:3]),axis=2)
    if not len(m):return []
    puntos,indices=np.unique(m.reshape(-1,3),axis=0,return_inverse=True)
    aristas=indices.reshape(-1,3)
    grafo=coo_matrix((np.ones(aristas.size),(aristas.ravel(),np.roll(aristas,1,axis=1).ravel())),shape=(len(puntos),)*2)
    n,grupo=connected_components(grafo,directed=False)
    return [puntos[grupo==k]for k in range(n)]

def controles(ruta):
    archivo=ruta/'Sur18_ensayo.glb'
    lote=leer_lote(archivo)
    t=leer(D/'Escaparate.json')
    p=np.asarray(t['camara_medida'])
    centro=np.array([t['centro_u_m'],t['frente_v_m'],t['z_local_m']])
    def px(x):return proyectar(p,(np.asarray(x)-centro)/t['alto_m'])
    def ancho(q):return np.ptp(q[:,0])
    def alto(q):return np.ptp(q[:,2])
    def izquierda(q):return np.min(q[:,0])
    def abajo(q):return np.min(q[:,2])
    def alineados(cajas,obs):
        assert len(cajas)==len(obs)
        lineas=[]
        for caja,marca in zip(cajas,obs):
            base=np.mean(caja,axis=0)
            eje=2 if alto(caja)>ancho(caja)else 0
            seccion=np.array([base,base])
            seccion[:,eje]=[caja[:,eje].min(),caja[:,eje].max()]
            a,b=px(seccion)
            lineas.append(float(distancia(marca,a,b)))
        return resumen(np.abs(lineas))
    metales=frente(lote,'Metal',.081)
    barras=sorted([q for q in metales if alto(q)>2.43 and min(abs(ancho(q)-a)for a in [.018,.042])<.00003],key=izquierda)
    guias=sorted([q for q in metales if ancho(q)>2.84 and alto(q)>.03],key=abajo)
    assert len(barras)==14 and len(guias)==2
    fuera=np.concatenate(guias)
    a0,b0=fuera.min(axis=0),fuera.max(axis=0)
    perfiles=np.array([[a0[0],a0[1],b0[2]],b0,[b0[0],b0[1],a0[2]],a0])
    q=px(perfiles)
    contorno=np.concatenate([distancia(pa,a,b)for pa,a,b in zip(borde,q,np.roll(q,-1,axis=0))])
    testas=sorted([m for m in frente(lote,'Madera',.064)if .26<alto(m)<.31 and .09<ancho(m)<.13],key=izquierda)
    assert len(testas)==7
    madera=sorted([m for m in frente(lote,'Madera',.048)if 2.45<alto(m)<2.47 and ancho(m)<.10],key=izquierda)
    horizontales=sorted([m for m in frente(lote,'Madera',.043)if ancho(m)>2.68 and alto(m)>.04],key=abajo)
    assert len(madera)==6 and len(horizontales)==4
    paño=np.array([v.mean(axis=0)for v in testas])
    paño[:,2]=[abajo(m)for m in testas]
    puntos=px(paño)
    testas_error=np.linalg.norm(puntos-viguetas,axis=1)
    # Las dos familias de barras diagonales quedan en planos metálicos distintos.
    diagonales={}
    for v in (.063,.070):
        barras_inclinadas=[m for m in frente(lote,'Metal',v)if .11<ancho(m)<.30 and .17<alto(m)<.40 and izquierda(m)>7.35]
        assert len(barras_inclinadas)==48
        sentido=[np.sign(np.cov(m[:,[0,2]].T)[0,1])for m in barras_inclinadas]
        assert abs(sum(sentido))==48
        diagonales[str(round(v*1000))+'mm']=dict(piezas=len(sentido),sentido='ascendente'if sentido[0]>0 else'descendente')
    remaches=[m for m in frente(lote,'Metal',.085)if len(m)==6 and .017<ancho(m)<.023 and .017<alto(m)<.023 and izquierda(m)>7.35]
    assert len(remaches)==48
    co=np.stack([m.mean(axis=0)for m in remaches])
    centros=co[np.argsort(co[:,2])].reshape(4,12,3)
    verticales=np.array([g[:,0].mean()for g in barras[1:-1]])
    desfase=np.max(np.abs(np.sort(centros[:,:,0],axis=1)-verticales))
    assert desfase<.00003
    return dict(metodo='Se separan las caras frontales conexas en los planos de profundidad de la malla exportada. Se aplica la cámara de Escaparate.json sin volver a estimarla. Se contrasta el borde de las guías, el eje de los montantes y travesaños y el centro inferior de las testas de madera.',
        limites='Reproyección sobre las marcas del ajuste. Esta prueba evalúa la construcción del modelo. La foto procede de un solo punto de vista y no acredita la escala real. En los bastidores aparece el efecto de retranquear la madera con respecto al metal.',
        sha256_glb=sha(archivo),sha256_registro=sha(D/'Escaparate.json'),esquinas_px=res(q),
        contorno_px=resumen(abs(contorno)),barrotes_px=alineados(barras[1:-1],largueros),
        madera_px=alineados(madera,maderos),panel_inferior_px=alineados([horizontales[1]]*len(cotas),cotas),
        travesano_px=alineados([horizontales[2]]*len(travesano),travesano),
        testas_estimadas_px=res(puntos),testas_px=resumen(testas_error),
        diagonales=diagonales,remaches=dict(n=len(remaches),filas=4,centros_z_m=res(centros[:,:,2].mean(axis=1)),mayor_desfase_al_eje_mm=r(desfase*1000)))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--modelo',type=Path,default=R)
    ap.add_argument('--salida',type=Path,default=D/'Perfiles.json')
    args=ap.parse_args()
    o=controles(args.modelo)
    guardar(args.salida,o)
    print([(a,k['min_p05_med_p95_max'][2])for a,k in o.items()if a.endswith('_px')and isinstance(k,dict)])
