"""Registro de lectura manual de la fachada. No altera ni redistribuye los píxeles."""
from pathlib import Path
import math,csv
import numpy as np
raiz=Path(__file__).parent
# Frente candidato de Parte_0540. Cotas a comprobar in situ.
W=math.dist((47.35,-20.64),(50.69,-11.28))
# Coordenadas de píxel en la miniatura regidor.jpg de 960x1009.
esquinas=[(55,923),(795,910),(766,304),(86,304)]
ecuaciones=[]
for (x,y),(u,v) in zip(esquinas,[(0,0),(1,0),(1,1),(0,1)]):
    ecuaciones.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
matriz=np.append(np.linalg.solve(ecuaciones,[0,0,1,0,1,1,0,1]),1.).reshape((3,3))
def plano(x,y):
    px,py,k=matriz@[x,y,1]
    return px/k,py/k
# Hipótesis de esfera circular coplanaria. Su centro y sus bordes son aproximados.
H=W*(plano(506,245)[0]-plano(426,245)[0])/(plano(466,209)[1]-plano(466,282)[1])
items=[
('frente',55,304,795,923,'escala candidata del plano'),
('PB_izquierda',210,705,271,785,'contraventana de cuarterones'),
('PB_portal',411,689,548,869,'dos hojas de cuarterones'),
('PB_derecha',675,705,737,785,'contraventana de cuarterones'),
('PB_tramo',410,869,551,920,'envolvente de acceso a cotejar'),
('P1_izquierda',218,508,302,608,'salida al balcón'),
('P1_centro',424,507,508,608,'salida al balcón'),
('P1_derecha',630,509,713,607,'salida al balcón'),
('P1_balcon',54,539,784,613,'barandilla corrida saliente, proyección'),
('P1_losa',52,613,792,633,'voladizo, proyección'),
('P1_cornisa',90,453,774,470,'filete corrido'),
('P2_izquierda',241,356,295,417,'reja'),
('P2_derecha',634,351,687,414,'reja'),
('P2_escudo',378,343,557,452,'grupo central en relieve'),
('P2_alero',86,305,766,330,'cornisa superior'),
('reloj_remate',329,126,610,303,'envolvente aproximada, perfil curvo'),
('reloj_cuerpo',378,177,557,302,'laterales rectos'),
('reloj_esfera',426,209,506,282,'esfera blanca, números romanos'),
('cable',83,449,779,468,'tramo relevante, medir puntos de apoyo'),
('placa',587,710,633,741,'a la derecha del portal'),
('placa2',328,752,372,787,'a la izquierda del portal'),
('bajante_derecha',766,305,790,905,'borde, perspectiva no rectificada por sección')]
with (raiz/'Castillo.csv').open('w',encoding='utf-8',newline='') as f:
    writer=csv.writer(f,delimiter=';')
    writer.writerow(['id','px_izq','px_arriba','px_der','px_abajo','u0','u1','v0','v1','d0_m_est','d1_m_est','z0_m_est','z1_m_est','observacion','estado'])
    for item,x,y,x1,y1,obs in items:
        u0=plano(x,(y+y1)/2)[0]
        u1=plano(x1,(y+y1)/2)[0]
        v0=plano((x+x1)/2,y1)[1]
        v1=plano((x+x1)/2,y)[1]
        if item=='frente': u0,u1,v0,v1=0,1,0,1
        writer.writerow([item,x,y,x1,y1,*[round(d,4) for d in (u0,u1,v0,v1)],*[round(d,3) for d in (u0*W,u1*W,v0*H,v1*H)],obs,'fotointerpretación 2025, sin medir'])
print('ancho y alto estimados en m',W,H)
