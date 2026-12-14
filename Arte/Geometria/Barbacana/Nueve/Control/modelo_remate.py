"""Estudio del cambio de altura de 0585. La arista de la calle no se mueve."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from taller import *
s,c,l=setup('Barbacana · extremo de 0585')
s.render.resolution_x=1440;s.render.resolution_y=900
Q=read(root/'Techos/control_remate.json')
data=read(root/'Techos/Remate.json')['585']
M=Model('Remate_ensayo',(11.,51.,76.),Q['referencia'])
neutral=col('c3b9ab');offwhite=col('cbbfa9');stone=col('a6937c');tile=col('87694f')
mortar=col('978774');cap=col('b3ac9f')
def vary(c,t=.16):return scale(c,M.r.uniform(1-t,1+t))
for piece in data['panos']:
    wall,top={'alero':(neutral,cap),'bajo':(offwhite,col('917963')),'muro':(col('ab9c89'),cap)}[piece['id']]
    M.envelope(piece,data['base'],wall,top)
A=Vector(Q['origen']);T=Vector(Q['tangente']);N=Vector(Q['interior'])
M.map=lambda p:Vector((*(A+T*p[0]+N*p[1]),p[2]))
B=M.box
u0=Q['salto_ensayado_u'];u1=5.035
a,b,h=Q['bajo']['coeficientes']
c0,c1=Q['paramento']['coeficientes']
Z=lambda u,w:a+b*u+h*w
W=lambda u:c0+c1*u
# Únicamente sobre la primera banda del plano bajo, en el contacto visible.
# El sombreado de las piezas no representa su despiece real.
for i in range(7):
    u=u0+.081+i*.192
    wmax=min(1.09,W(u)-.12)
    for k in range(3):
        w0=-.036+k*wmax/3
        w1=w0+wmax/3+.021
        color=vary(tile,.13)
        M.cyl((u,w0,Z(u,w0)-.018),(u,w1,Z(u,w1)-.018),.057,color,'Teja',8,r2=.046)
# Comienzo de la fábrica del plano retranqueado. El resto de la cara
# conserva material de estudio por falta de vista terrestre suficiente.
for j in range(22):
    z0=79.37+j*.262
    u=u0+.036
    while u<u1-.12:
        v=min(u1,u+M.r.uniform(.33,.56))
        depth=M.r.uniform(.016,.039)
        lo=z0+.006
        hi=z0+M.r.uniform(.239,.257)
        def row(u,v,p):return [(u,W(u)-p,lo),(v,W(v)-p,lo),(v,W(v)-p,hi),(u,W(u)-p,hi)]
        M.prism(row(u,v,depth),row(u,v,-.011),vary(stone,.14))
        u=v+.014
floor2025(s,l,(11,51),9)
camera(s,l,(15.77,52.03,77.57),(11.38,50.88,79.18),16)
info={'origen':'UTM 30N ETRS89 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,
    'sustituye_visual':[585],'sobre_parte':[],'control':'Techos/control_remate.json',
    'tramos':[{'tramo':'F0585-00-005','alcance':'Franja baja próxima al alzado de Barbacana 9. Paño revocado con remate de teja y fábrica retranqueada. Recuento de huecos desconocido.'}],
    'colision':'Huella DGC de una planta sin acceso interior ni mobiliario exento. Vértices y perímetro sin cambios.',
    'limites':'Solo comienzo del tramo bajo contrastado en abril de 2015. La cubierta septentrional y el final del paramento se dejan neutros. La sección de 2025 y el límite entre los tramos deben comprobarse en calle. Juntas y modulación de los elementos ilustrativas.'}
write(s,M,info)
