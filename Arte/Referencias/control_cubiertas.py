"""Contraste de las cubiertas GLB con puntos LiDAR de clase 6 fuera de las bandas de calibración.
Ejecutar con Python, NumPy, SciPy y laspy[lazrs]. No requiere Blender ni acceso de red.
"""
from pathlib import Path
import numpy as np
from geometria_control import triangulos,corte_vertical,distancia_superficie,zona,resumen
import json,sys,csv

root=Path(__file__).resolve().parent
src=Path(sys.argv[2]) if len(sys.argv)>2 else root.parents[1]/'BaseOriginal'
P=json.loads((src/'Base_Sepulveda/Volumenes_Catastro.json').read_text(encoding='utf-8'))
path=Path(sys.argv[1])
if path.suffix=='.npz':
    d=np.load(path)
    mask=d['c']==6
    cloud=np.column_stack([d[k][mask]for k in 'xyz'])
else:
    import laspy
    d=laspy.read(path)
    mask=(d.x>437110)&(d.x<437290)&(d.y>4572055)&(d.y<4572210)&(d.classification==6)
    cloud=np.column_stack([np.asarray(a)[mask]for a in [d.x,d.y,d.z]])-[437250,4572050,900]
with (root/'LiDAR.csv').open(encoding='utf-8') as f:
    bandas=list(csv.DictReader(f,delimiter=';'))
stats={}
figuras=[]
for nombre,ids in [('Museo',[586]),('Salvador',[394,395,396])]:
    tris,digest=triangulos(nombre)
    info={'glb_sha256':digest,'triangulos':len(tris),'partes':{}}
    stats[nombre]=info
    contornos=[np.array(P[i][1][0]) for i in ids]
    low=np.concatenate(contornos).min(axis=0)-.5
    high=np.concatenate(contornos).max(axis=0)+.5
    size=high-low
    a,b=contornos[0][1],contornos[0][0]
    t=(b-a)/np.linalg.norm(b-a)
    n=np.array([-t[1],t[0]])
    xy=cloud[:,:2]
    fuera=np.all((xy>low)&(xy<high),axis=1)
    datos=cloud[fuera]
    x,y=((datos[:,:2]-a)@np.column_stack((t,n))).T
    for f in bandas:
        if int(f['Parte_orientacion'])!=ids[0]:continue
        datos[(x>=float(f['x0']))&(x<=float(f['x1']))&(y>=float(f['y0']))&(y<=float(f['y1'])),2]=np.nan
    datos=datos[np.isfinite(datos[:,2])]
    observados=[]
    desviaciones=[]
    svg=[f'<svg viewBox="0 0 {size[0]:.3f} {size[1]:.3f}" role="img" aria-label="Plano de desviaciones en {nombre}. Norte arriba.">']
    for id,poly in zip(ids,contornos):
        pts=datos[zona(poly,datos[:,:2])]
        err=corte_vertical(tris,pts[:,:2])-pts[:,2]
        info['partes'][str(id)]=resumen(err)
        observados.extend(err)
        distancia=distancia_superficie(tris,pts)
        desviaciones.extend(distancia)
        pts_svg=' '.join(f'{x-low[0]:.3f},{high[1]-y:.3f}'for x,y in poly)
        svg.append(f'<polygon points="{pts_svg}" fill="#f3eddf" stroke="#5d5547" stroke-width=".08"/>')
        for (u,v,z),e in zip(pts,err):
            color='#191918' if not np.isfinite(e) else '#487565' if abs(e)<.50 else '#b75630' if e>0 else '#4862ac'
            texto=f'XY {u:.2f} {v:.2f} / LiDAR {z:.2f} / diferencia {e:+.2f} m' if np.isfinite(e) else 'Sin cubierta'
            svg.append(f'<circle cx="{u-low[0]:.2f}" cy="{high[1]-v:.2f}" r=".145" fill="{color}"><title>{texto}</title></circle>')
    svg.append('</svg>')
    info['total']=r=resumen(np.array(observados))
    info['distancia_3d_m']=dict(abs_mediana=round(float(np.median(desviaciones)),3),p95=round(float(np.quantile(desviaciones,.95)),3),maximo=round(float(np.max(desviaciones)),3),porcentaje_menor_05_m=round(100*np.mean(np.array(desviaciones)<.50),2))
    figuras.append(f'<article><h2>{nombre}</h2><p>{r["observaciones"]} retornos · error absoluto mediano de {r["error_abs_mediano"]:.3f} m</p>{"".join(svg)}</article>')
header="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Control de cubiertas · Sepúlveda</title>
<style>body{background:#f9f7f2;color:#25382e;font:16px/1.53 system-ui;margin:3vw auto;width:min(93vw,1370px)}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(445px,100%),1fr));gap:2rem}h1,h2{font:normal clamp(1.7rem,2.7vw,3rem) Georgia;margin:.4em 0}article{border-top:1px solid #999}a{color:inherit}span{margin-right:1em;font-weight:650}svg{width:100%;height:auto}p{margin:.75rem 0}circle:hover{stroke:#000;stroke-width:.05}footer{margin-top:2rem;font-size:.86rem}b{color:#8e4625}</style><body>
<b>SEPÚLVEDA · CONTROL DE GEOMETRÍA</b><h1>Altura visible desde arriba</h1>
<p>Resta de cotas en metros, modelo menos retorno LiDAR del 13 de septiembre de 2025. Norte arriba. Sitúa el puntero sobre un punto para leerlo. Los planos usan escalas de pantalla independientes.</p>
<p><span style="color:#487565">● Diferencia inferior a 0,50 m</span><span style="color:#b75630">● Modelo más alto</span><span style="color:#4862ac">● Modelo más bajo</span><span style="color:#191918">● Sin corte</span></p><main>"""
footer="""</main><p>Se han excluido las bandas de calibración y los 40 cm de contorno. Cada punto representa un retorno clasificado como edificio. Los huecos en blanco incluyen los descartes y zonas sin datos. Un retorno de fachada, una antena o un fallo de clasificación pueden dar diferencias grandes. El contraste usa el mismo vuelo que el ajuste y no certifica el resto de la arquitectura.</p>
<footer><a href="Control_cubiertas.json">Resultados</a> · <a href="Laminas.html">Fotografías</a> · <a href="../../Docs/Fuentes.md">Fuentes y condiciones</a><p>Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, 40227, geometrías transformadas sin carácter oficial.</p></footer></body></html>"""
(root/'Cubiertas.html').write_text(header+''.join(figuras)+footer,encoding='utf-8')
(root/'Control_cubiertas.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(stats,indent=2))
