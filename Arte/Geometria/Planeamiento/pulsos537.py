"""Contraste de los errores extremos del faldón de 0537 conservando la propuesta inicial.
Requiere la tesela original PNOA-LiDAR de 2025 437-4573 y laspy con lazrs.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from shapely import contains_xy,distance,points,LineString,Polygon
root=Path(__file__).parent.resolve()
read=lambda fn:json.loads((root/fn).read_text(encoding="utf-8"))
digest=lambda fn:hashlib.sha256(fn.read_bytes()).hexdigest()
def evaluar(faldon,p):
    xyz=np.array(faldon['puntos'])
    t=np.array(faldon['tri'])
    pts=xyz[t,:2]
    inv=np.linalg.inv((pts[:,1:]-pts[:,:1]).transpose(0,2,1))
    heights=[]
    for group in np.array_split(p,1+len(p)//90):
        uv=np.einsum('tij,ntj->nti',inv,group[:,None,:2]-pts[None,:,0,:])
        weights=np.concatenate([1-uv.sum(2,keepdims=True),uv],axis=-1)
        ip=weights.min(axis=2).argmax(axis=1)
        w=weights[np.arange(len(group)),ip,:]
        assert w.min()>-.001
        heights.extend((w*xyz[t[ip],2]).sum(axis=1))
    return np.asarray(heights)

def contrastar(src):
    import laspy
    control=read('Control_537.json')
    faldon=read('Faldon_537.json')
    SHA=digest(src)
    assert SHA=='b3045b595c2072013df96e2b82339e80076faafc784068c0cbeb44eec6fb1af8'
    data=[]
    with laspy.open(src) as f:
        for v in f.chunk_iterator(600000):
            x=np.asarray(v.x)-437250
            y=np.asarray(v.y)-4572050
            keep=(x>24)&(x<49)&(y>-10)&(y<19)&(np.asarray(v.withheld)==0)
            if not keep.any():continue
            q=v[keep]
            data.append(np.column_stack([x[keep],y[keep],np.asarray(q.z)-900,
                           q.classification,q.gps_time,q.return_number,q.number_of_returns,q.point_source_id]))
    full=np.vstack(data)
    anillo=control['anillo']
    planta=Polygon(anillo)
    mask=contains_xy(planta,full[:,0],full[:,1])&(full[:,3]==6)
    p=full[mask]
    assert len(p)==control['todos_clase6']['n']
    pts=points(p[:,:2])
    south=distance(pts,LineString(anillo[8:10]))
    sel=(south>.60)&(distance(pts,planta.exterior)>.095)
    assert sum(sel)==control['retenidos_z_local']['n']
    res=p[:,2]-evaluar(faldon,p)
    abs_e=np.abs(res)
    def metric(m):
        e=abs_e[m]
        return dict(n=len(e),mediana_p95_max_m=np.percentile(e,[50,95,100]).round(5).tolist() if len(e) else [],
            por_debajo_mas_de_50cm=int(sum(res[m]<-.50)),por_encima_mas_de_50cm=int(sum(res[m]>.50)),
            dentro_de_25cm=int(sum(e<=.25)))
    assert metric(sel)['dentro_de_25cm']==control['propuesta']['a_menos_de_25cm_de_retenidos']
    first=p[:,5]==1
    same={}
    for i,pt in enumerate(p):
        if first[i] or abs_e[i]<.25:continue
        f=full[(full[:,4]==pt[4])&(full[:,7]==pt[7])&(full[:,5]==1)]
        assert len(f)<=1
        inside=len(f) and contains_xy(planta,f[0,0],f[0,1])
        same[str(i)]={'en_ajuste':bool(sel[i]),'n_retorno':int(pt[5]),'residuo_m':round(float(res[i]),5),
                      'primer_retorno_dentro':bool(inside),
                      'desfase_primer_retorno_m':round(float(f[0,2]-evaluar(faldon,f)[0]),5) if inside else None}
    out=dict(creditos=control['creditos'],fecha_vuelo='13/09/2025',sha256_laz=SHA,
             sha256_faldon=digest(root/'Faldon_537.json'),
             criterio='Residuo en Z igual a cota del eco menos cota de la malla en XY. Se identifica cada pulso con el tiempo GPS completo y el identificador de pasada. El índice es la posición del eco en los de clase 6 dentro del contorno, empezando en cero.',
             alcance='Lectura del mismo vuelo. La malla se calculó antes del contraste y mantiene su forma. Un retorno secundario bajo no basta para justificar un hueco.',
             todos=metric(np.ones(len(p),dtype=bool)),primeros=metric(first),posteriores=metric(~first),
             retenidos=metric(sel),retenidos_primeros=metric(sel&first),retenidos_posteriores=metric(sel&~first),
             alta_0539=metric((south<.6)&(p[:,2]>94.57)),posteriores_mas_de_25cm=same)
    (root/'Pulsos_537.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('laz',type=Path)
    contrastar(parser.parse_args().laz)
