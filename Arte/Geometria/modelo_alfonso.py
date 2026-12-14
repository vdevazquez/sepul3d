"""Ensayo en Blender de la casa que da al cruce entre la Barbacana y la Puerta."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from paño import *
s,c,l=setup('Alfonso VI · encuentro con Barbacana')
s.render.resolution_x=1440;s.render.resolution_y=900
M=Model('Alfonso_ensayo',(13.39,79.18,75.61),
    'DGC INSPIRE Edificios y Direcciones 40227. Vista exterior de 14/04/2015 y contraste de esquina de la misma fecha, sin imagen incluida. Cubierta según LiDAR de 2025. Sin validación en calle.')
roof=read(root/'Techos/Conexiones.json')['556']
tile=col('985e45');neutral=col('c3b9ab');mortar=col('958772')
M.envelope(roof,roof['base'],neutral,tile)
xy=parts[556][1][0]
f=Paño(M,[xy[1],xy[0],xy[6]])
W=f.w;B=M.box
wall=col('c2b59b');stone=col('b99e78');dark=col('4a3527');steel=col('75766f')
blind=col('504028')
def vary(c,k=.15):return scale(c,M.r.uniform(1-k,1+k))
f.bands(0,W,-.019,.035,74.77,84.035,mortar)
# Patrón gráfico de mampuestos, sin atribuir formas ni dimensiones individuales.
h=74.794;course=0
def joint(u,H,k):
    return min(84.02,H+.038*sin(5.3*u+2.7*k)+.017*cos(9.4*u+1.191*k)+.009*sin(18.9*u+.91*k))
while h<83.956:
    hh=min(84.02,h+M.r.uniform(.178,.26))
    if hh>83.926:hh=84.02
    if hh-h<.102:break
    for a,b in zip(f.u,f.u[1:]):
        x=a
        while b-x>.045:
            X=min(b,x+M.r.uniform(.168,.461))
            dx=(X-x)*M.r.uniform(.112,.293)
            z=joint(x,h,course);Z=joint(X,h,course)
            top=joint(x,hh,course+1)
            end=joint(X,hh,course+1)
            dz=min(top-z,end-Z)*M.r.uniform(.124,.253)
            poly=[(x+.005,z+dz),(x+dx,z+.005),(X-.006,Z+.007),(X-.007,end-dz),(X-dx,end-.005),(x+.009,top-.004)]
            M.plate(poly,.029,M.r.uniform(.042,.065),vary(wall,.152))
            x=X
    h=hh;course+=1
# Cadenas verticales y recercados en piedra de color más cálido.
for side in [0,1]:
    for j in range(25):
        d=.295+.057*(j%3==0)
        z=74.914+j*.372
        B(W-d if side else 0,W if side else d,.029,.081,z,z+.364,vary(stone,.087))
f.bands(0,W,.019,.312,83.982,84.061,scale(stone,.89))
f.bands(0,W,.234,.363,84.05,84.112,dark,'Madera')
M.pipe([(u,.368,84.10+.005*u)for u in f.u],.062,steel,res=9)
# Ritmo 3 / 3 / 3. La zona de la puerta izquierda queda parcialmente oculta.
for u,z,top,w,op,closed in [
    (2.31,75.48,77.97,1.356,'madera',0),(5.62,76.66,78.,.838,'reja',0),
    (8.80,75.29,77.985,1.336,'reja',0),
    (2.35,79.64,80.58,.702,'ventana',.054),
    (5.62,78.51,80.51,.919,'balcon',.064),(8.80,78.51,80.52,.902,'balcon',.067),
    (2.36,82.64,83.485,.714,'ventana',.094),
    (5.62,81.56,83.434,.89,'balcon',.042),(8.80,81.56,83.45,.906,'balcon',.061)]:
    x,X=u-w/2,u+w/2
    f.entry(x,X,z,top,vary(stone,.06),dark,.198,(vary(blind,.087),closed) if closed else None,op=='madera')
    if op=='reja' and z<76.:
        from Portales.Corral.apoyo import reja_al_pie
        reja_al_pie(f,x,X,z,top,stone,col('373335'))
    elif op=='reja':
        f.grate(x,X,z,top,.157,7)
# Dos observaciones del número exterior, 2015 y 2024. Altura y tamaño provisionales.
# La caja ocupa únicamente el plano del dintel y carece de colisión.
B(2.238,2.382,.111,.125,77.995,78.143,col('fff5e0'))
B(2.301,2.319,.124,.130,78.030,78.108,col('101340'))
for a,b,h,d in [(4.61,6.65,78.51,.525),(7.81,9.86,78.51,.52),(4.59,9.79,81.56,.535)]:
    f.slab(a,b,h,d,'losa',steel,1)
    f.bands(a,b,.055,d-.021,h-.179,h-.121,scale(stone,.83))
# Bajantes, canalón y redes visibles en la referencia. Tramos de red interrumpidos en la esquina.
for x in [.514,W-.342]:f.drain(x,75.19,84.16,.393)
f.wire(81.328,.034,.15)
M.pipe([(0,.165,79.16),(.914,.165,79.16),(1.428,.165,79.17),(1.47,.165,78.71),(1.76,.165,78.71)],.023,col('38332e'))
B(1.64,1.84,.045,.221,78.614,78.96,col('898581'),'Metal')
M.pipe([(1.73,.168,78.68),(1.75,.168,78.187)],.018,col('37312f'))
f.lamp(W-.127,79.932)
from Portales.Corral.rasante import base
grid=read(root.parent/'Nube/suelo2025.json')
pie556=read(root/'Portales/Corral/Pie0556.json')
ob=base(l,grid,[pie556],(109,185,293,369),nombre='LiDAR 2025 · ensayo junto al portal 0556',tinte=(.315,.338,.365,1.))
s['créditos_LiDAR']=read(root/'Techos/singulares.json')['credito']
bpy.context.view_layer.update()
hit,pt,_,_=ob.ray_cast(Vector((8.21,71.69,180)),Vector((0,0,-1)),distance=220)
assert hit
camera(s,l,(8.21,71.69,pt.z+1.65),(13.3,79.21,79.64),19.6)
info={'origen':'UTM 30N ETRS89 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,
    'sustituye_visual':[556],'sobre_parte':[],'colision':'Huella DGC. Sin acceso interior verificado.',
    'tramos':[{'tramo':'F0556-00-006','alcance':'Puerta de madera con número 1 y dos cierres de reja. Dos plantas altas con dos balconeras y una ventana a la izquierda. Balcón superior compartido, bajantes, cableado y farol.'},
              {'tramo':'F0556-00-000','alcance':'Extremo corto del mismo frente, cadena, bajante y encuentro de cornisa.'}],
    'cubierta':'Techos/control_conexiones.json','frente_quebrado_m':round(W,4),'huecos_en_ensayo':9,
    'limites':'Lectura exterior de 2015. El pie del portal izquierdo queda oculto. El uso del hueco derecho queda por verificar. La placa se aprecia también en 2024, sin medición del tamaño. Se omiten objetos provisionales, coches y aceras sin medida. El dibujo de la piedra y los herrajes es ilustrativo. Las dimensiones de los huecos, vuelos, testeros y encuentros quedan por contrastar.'}
info.update(variante_reja='B',apoyo_reja='Portales/Corral/Reja.json',
        placa=dict(u_m=2.31,z_m=78.069,d_m=.125,numero=1,observaciones='Portales/Corral/LEEME.md'),
        suelo_aislado='Portales/Corral/Pie0556.json')
bpy.context.preferences.filepaths.save_version=0
sys.path.insert(0,str(root.parent/'Referencias'/'Alfonso'))
from hastial import finalizar
finalizar(s,M,info)
