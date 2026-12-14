"""Verifica el cierre y evita cambiar de nivel al salir de la franja, incluso en coma simple."""
from perfil_apoyo import *

def revisar(nombre):
    p=leer(R/nombre)
    cells=set(tuple(k)for k in p['celdas'])
    v=np.asarray(p['vertices'])
    f=np.asarray(p['triangulos'])[:,:3]
    assert len(np.unique(v[:,:2],axis=0))==len(v)
    old=antigua(v[:,:2])
    s,e=recta(v[:,:2]).T
    grid=np.isclose(2*v[:,:2],np.round(2*v[:,:2]),atol=1.e-8,rtol=0).all(axis=1)
    cambiados=abs(v[:,2]-old)>1.e-7
    shared={tuple(x)for x in v[grid,:2]}
    comunes=[]
    for src in PREVIOS:
        data=leer(src)
        assert not cells.intersection(tuple(t)for t in data['celdas'])
        bases={tuple(a[:2]):a[2]for a in data['vertices']}
        puntos=shared.intersection(bases)
        if puntos:
            for a in v:
                if tuple(a[:2]) in puntos:
                    assert abs(a[2]-bases[tuple(a[:2])])<1.e-6
            comunes.append(dict(pieza=src.name,nodos=len(puntos)))
    cc=collections.Counter(tuple(sorted((i,j)))for a,b,c in f for i,j in [(a,b),(b,c),(c,a)])
    assert set(cc.values())=={1,2}
    borde=np.array([k for k,n in cc.items()if n==1])
    v32=v.astype('f4').astype(float)
    ring=v32[borde]
    assert np.allclose(np.linalg.norm(ring[:,0,:2]-ring[:,1,:2],axis=1),.5)
    assert np.all(grid[borde])
    assert np.allclose(v32[borde,2],old[borde].astype('f4'),atol=0,rtol=0)
    # Cada lado exterior coincide con exactamente un vecino regular o parcheado.
    sides=collections.Counter()
    for i,j in cells:
        pts=[(.5*j-152.5+.5*dx,152.5-.5*i-.5*dy)for dx,dy in [(0,0),(1,0),(1,1),(0,1)]]
        for a,b in zip(pts,pts[1:]+pts[:1]):
            sides[tuple(sorted([a,b]))]+=1
    assert {tuple(sorted([tuple(a[:2]),tuple(b[:2])]))for a,b in ring}=={k for k,n in sides.items()if n==1}
    idx=np.unique(f[np.any(cambiados[f],axis=1)])
    sl,el=recta(v32[idx,:2]).T
    assert np.min(sl)>=77.50 and np.max(sl)<=87.85 and np.min(el)>=.10 and np.max(el)<=2.2
    # Verificación de pendientes en una batería de franjas, usando el mismo redondeo que el juego.
    perfil=[]
    for E in np.round(np.arange(-1.,2.701,.05),3):
        q=mundo(np.linspace(77.30,88.10,1081),E)
        W,mask=interpolador(v32[:,:2],f,q)
        h=antigua(q)
        he=W@v32[:,2]
        he[~mask]=h[~mask]
        if E<=.10 or E>=2.20:
            assert max(abs(he-h))<.00001
        perfil.append(dict(E_m=E,cambio_max_m=round(max(abs(he-h)),7),
                     delta_en_10cm_antes_m=round(max(abs(h[10:]-h[:-10])),7),
                     delta_en_10cm_despues_m=round(max(abs(he[10:]-he[:-10])),7),
                     retrocesos_antes=int(np.sum(np.diff(h)<-.000001)),
                     retrocesos_despues=int(np.sum(np.diff(he)<-.000001))))
    assert not any(u['retrocesos_despues']>u['retrocesos_antes']for u in perfil)
    return dict(archivo=nombre,sha256=sha(R/nombre),celdas=len(cells),nodos=len(v),nodos_originales=int(grid.sum()),
       nodos_originales_corregidos=int(np.sum(grid&cambiados)),nodos_nuevos=int((~grid).sum()),nodos_corregidos=int(cambiados.sum()),
       caras=len(f),limites_efectivos=dict(S_m=stats(sl),E_m=stats(el)),diferencias_en_nodos_originales_m=stats(v[grid,2]-old[grid]),
       diferencias_totales_m=stats(v[:,2]-old),aristas_exteriores=len(borde),compartidos= comunes,
       error_exterior_float32_m=round(np.max(abs(v32[borde,2]-old[borde].astype('f4'))),9),
       perfiles=perfil)

if __name__=='__main__':
    out=[revisar(k)for k in ['Perfil_2.json','Perfil_3.json','Perfil_2_suave.json']]
    guardar('Empalmes.json',dict(ensayos=out))
    for k in out:
        print({i:v for i,v in k.items()if i!='perfiles'})
