"""Fotointerpretación exploratoria de la fachada clara sobre 0817 y 0819.
Las posiciones de lectura no son datos de catastro. Los huecos se aplican
solo a la maqueta de ensayo, con referencia cruzada a la vista de 2016.
"""
from pathlib import Path
import numpy as np,csv,json
root=Path(__file__).parent.resolve()
marks=[(52.46,-7.77),(59.56,-9.08),(62.63,-9.64),(63.83,-9.81)]
width=sum(np.linalg.norm(np.subtract(a,b)) for a,b in zip(marks,marks[1:]))
height=92.58-78.90
# Las esquinas inferiores están parcialmente ocultas por la rasante y objetos.
ctrl=[(298,308),(422,275),(424,505),(293,506)]
def transform(points):
    rows=[]
    for (x,y),(u,v) in zip(points,[(0,height),(width,height),(width,0),(0,0)]):
        rows.append([x,y,1,0,0,0,-u*x,-u*y,u]);rows.append([0,0,0,x,y,1,-v*x,-v*y,v])
    arr=np.array(rows)
    return np.r_[np.linalg.solve(arr[:,:8],arr[:,8]),1].reshape(3,3)
def map2(M,x,y):
    p=M@[x,y,1]
    return p[:2]/p[2]
M=transform(ctrl)
# Observaciones del archivo norte.jpg, 960 × 720, píxeles desde arriba a la izquierda.
# Los pares describen puntos opuestos, no un rectángulo de recorte.
obs=[
 ('PB_izquierda',311,505,328,460),('PB_centro',344,505,360,456),('PB_derecha',373,505,399,451),
 ('P1_izquierda',313,441,326,407),('P1_centro',347,440,360,400),('P1_derecha',381,436,396,395),
 ('P2_izquierda',314,390,327,353),('P2_centro',347,385,361,347),('P2_derecha',382,381,397,339),
 ('P3_izquierda',316,340,330,311),('P3_centro',348,331,362,302),('P3_derecha',383,325,397,292)]
with (root/'Norte.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';')
    w.writerow('id x_izq_px y_pie_px x_der_px y_alto_px d0_m_est d1_m_est z0_m_est z1_m_est pie'.split())
    for name,x,y,X,Y in obs:
        a,b=map2(M,x,y);c,d=map2(M,X,Y)
        status='oculto, línea supuesta' if name.startswith('PB') else 'aproximado'
        w.writerow([name,x,y,X,Y,round(a,3),round(c,3),round(b,3),round(d,3),status])
report={'fuente':'norte.jpg · Rowanwindwhistler, 2012-08-18, CC BY-SA 3.0. Ver Fuentes.md.',
    'control_px':ctrl,'XY_tramos_local':marks,'altura_rectificacion_m':height,
    'ancho_m':round(width,4),'homografia_px_a_m':M.tolist(),'rasante_referencia_m':78.90,
    'nota':'La esquina inferior está ocluida. La rasante varía de un extremo a otro. Sin control independiente de dimensiones de huecos.'}
(root/'control_norte.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
