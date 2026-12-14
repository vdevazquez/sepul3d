"""Reproyección de control respecto de vista oblicua 2016, sin reedición ni distribución de fotos."""
from norte import *
# Cuatro controles extremos, en parte ocluidos, de la otra foto. El ajuste
# de las dos vistas impone la misma anchura DGC y la misma altura supuesta.
oblicua=[(697,260),(891,101),(930,593),(728,590)]
N=transform(oblicua)
B=np.linalg.inv(N)
# Centros de las nueve balconeras sobre el plano de fachada. No son las
# puntas de los balcones ni el plano exterior de la rejería.
points=[(751,431),(801,421),(865,403),(743,349),(789,328),(850,298),(735,268),(777,241),(830,202)]
result=[]
for mark,obs2 in zip(obs[3:],points):
    name,x,y,X,Y=mark
    coord=(map2(M,x,y)+map2(M,X,Y))*.5
    control=map2(N,*obs2)
    projected=map2(B,*coord)
    err=np.linalg.norm(projected-obs2)
    discrepancy=np.linalg.norm(control-coord)
    result.append([name,*obs2,*projected.round(3),round(err,3),*coord.round(4),*control.round(4),round(discrepancy,4)])
with (root/'Norte_2016.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';')
    w.writerow('marca X_2016_px Y_2016_px X_proyectado_px Y_proyectado_px residuo_px d_2012_m_est h_2012_m_est d_2016_m_est h_2016_m_est discrepancia_plano_m_est'.split())
    w.writerows(result)
def stats(values):
    return {'mediana':round(float(np.median(values)),4),'min':round(float(min(values)),4),'max':round(float(max(values)),4)}
sizes=[row[-1] for row in result]
q={'fuente':'Vista de 2016 de Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0, ver Fuentes.md. Escala de lectura 960 × 720.',
   'control_px':oblicua,'marcas':len(result),'residuo_px':stats([row[5] for row in result]),
   'discrepancia_plano_m_est':stats(sizes),'marcas_con_discrepancia_superior_a_15cm':sum(int(t>.15) for t in sizes),
   'limites':'Control entre dos interpretaciones de fotografía oblicua. Ambas comparten dimensiones de homografía supuestas. No hay calibración de objetivos ni medidas terrestres. La discrepancia no acota el error real ni permite validar huecos.'}
(root/'control_norte_2016.json').write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(q,ensure_ascii=False,indent=2))
