"""Dos estudios alternativos para la parte visible del enlace OSM 292662910.
Se guardan por separado y quedan fuera de los lotes de juego. El pasamanos es indicativo.
RENDER=1 MUESTRAS=8 blender -b --factory-startup --python-exit-code 1 --python modelo_escalera.py
"""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
from taller import *
taller.root=aqui
info=read(aqui/'control_escalera.json');tr=info['banda_inferior']
A=Vector(info['fachada']['origen']);u=Vector(info['fachada']['direccion_s']);v=Vector(info['fachada']['direccion_e'])
eta=info['orientacion']['factor']
def trans(p):
    d,e,z=p
    t=A+(d-eta*e)*u+e*v
    return Vector((t.x,t.y,z))
def make(version):
    op=tr['alternativa_'+version.lower()]
    t=[.7,*op['bordes_intermedios_m'],2.70];h=op['cotas_locales_m']
    def level(d):return h[sum(j<=d for j in t[1:-1])]
    s,c,light=setup('Peldaños de enlace junto a Trigo 3 · estudio '+version)
    s.render.resolution_x=1140;s.render.resolution_y=904
    s['aviso']='Alternativa de apoyo parcial. No valida aristas, línea de pasamanos ni el número total.'
    model=Model('Escalera_'+version+'_estudio',(-3.65,-29.58,79),'Enlace desde Los Fueros al Conde junto a Trigo 3, OSM 292662910. Tres tabicas de lectura visual en ventana inferior, posición incierta. Esta muestra se excluye expresamente del escenario. Datos IGN PNOA LiDAR 2025 y DGC 40227. Véase control_escalera.json.')
    model.map=trans
    stone=col('c6c1af');hierro=col('364343');remate=col('394445');junta=col('928d83')
    # Cuerpo de cada grada. Los lados del recorte son planos de sección.
    for i,(lo,hi) in enumerate(zip(t,t[1:])):
        model.box(lo,hi,.03,2.34,78.427,h[i]-.061,scale(stone,.91))
        model.box(lo,hi,.03,2.34,h[i]-.062,h[i]-.055,junta)
        model.box(lo,hi,.03,2.34,h[i]-.055,h[i],scale(stone,[1.02,.96,1.015,.985][i]))
    # Un pasamanos de tubo con retorno y dos montantes se identifica en la vista inferior.
    # Todas sus cotas de detalle son exclusivamente de exhibición.
    def eje(x,z=0):return (x,1.41,79.48+(x-.70)*.465+z)
    upper=[eje(.817),eje(2.045),eje(2.129,-.018),eje(2.219,-.063),eje(2.465,-.178),eje(2.635,-.203)]
    lower=[(x,y,z-.117) for x,y,z in upper[:4]]
    model.pipe(upper,.023,remate,res=12)
    model.pipe(lower,.019,hierro,res=12)
    def returnpoint(a):
        return (.817-.063*sin(a),1.41,upper[0][2]-.0585+.0585*cos(a))
    model.pipe([returnpoint(j*pi/10) for j in range(11)],.021,remate,res=10)
    for x in [.853,2.112]:
        y=1.41;z=level(x)
        model.box(x-.046,x+.046,y-.084,y+.084,z,z+.016,hierro,'Metal')
        model.cyl((x,y,z+.016),eje(x,-.007),.026,remate,res=12)
        for side in (-1,1):
            model.cyl((x,y+.058*side,z+.016),(x,y+.058*side,z+.023),.012,remate,res=6)
    model.map=Vector
    # Cámara de inspección de la pieza aislada, ajena a una posición de jugador.
    cam=camera(s,light,trans((-1.51,3.54,80.572)),trans((1.70,1.17,79.191)),32)
    cam.name='Estudio '+version+' · corte parcial'
    meta=dict(proyecto='Enlace junto a Trigo 3 · alternativa '+version,fuera_del_juego=True,excluir_de_navegacion=True,escala_m=1.,coordenadas='X + 437250, Y + 4572050, Z + 900 m. EPSG:25830.',control='control_escalera.json',datos=op,pasamanos='Sección, posición, altura y anclaje ilustrativos. No hay un plano medido del pasamanos.',estado='Variación de las juntas hasta 0,36 m al retirar un eco. La muestra contiene tres cambios reconocibles y dos límites de corte artificiales. No declara un total de peldaños.',creditos=info['credito'])
    write(s,model,meta)
(aqui/'Capturas').mkdir(exist_ok=True)
for variante in ['A','B']:make(variante)
