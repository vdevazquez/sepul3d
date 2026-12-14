"""Evalúa los GLB de las dos plazas, incluido Casco_2025 cuando sostiene un alzado.
El control usa la adquisición con que se trabajó. No sustituye una segunda medición de campo.
"""
from pathlib import Path
import numpy as np,json,sys,hashlib
from geometria_control import triangulos,corte_vertical,distancia_superficie,zona,resumen
root=Path(__file__).resolve().parent
def cargar(path):
    if path.suffix=='.npz':
        d=np.load(path)
        datos=d['p'] if 'p' in d else np.column_stack([d[k]for k in 'xyzc'])
        return datos[datos[:,3]==6,:3]
    import laspy
    trozos=[]
    with laspy.open(path,laz_backend=laspy.LazBackend.Lazrs)as fuente:
        for d in fuente.chunk_iterator(200000):
            mask=(d.x>437240)&(d.x<437405)&(d.y>4571950)&(d.y<4572102)&(d.classification==6)
            if np.any(mask):
                trozos.append(np.column_stack([np.asarray(a)[mask]for a in [d.x,d.y,d.z]])-[437250,4572050,900])
    return np.vstack(trozos)
data=np.unique(np.vstack([cargar(Path(k)) for k in sys.argv[1:3]]),axis=0)
src=Path(sys.argv[3])
P=json.loads((src/'Base_Sepulveda/Volumenes_Catastro.json').read_text(encoding='utf-8'))
g=np.array(json.loads((root.parent/'Nube'/'suelo2025.json').read_text()))
def piso(X,Y):
    i,j=(152.5-Y)*2,(152.5+X)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    val=(1-u-v)*g[a,b]+u*g[a+1,b]+v*g[a,b+1] if u+v<=1 else (u+v-1)*g[a+1,b+1]+(1-u)*g[a,b+1]+(1-v)*g[a+1,b]
    op=(1-u)*g[a,b]+(u-v)*g[a+1,b]+v*g[a+1,b+1] if u>v else (1-v)*g[a,b]+(v-u)*g[a,b+1]+u*g[a+1,b+1]
    return np.round([val,abs(val-op)],5)
casco=root.parent/'Geometria'/'Techos'
previos=json.loads((casco/'partes.json').read_text())
tri_casco,digest_casco=triangulos(casco/'Casco_2025.glb')
stats={}
ocupacion=set()
verticales=[];espaciales=[];anillos=[];propias=[];dependientes=[]
sin_puntos=[]
# El contraste de las plazas se limita a estas cubiertas. Las demás calles y piezas de mobiliario
# tienen controles propios. Encuentro se verifica por su matriz, para no duplicar partes.
parcelas={'Esquina25','Este11','Este9','Plaza821','Plaza834','Soportales','Sur13','Sur15','Sur16','Sur17','Sur18','Sur19','Sur24','Trigo'}
for archivo in sorted(root.glob('*_ensayo.glb')):
    nombre=archivo.name.replace('_ensayo.glb','')
    if nombre not in parcelas and nombre!='Encuentro':continue
    tris,digest=triangulos(nombre)
    info=json.loads(archivo.with_suffix('.json').read_text(encoding='utf-8'))
    if nombre=='Encuentro':
        # 0747 y 0748 ya aportan retornos de cubierta con Esquina25.
        # EsquinaCarcel/control_cubierta.py mide 0542 junto a los paños de Castillo
        # y Carcel, clasifica los ecos del cuerpo alto y comprueba los recortes.
        assert info['sustituye_visual']==[] and info['sobre_parte']==[542,747,748]
        assert np.isfinite(tris).all() and len(tris)==info['malla']['triangulos']
        ruta='EsquinaCarcel/Esquina_clara.glb' if info['respaldo'].get('variante')=='F' else 'Trigo7/Encuentro_Trigo7.glb'
        original,huella=triangulos(root/ruta)
        assert info['respaldo']['sha256_propuesta']==huella and np.array_equal(tris,original)
        continue
    propios=info.get('sustituye_visual',[])
    adjuntos=info.get('sobre_parte',[])
    assert not (set(propios)&set(previos))
    assert set(adjuntos).issubset(previos)
    ids=propios+adjuntos
    assert not (set(ids)&ocupacion)
    ocupacion.update(ids)
    propias.extend(propios);dependientes.extend(adjuntos)
    assert np.isfinite(tris).all()
    assert len(tris)==info['malla']['triangulos']
    conjunto={'glb_sha256':digest,'triangulos':len(tris),'dependencia_sha256':digest_casco if adjuntos else None,'partes':{}}
    stats[nombre]=conjunto
    for id in ids:
        poly=np.asarray(P[id][1][0])
        x0,y0=poly.min(axis=0)-.5
        x1,y1=poly.max(axis=0)+.5
        d=data[(data[:,0]>=x0)&(data[:,0]<=x1)&(data[:,1]>=y0)&(data[:,1]<=y1)]
        pts=d[zona(poly,d[:,:2])]
        malla=np.concatenate([tris,tri_casco]) if id in adjuntos else tris
        minimo=malla.min(axis=1);maximo=malla.max(axis=1)
        malla=malla[(minimo[:,0]<x1)&(minimo[:,1]<y1)&(maximo[:,0]>x0)&(maximo[:,1]>y0)]
        if not len(pts):
            conjunto['partes'][id]={'n':0};sin_puntos.append(id);continue
        err=corte_vertical(malla,pts[:,:2])-pts[:,2]
        dist=distancia_superficie(malla,pts)
        assert np.isfinite(err).all()
        verticales.append(err);espaciales.append(dist);anillos.append(pts)
        conjunto['partes'][id]={'malla':'Casco y alzado' if id in adjuntos else 'pieza propia','vertical':resumen(err),'espacial':resumen(dist)}
        print(nombre,id,len(pts),np.percentile(abs(err),[50,95,100]).round(3),np.percentile(dist,[50,95,100]).round(3))
    mobiliario=info.get('mobiliario','mobiliario_trigo.json' if nombre=='Trigo' else '')
    if mobiliario:
        objetos=json.loads((root/mobiliario).read_text(encoding='utf-8'))
        medidas=[]
        for ob in objetos:
            esq=np.asarray(ob['puntos']);assert esq.shape==(4,2) and ob['alto']>0
            v=esq.mean(axis=0);z,dz=piso(*v)
            medidas.append({'XY':v.round(3).tolist(),'Z':float(z),'diferencia_diagonales_m':float(dz),'alto':ob['alto']})
        conjunto['mobiliario']=medidas
assert set(stats)==parcelas
(root/'Control_plaza.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')

pts=np.vstack(anillos)
assert len(np.unique(pts,axis=0))==len(pts)
e=np.concatenate(verticales)
d=np.concatenate(espaciales)
balance={'interpretacion':'Comprobación de las cubiertas exportadas sobre el mismo vuelo que se empleó para el ajuste. Los percentiles globales se calculan sobre cada retorno. Las partes con más superficie aportan más observaciones. Sin validación de huecos ni del interior de los soportales.',
    'modulos':len(stats),'n_partes':len(ocupacion),'partes_sin_muestra':sorted(sin_puntos),
    'sustituye_visual':sorted(propias),'sobre_parte':sorted(dependientes),
    'obstaculos':sum(len(obj.get('mobiliario',[]))for obj in stats.values()),
    'triangulos_sin_casco':sum(obj['triangulos']for obj in stats.values()),'vertical':resumen(e),'espacial':resumen(d),
    'vertical_menor_05_m':int((abs(e)<.5).sum()),'espacial_menor_05_m':int((abs(d)<.5).sum())}
(root/'Resumen_plaza.json').write_text(json.dumps(balance,ensure_ascii=False,indent=2),encoding='utf-8')
print(balance)
