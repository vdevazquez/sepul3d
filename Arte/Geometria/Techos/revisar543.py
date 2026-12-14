"""Revisión independiente de Trigo 5, sin escribir las geometrías de Trigo."""
from ajustar import *
from shapely import contains_xy
from shapely.geometry import MultiPoint
P=np.c_[raw['x'],raw['y'],raw['z'],raw['c']].astype(float)
P=P[(P[:,0]>-4)&(P[:,0]<24)&(P[:,1]>-48)&(P[:,1]<-14)]
info={};echoes=[];mid=[]
for i in [543,544,545,541]:
    p=Polygon(allparts[i][1][0])
    rows=[]
    for d in [0,.25,.5,1.0]:
        poly=p.buffer(-d)
        if poly.area<.15:continue
        obs=P[contains_xy(poly,*P[:,:2].T)]
        h=obs[:,2]-at(obs[:,:2])
        ground=obs[obs[:,3]==2]
        row={'retiro_borde_m':d,'area_m2':round(poly.area,4),'retornos':len(obs),'c2':len(ground),'c6':int(sum(obs[:,3]==6)),
             'mas_de_6_m_sobre_suelo':int(sum(h>6)),'mas_de_3_m_sobre_suelo':int(sum(h>3)),
             'mediana_z_local_m':round(float(np.median(obs[:,2])),4)}
        if i==543:
            row['clases']={int(c):int(sum(obs[:,3]==c)) for c in np.unique(obs[:,3])}
            row['z_clase2_m_LOCAL_p05_p50_p95']=np.percentile(ground[:,2],[5,50,95]).round(3).tolist()
            if d==0:echoes=obs.round(4).tolist()
            if d==1:mid=np.asarray(poly.exterior.coords).round(5).tolist()
        rows.append(row)
    info[i]=rows
assert info[543][-1]['c2']>=15 and info[543][-1]['c6']==0 and info[543][-1]['mas_de_3_m_sobre_suelo']==0
assert all(info[i][-1]['c6']==info[i][-1]['retornos'] for i in [541,544,545])
report={'control':info,'metodo':'Cuatro recortes interiores sobre los mismos anillos DGC. Recuento de clases sin filtrar. Las alturas sobre suelo usan la misma malla de 2025 y no aportan una observación independiente.',
        'lectura':'En julio de 2023 se aprecia cubierta. El área interior en septiembre de 2025 tiene ecos de suelo y ninguno de edificio. La ortofoto expedita deja ver una cuña clara entre los cuerpos contiguos. No se sostiene una cubierta continua de tres plantas para esa fecha. Permanecen ecos altos de borde que pueden incluir restos o vuelos de los vecinos.',
        'aviso':'La ortofoto expedita utiliza orientación directa y no permite fechar la intervención. Confirmar el estado de 2026 antes de dar continuidad a las obras o suprimir la limitación de paso.',
        'base_nube_sha256':hashlib.sha256(cloud.read_bytes()).hexdigest(),'contorno_interior_1m':mid,'retornos_x_y_z_local_clase':echoes,
        'credito':read(root/'singulares.json')['credito']}
(root/'control_543.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(info[543][0],info[543][-1])
