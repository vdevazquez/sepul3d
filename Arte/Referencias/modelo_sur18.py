"""Portal 18. Frente con esgrafiado de interpretación propia y dos soportes visibles junto al portal 19."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
# Por defecto se genera el frente occidental con la carpintería. Para el cotejo, cada versión se
# exporta a un directorio aparte. La versión anterior queda siempre fuera de la raíz activa.
estudio='--estado-anterior18' not in sys.argv
unica='--tijeras-simples18' in sys.argv
if unica and (not estudio or '--estudio-local18' not in sys.argv):
    raise ValueError('Para el contraste de tijeras indica --estudio-local18 y una ruta de salida separada')
if estudio:
    from Sur18.panel import local,apoyar
opcion='--estudio-local18' if estudio else '--estado-anterior18'
if opcion in sys.argv:
    aqui=Path(sys.argv[sys.argv.index(opcion)+1]).resolve()
    if aqui==Path(__file__).resolve().parent or os.getenv('RENDER'):
        raise ValueError('Para el cotejo del 18 utiliza otra carpeta y las vistas de Sur18')
    aqui.mkdir(exist_ok=True,parents=True)
    taller.root=aqui
s,M,camaras=preparar('Portada con esgrafiado y pórtico','Sur18_ensayo',(82,-48,79),
    'DGC 40227, 0761 y 0762. PNOA LiDAR 13/09/2025. Franja de esgrafiado junto a España 19 en Luis Rogelio HM, Sepulveda - 037, 30/08/2009, CC BY-SA 4.0. Contraste institucional sin fecha comprobada.',
    (82,-48),[('Desde el cruce',(85.766,-34.367),(83.516,-46.311,82.88),23.771),
    ('Bajo la cornisa',(86.083,-39.57),(84.748,-46.85,84.665),30.357),
    ('Enlace con el entramado',(85.814,-33.112),(83.506,-47.225,82.774),27.683)])
pol=contorno(762);F=Frente(M,pol[3],pol[2])
plano=[(-.192665,-.425090,87.809312)]
arena=col('cab592');crudo=col('d7c6a9');tierra=col('a99180')
faldones(M,762,plano,74.758,arena,teja)
W=F.W;d=2.094
U=Frente(M,F.a-d*F.n,F.a+F.t*W-F.n*d)
U.box(.005,W-.016,-.089,d+.013,81.409,87.866,tierra)
U.box(.007,W-.009,-.105,d+.021,81.368,81.661,madera,'Madera')
U.box(.001,W-.013,-.091,.007,81.723,87.543,col('a18578'))
if estudio:
    # La esquina opuesta del 17 se ve desde el vano occidental según el reflejo en el cristal.
    local(F,unica)
    apoyar(s)
    M.reference+=' Bajo occidental provisional según la foto publicada el 17/06/2026 en El Pregonero, artículo 11045. Cotejo en Sur18.'
else:
    F.box(.011,W-.013,-.086,.008,77.118,81.406,col('a98f78'))
# La cubierta avanza hasta los retornos de alero. Los planos quedan referidos al origen local (50,−31).
base=[]
for x,y in [(0,-3.117),(W,-3.117),(W,.099),(0,.099)]:
    z=altura(plano[0],*F((x,y,0)).xy)
    base.append((x,y,z))
M.prism([(x,y,z-.111)for x,y,z in base],base,teja,'Teja',F)
M.prism([(x,max(-2.191,y),87.661)for x,y,z in base],[(x,max(-2.191,y),altura(plano[0],*F((x,max(-2.191,y),0)).xy)-.075)for x,y,z in base],tierra,'Piedra',F)
# Medallones de cal recreadas con retícula de círculos intersecados. Ritmo y anchura aproximados.
# Cada banda de anillo se cierra con su propio reverso. Se excluyen los centros de los huecos.
def anillo(x,z,r):
    n=10
    verts,faces,colors=M.mesh.setdefault('Piedra',([],[],[]))
    start=len(verts)
    for k in range(n):
        a=tau*k/n
        for rho,y in [(r-.008,-.094),(r+.008,-.094),(r+.008,-.085),(r-.008,-.085)]:
            verts.append(U((x+cos(a)*rho,y,z+sin(a)*rho))-M.center)
            colors.append(col('eee0c6'))
    for k in range(n):
        a=start+k*4;b=start+((k+1)%n)*4
        for j in range(4):faces.append([a+j,b+j,b+(j+1)%4,a+(j+1)%4])
for j in range(16):
    z=81.881+j*.352
    for i in range(25):
        x=.211+i*.344+(j%2)*.172
        if x>W-.213 or z>87.367:continue
        if any(abs(x-X)<.391 and abs(z-Z)<.867 for X,Z in [(2.421,82.778),(6.642,82.736),(2.397,85.747),(6.674,85.756)]):continue
        anillo(x,z,.205)
# Dos plantas. Los balcones se alinean con los retornos a z 81,70 y 84,50.
for x,h,w in [(2.421,81.735,.943),(6.642,81.731,1.203),(2.397,84.507,1.041),(6.674,84.507,1.13)]:
    U.vano(x,w,h,h+2.151,'doble',crudo)
    a=x-.781;b=x+.797
    if h<82 and x>4:a,b=4.816,8.483
    U.balcon(a,b,h,.745 if h<82 and x>4 else .504,False,0)
for x0,x1,z0,z1 in [(-.177,-.204,83.944,83.308),(-.204,-.791,83.308,82.739),(-.791,-.791,82.739,82.078)]:
    n=max(1,int((z0-z1)/.037))
    for j in range(n):
        u=j/n;v=(j+1)/n
        a=x0*(1-u)+x1*u;b=x0*(1-v)+x1*v
        h=z0*(1-u)+z1*u;H=z0*(1-v)+z1*v
        M.prism([(x,a,h)for x in [6.102,7.194]]+[(x,a+.022,h)for x in [7.194,6.102]],[(x,b,H+.002)for x in [6.102,7.194]]+[(x,b+.022,H+.002)for x in [7.194,6.102]],scale(col('977b5b'),M.r.uniform(.817,1.171)),'Madera',U)
for z in [84.414,87.381]:
    U.box(.016,W-.019,-1.024,-.014,z-.126,z-.017,madera,'Madera')
    U.box(.023,W-.025,-1.067,-.051,z-.022,z+.072,viga,'Madera')
    for j in range(19):
        x=.241+j*.468
        U.box(x-.059,x+.051,-1.055,-.032,z-.239,z-.102,scale(madera,M.r.uniform(.72,1.079)),'Madera')
for z in [83.792,83.858]:
    U.pipe([(.003,-.17,z+.023),(2.938,-.193,z-.174),(4.213,-.181,z-.249),(W-.056,-.164,z-.011)],.014,forja,'Metal',5)
U.tubo(.212,78.209,87.487)
U.box(.009,W-.016,-.179,.122,81.132,81.422,viga,'Madera')
muebles=[]
for x in [.479,4.528]:
    y=-1.98
    h=F.suelo(x,y)
    F.box(x-.198,x+.198,y-.194,y+.194,h-.194,h+.176,dintel)
    F.cyl((x,y,h+.148),(x,y,80.987),.171,piedra,'Piedra',13,.139)
    F.cyl((x,y,80.946),(x,y,81.086),.144,dintel,'Piedra',13,.207)
    F.box(x-.224,x+.224,y-.222,y+.222,81.047,81.204,piedra)
    muebles.append(F.caja(x,y,.406,.402,81.244-h))
(aqui/'mobiliario_sur18.json').write_text(json.dumps(muebles,indent=2),encoding='utf-8')
terminar(s,M,camaras,{'sustituye_visual':[762],'sobre_parte':[761],'requiere':'Casco_2025.glb',
    'mobiliario':'mobiliario_sur18.json','colision':'Huella DGC, dos soportes y apoyo contiguo en el portal 19. Sin acceso interior.',
    'lados_m':[round(F.W,3)],'planos_z_local_en_50_menos31':plano,
    'limites':('Ensayo del bajo hacia España 19. Posición y dimensiones estimadas. Consultar Sur18/Cotejo.json y Sur18/Cotas.json. Otros vanos inferiores pendientes. ' if estudio else 'Lectura exterior parcial, sin vanos de la planta baja por oclusión. ')+'Esgrafiado de interpretación propia. Confirmar fecha y forma exacta del revestimiento, número y posición de los pilares, aleros, fondo de galería y encuentros con 19.'})
