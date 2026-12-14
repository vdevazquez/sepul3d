"""Contraste de Casa Consistorial y frente 0821. Requiere NumPy, SciPy, laspy[lazrs].
Uso: python control_trigo.py tesela4374573.laz tesela4374572.laz ../../BaseOriginal
Se evalúa la misma adquisición LiDAR que guió los faldones. No es validación exterior.
"""
from pathlib import Path
import numpy as np,json,sys
from geometria_control import triangulos,corte_vertical,distancia_superficie,zona,resumen
root=Path(__file__).resolve().parent
def cargar(path):
    if path.suffix=='.npz':
        d=np.load(path)
        datos=d['p'] if 'p' in d else np.column_stack([d[k]for k in 'xyzc'])
        return datos[datos[:,3]==6,:3]
    import laspy
    d=laspy.read(path)
    mask=(d.x>437270)&(d.x<437330)&(d.y>4571982)&(d.y<4572062)&(d.classification==6)
    return np.column_stack([np.asarray(a)[mask]for a in [d.x,d.y,d.z]])-[437250,4572050,900]
data=np.unique(np.vstack([cargar(Path(k)) for k in sys.argv[1:3]]),axis=0)
src=Path(sys.argv[3])
P=json.loads((src/'Base_Sepulveda/Volumenes_Catastro.json').read_text(encoding='utf-8'))
stats={}
for nombre,id,ia,ib,z0 in [('Trigo',551,2,1,77.20),('Plaza821',821,0,-1,78.61)]:
    tris,digest=triangulos(nombre)
    poly=np.asarray(P[id][1][0])
    pts=data[zona(poly,data[:,:2])]
    assert len(pts)>300
    err=corte_vertical(tris,pts[:,:2])-pts[:,2]
    dist=distancia_superficie(tris,pts)
    ajuste={'glb_sha256':digest,'triangulos':len(tris),'parte':id,'vertical':resumen(err),'espacial':resumen(dist)}
    stats[nombre]=ajuste
    assert np.isfinite(err).all()
    # Ajuste de referencia local, de nuevo sobre la nube completa. El modelo congela el ajuste de trabajo anterior.
    a,b=poly[ia],poly[ib]
    eje=(b-a)/np.linalg.norm(b-a)
    x,y=((pts[:,:2]-a)@np.column_stack([eje,[-eje[1],eje[0]]])).T
    z=pts[:,2]
    bases=np.column_stack([x,y,np.ones(len(x))])
    ajustes=[('plaza',y<4.89,[-.0004,.5142,84.9156]),('trasera',y>5.70,[-.03134,-.51193,90.4535])] if id==551 else [('plaza',y<6.45,[.028382,.324335,91.50777]),('trasera',y>7.5,[-.05677,-.31872,96.21447])]
    for lado,filtro,ref in ajustes:
        ajuste[lado]={'coeficientes_modelo':ref,'reajuste_centro':{}}
        prec=ref
        for paso in range(5):
            resp=filtro&(np.abs(bases@prec-z)<.20)
            prec=np.linalg.lstsq(bases[resp],z[resp],rcond=None)[0]
        ajuste[lado]['reajuste_centro']={'coeficientes':np.round(prec,6).tolist(),'n':int(resp.sum()),'total':int(filtro.sum()),'error_sobre_faldon_modelado':resumen((bases@ref-z)[resp])}
    print(nombre,ajuste['vertical'],ajuste['espacial'])
(root/'Control_trigo.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
