"""Límite alto de ensayo. Se dejan totalmente vacíos los tramos sin evidencia."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]))
import taller
from taller import *
taller.root=P
d=read(P/'Medidas.json')['F0548_00_000']
s,c,l=setup('Ensayo de testera · borde alto de 0548')
M=Model('Terraza_T2',(19.5,-56.55,81.55),'Hipótesis de lectura, fuera de juego. Tramo exterior de la parte 0548 sobre Casco. Solo la cota superior tiene control de LiDAR. Se conserva alineación DGC.')
A,B=map(Vector,d['extremos']);T=(B-A).normalized();N=Vector([T.y,-T.x]);L=(B-A).length
def cota(t):return d['cota_ensayo'][0]+t/L*(d['cota_ensayo'][1]-d['cota_ensayo'][0])
def lleva(u,z):
    q=A+u*T+.091*N
    return (*q,z)
# Sección neutra de lectura. Sólo un travesaño en la banda medida y dos soportes
# esquemáticos en los extremos. No se presupone el tipo de relleno ni se cierra el sur.
tono=col('8f8072')
M.cyl(lleva(0,cota(0)-.043),lleva(L,cota(L)-.043),.043,tono,'Piedra',8)
for q in (.04,L-.04):M.cyl(lleva(q,81.34),lleva(q,cota(q)-.038),.035,tono,'Piedra',8)
camera(s,l,(13.85,-53.87,82.9),(19.5,-56.5,81.86),50)
write(s,M,dict(uso='solo comparación · no activo',sustituye_visual=[],sobre_parte=[548],restitucion='Travesaño de 86 mm por el borde occidental de la terraza. Dos soportes en extremos para dibujar la referencia. Sección y postes ilustrativos, sin atribución de material.',
 restricciones='Sin identificación de barandilla, peto u otro cerramiento. No modifica Casco, la colisión, el suelo ni el cuerpo 0549. Sin dato de mobiliario actual.',
 evidencia='Medidas.json · ecos de cubierta LiDAR de 13/09/2025. Se mantiene la huella DGC de la parte 0548.'))
