"""Resumen de continuidad, cruce con las mallas y mediciones de giro del estudio de España 18."""
from visibilidad import *
def registros(Q,nombre):
    f=Q/(nombre+'.json')
    doc=leer(f)
    with gzip.open(Q/(nombre+'.gz'),'rt')as g:series=json.load(g)
    lineas=np.array([v[:8]for v in series])
    assert len(lineas)==doc['lecturas']
    return doc,lineas,series
def cambios(v,reg):
    ok=np.diff(v[:,0])==0
    d=np.diff(v[:,4:7],axis=0)[ok]
    q=np.linalg.norm(d,axis=1)
    a=np.array([p[8:10]if len(p)==10 else p[-5:-3]for p in reg])
    dif=np.diff(a,axis=0)[ok]
    angulares=np.abs(np.arctan2(np.sin(dif),np.cos(dif)))*180/np.pi
    centro=v[:,1:4].copy();centro[:,2]+=v[:,7]
    radio=np.linalg.norm(v[:,4:7]-centro,axis=1)
    return dict(radio_m=resumen(radio),giro_horizontal_grados=resumen(angulares[:,0]),
        giro_vertical_grados=resumen(angulares[:,1]),vectores_m=resumen(q),horizontal_m=resumen(np.linalg.norm(d[:,:2],axis=1)),
        vertical_m=resumen(abs(d[:,2])),mayores_40cm=int((q>.40).sum()),mayores_1m=int((q>1).sum()),
        z_mayor_40cm=int((abs(d[:,2])>.40).sum()))
def movimientos(Q,primero,segundo):
    a,p,aa=registros(Q,primero);b,q,bb=registros(Q,segundo)
    assert np.array_equal(p[:,:4],q[:,:4])and np.array_equal(p[:,7],q[:,7])
    assert all(v[8:-5]==k[8:-5]and v[-3:]==k[-3:]for v,k in zip(aa,bb))
    idx=q[:,0].astype(int)
    primera=np.array([o['primera']for o in b['registros']])[idx]
    assert all(aa[i]==bb[i] for i in np.flatnonzero(primera))
    delta=p[:,4:7]-q[:,4:7]
    n=np.linalg.norm(delta,axis=1)
    mascara=n>1.e-5
    giros=np.array([abs(v[-4]-k[-4])for v,k in zip(aa,bb)])*180/np.pi
    estado=dict(marcas=int(len(n)),en_primera=int(primera.sum()),modificadas=int(mascara.sum()),
        distancia_m=resumen(n[mascara]),descenso_m=resumen(delta[mascara,2]),
        inclinacion_grados=resumen(giros[mascara]),
        inicio=primero,antes=cambios(p,aa),final=segundo,despues=cambios(q,bb))
    return estado
def comparar_pies(Q,a,b):
    _,p,pa=registros(Q,a);_,q,pb=registros(Q,b)
    # Antes y después de cambiar la superficie, los dos centros mantienen XY, rumbo y tiempo.
    assert np.array_equal(p[:,:3],q[:,:3])
    assert all(v[-3:]==w[-3:]and v[8:-6]==w[8:-6]for v,w in zip(pa,pb))
    dz=[w[-6]-v[-6]for v,w in zip(pa,pb)if len(v)>13]
    return dict(inicio=a,fin=b,coinciden_xy_rumbos_e_instantes=True,
        cambio_z_elvira_m=resumen(q[:,3]-p[:,3]),cambio_z_mula_m=resumen(dz),
        cambios_z_elvira=int((p[:,3]!=q[:,3]).sum()),cambios_z_mula=int(np.count_nonzero(dz)))
def por_ritmo(reg,p):
    r=reg['registros']
    seleccionado=np.diff(p[:,0])==0
    idx=p[1:,0].astype(int)[seleccionado]
    salto=np.linalg.norm(np.diff(p[:,4:7],axis=0)[seleccionado],axis=1)
    def ficha(m):
        e=salto[m]
        q=int(idx[m][np.argmax(e)])
        return dict(n=len(e),sobre_40_cm=int((e>.40).sum()),sobre_1m=int((e>1).sum()),
            maximo_m=r6(e.max()),nombre=r[q]['nombre'],vuelta=r[q]['vuelta'],
            primera=r[q]['primera'],carrera=r[q]['carrera'],mula=r[q]['mula'])
    r6=lambda x:round(float(x),6)
    return {str(hz):ficha(np.array([r[i]['hz']==hz for i in idx]))for hz in (30,60,120)}
def resumir_series(Q,n):
    doc,p,_=registros(Q,n)
    out={k:v for k,v in doc.items()if k not in ('registros','recorridos_uv','metodo')}
    tramos={}
    for nom in dict.fromkeys(o['nombre']for o in doc['registros']):
        h=[o for o in doc['registros']if o['nombre']==nom]
        tramos[nom]=dict(ensayos=len(h),llegadas=sum(g['alcanzado']for g in h),lecturas=sum(g['lecturas']for g in h),
            incremento_m=max(g['incremento_m']for g in h),incremento_mula_m=max(g['incremento_mula_m']for g in h),
            ramal_max_m=max(g['ramal_max_m']for g in h),min_ojo_m=min(g['menor_cota_ojo_m']for g in h),
            contactos={k:sum(g[k]for g in h)for k in ('roces','estrecho','falloAnimal','hocico','grupa','flanco','pareja','paredBrazo')})
    out.update(sha256=sha(Q/(n+'.json')),tramos=tramos,incrementos_lente_por_hz=por_ritmo(doc,p))
    return out
def programa():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directorio',type=Path)
    ap.add_argument('variante',type=Path)
    ap.add_argument('--salida',type=Path,default=D)
    ap.add_argument('--solo-giros',action='store_true')
    a=ap.parse_args();q=a.directorio
    g=leer(q/'Giros.json')
    for m in ['giroA','giroB']:
        g[m]=comprobar(q/m,a.variante)
        g[m]['saltos']=cambios(*registros(q,m)[1:])
    assert g['giroB']['obstrucciones']['n']==0 and g['giroB']['centros_interceptados']['n']==0
    assert g['giroB']['saltos']['mayores_1m']==0 and not g['roces_luego']
    assert g['huellas']['poses']==sha(D/'Poses.json')
    print('Giros',[(m,g[m]['obstrucciones']['n'],g[m]['saltos']['mayores_1m'])for m in ('giroA','giroB')])
    guardar(a.salida/'Giros.json',g)
    if a.solo_giros:return
    mov=leer(q/'camara.json')
    d=dict(metodo=mov['metodo'],ejes=mov['recorridos_uv'],
        comprobacion='Se cotejan por separado la geometría anterior y la propuesta, cada una con el brazo anterior y el ajustado. En ambos pares se exige la misma posición y rumbo por cuadro para persona y animal y las mismas lecturas en primera persona.',
        contraste_de_superficies=comparar_pies(q,'anterior','camara'),
        repeticiones={n:resumir_series(q,n)for n in ('anterior','camaraBase','ensayo','camara')},
        antes=movimientos(q,'anterior','camaraBase'),ensayo=movimientos(q,'ensayo','camara'))
    assert all(not t['errores']for t in d['repeticiones'].values())
    assert leer(q/'camara_poses.json')==leer(D/'Poses.json')
    guardar(a.salida/'Marchas.json',d)

    print('Paso',d['ensayo']['descenso_m'])
if __name__=='__main__':programa()
