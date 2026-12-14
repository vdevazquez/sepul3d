"""Borde elevado de la terraza junto a 0815 y 0817. Solo presentación de ensayo."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from taller import *
s,c,l=setup('Barbacana · plataforma lateral')
s.render.resolution_x=1440;s.render.resolution_y=900
Q=read(root/'Techos/control_terraza.json')
M=Model('Terraza_ensayo',(50.,4.,78.),Q['referencia'])
limestone=col('ad9980');stone=col('988972');iron=col('373638')
slab=col('bba78f');mortar=col('877966')
def vary(color,factor=.12):return scale(color,M.r.uniform(1-factor,1+factor))
def at(x,y,h):return (x,y,h)
# El corte se divide en porciones convexas para no cerrar la esquina entrante.
for i,ring in enumerate(Q['panos_cerrados']):
    M.prism([at(*p,76.8)for p in ring],[at(*p,78.902)for p in ring],mortar)
    M.prism([at(*p,78.902)for p in ring],[at(*p,78.960)for p in ring],slab)
B=M.box
def set_frame(a,b):
    T=(b-a).normalized();N=Vector((-T.y,T.x))
    M.map=lambda v:Vector((*(a+v[0]*T+v[1]*N),v[2]))
    return (b-a).length
# Murete y pasamanos de la toma histórica. Los apoyos se ajustan a los
# quiebros de la banda propuesta. La modulación de juntas queda por medir.
border=[Vector(p)for p in Q['recorrido_murete']]
for i,(a,b) in enumerate(zip(border,border[1:])):
    L=set_frame(a,b)
    B(.0,L,.0,.213,77.04,79.18,stone)
    # Piezas de cara de módulo irregular.
    for j in range(8):
        u=.007;z=77.059+j*.265
        while u<L-.018:
            v=min(L-.005,u+M.r.uniform(.325,.666))
            if v-u<.023:break
            B(u,v,.001-M.r.uniform(.009,.015),.013,z,z+.253,vary(stone,.16))
            u=v+.011
    B(.012,L-.012,-.014,.235,79.138,79.205,vary(limestone,.058))
    if i==0:continue
    for z in [79.253,79.719]:
        M.cyl((0,.109,z),(L,.109,z),.020,iron,res=7)
    for t in (0,1):
        a,b=(79.279,79.69) if t else (79.69,79.279)
        M.cyl((.05,.088+t*.032,a),(L-.05,.088+t*.032,b),.014,iron,res=6)
    if i==1:
        B(-.031,.15,.014,.193,79.127,79.774,limestone)
        B(-.047,.17,.002,.212,79.745,79.809,slab)
    if i in (2,4):
        t=L-.07 if i==4 else L-.032
        B(t-.076,t+.076,.022,.196,79.112,79.776,limestone)
        B(t-.095,t+.095,.002,.212,79.748,79.809,slab)
# Tramo de retorno con ecos de cota decreciente. No se prolonga la reja.
M.map=lambda v:Vector(v)
ring=Q['contorno_borde_bajo']
def curb_z(y):return 78.856+.045*(y-.53)
M.prism([at(x,y,77.728)for x,y in ring],[at(x,y,curb_z(y)-.095)for x,y in ring],stone)
M.prism([at(x,y,curb_z(y)-.095)for x,y in ring],[at(x,y,curb_z(y))for x,y in ring],limestone)
floor2025(s,l,(50,4),9)
camera(s,l,(45.99,9.43,79.01),(50.21,4.52,78.93),31)
info={'origen':'UTM 30N ETRS89 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,
    'sustituye_visual':[],'sobre_parte':[815,817],'mobiliario':'mobiliario_terraza.json',
    'control':'Techos/control_terraza.json','colision':'Dos contornos convexos del sector elevado y una franja baja diferenciada. La altura local de cierre se conserva sobre el recorte Pie0817 en la escena de ensayo.',
    'limites':'Terraza elevada de Barbacana 2. Reconstrucción provisional del frente y del apoyo de la lona de 0815. Altura y modulación de la piedra y la reja sin medir. La transición al sur de 0817 y los accesos quedan pendientes. Sin mesa, silla, inscripción ni local privado reproducido.'}
write(s,M,info)
