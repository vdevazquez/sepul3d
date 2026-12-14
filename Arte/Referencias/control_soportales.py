"""Cuantifica el vacío de puntos de suelo entre el muro de la galería y el borde exterior.
Uso con tesela 437-4573 de 2025 y carpeta que contiene Base_Sepulveda, indicadas como argumentos.
"""
import json,sys,numpy as np,laspy
from pathlib import Path
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parent
src=Path(sys.argv[2])
P=json.loads((src/'Base_Sepulveda/Volumenes_Catastro.json').read_text(encoding='utf-8'))
g=np.array(json.loads((root.parent/'Nube'/'suelo2025.json').read_text()))
d=laspy.read(sys.argv[1])
sel=(d.x>=437315)&(d.x<=437375)&(d.y>=4572005)&(d.y<=4572065)&(d.classification==2)
L=np.column_stack([np.asarray(e)[sel] for e in [d.x,d.y,d.z]])-[437250,4572050,900]
tree=cKDTree(L[:,:2])
def contiene(poly,v):
    q=np.zeros(len(v),bool)
    for (x,y),(X,Y) in zip(poly,np.roll(poly,-1,axis=0)):
        if abs(Y-y)<1e-8:continue
        q^=((v[:,1]>y)!=(v[:,1]>Y))&(v[:,0]<(X-x)*(v[:,1]-y)/(Y-y)+x)
    return q
salida=[]
for num,id,j,fondo in [(5,832,4,2.38),(6,831,3,2.38),(7,829,1,None)]:
    poly=np.asarray(P[id][1][0])
    A=poly[(j+1)%len(poly)];B=poly[j]
    W=np.linalg.norm(B-A);t=(B-A)/W;n=np.array([-t[1],t[0]])
    superficie=np.array([A,B,B-fondo*n,A-fondo*n]) if fondo else poly.copy()
    # Máscara de un anillo en metros locales. La posición del alero es una estimación a partir de clase 6.
    puntos=contiene(superficie,L[:,:2])
    area=.5*abs(np.dot(superficie[:,0],np.roll(superficie[:,1],1))-np.dot(superficie[:,1],np.roll(superficie[:,0],1)))
    i,k=np.indices(g.shape)
    xy=np.c_[k.ravel()*.5-152.5,152.5-i.ravel()*.5]
    dentro=contiene(superficie,xy)
    z=g.ravel()[dentro]
    dist=tree.query(xy[dentro])[0]
    u,v=((L[:,:2]-A)@np.column_stack([t,n])).T
    fuera=v<-(fondo or 0)
    cerca=(u>=0)&(u<=W)&fuera
    exterior=L[cerca&(v>-5.125),2]
    salida.append({'numero':num,'parte':id,'puntos':superficie.round(4).tolist(),
        'origen_contorno':'frente DGC y vuelo estimado de 2,38 m' if fondo else 'parte DGC completa',
        'area_m2':round(area,3),'clase_2_dentro':int(puntos.sum()),'nodos_malla':len(z),
        'z_malla_min_max_m':np.round([z.min(),z.max()],3).tolist(),
        'distancia_mediana_maxima_nodo_retorno_suelo_m':np.round([np.median(dist),dist.max()],3).tolist(),
        'primer_retorno_exterior_desde_arista_DGC_m':round(-v[cerca].max(),3),
        'suelo_exterior_a_5m_n':len(exterior),
        'suelo_exterior_a_5m_p05_med_p95_m':np.round(np.percentile(exterior,[5,50,95]),3).tolist()})
    assert not puntos.any()
(root/'Soportales_sin_suelo_observado.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2),encoding='utf-8')
for i in salida:print(i)
