"""Recorte de la hipótesis inicial al intervalo sin retornos bajos en ninguna de las dos campañas."""
from contraste import *
def control():
    pplan=A.parent/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json'
    planta=leer(pplan)[490][1]
    perfil=sh.Polygon(planta[0],planta[1:])
    pcalle=A/'Calles/Atributos_OSM.json'
    calle=sh.LineString(next(x['xy']for x in leer(pcalle)['vias']if x['id']==35913295))
    s=np.array(leer(A/'Nube/suelo2025.json'))
    Q=cargar(Path(sys.argv[1]))
    archivo=np.load(sys.argv[2]);R=limitar(np.stack([archivo[k]for k in 'xyzc'],axis=1))
    V,cambios,ajuste,a,b,reserva=calcular(s,R,Q)
    pre=leer(P/'Nodos_prueba.json')
    assert pre['nodos']==cambios
    # Mantener las celdas de todos los ecos adyacentes de ambas campañas a nivel de calle o de vegetación.
    h=np.vstack([Q[:,:4],R[:,:4]])
    h=h[(h[:,2]>=74.)&(h[:,2]<=80.)].copy()
    h[:,3]=2
    ocupado=bloqueados(h)
    # Solo el rebose del nivel alto, no los abultamientos menores de la cota baja.
    # Se mira como máximo una fila hacia el interior del alzado.
    c=[]
    W=s.copy()
    for i,j,z,w in cambios:
        x,y=.5*(j-305),.5*(305-i)
        u,d=ejes(np.array([[x,y]]))
        if z<=76.6 or d[0]<-.5 or ocupado[i,j]:continue
        c.append([i,j,z,w])
        W[i,j]=w
    assert np.array_equal(superficie(s,h),superficie(W,h))
    assert not np.any(bloqueados(R)&(s!=W))
    H=huella(s,W,perfil,calle)
    reservas=validar(s,W,np.vstack([a[:,:3],b[:,:3]]),reserva,ajuste['sesgo_m'])
    assert reservas['reserva_2018']['cambian']==0
    doc=dict(pre,nodos=c,ensayo='Variante de recorte mínimo sin tocar las celdas de los retornos adyacentes de 2018 y 2025 entre Z local 74 y 80. Sin uso en la escena vigente.',
        ecos_de_ambas_campanas_sin_cambio=len(h),reserva=reservas,superficie=H,sha256_prueba_amplia=firma(P/'Nodos_prueba.json'))
    escribir(P/'Nodos_estrecha.json',doc)
    print(c)
    print(H)
if __name__=='__main__':control()
