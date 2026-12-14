"""Hipótesis separada. No modifica suelo ni colisiones de producción."""
from pathlib import Path
import sys
aqui=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(aqui.parent))
sys.path.insert(0,str(aqui))
from taller_plaza import setup,floor2025,Model,col,scale,Vector,camera,bpy,json,cos,sin,pi,sqrt,taller
import perfil_pretil as P
taller.root=aqui
s,c,l=setup('Peto entre Trigo 8 y 9 · alternativa fuera de ruta')
floor2025(s,l,(42,-36),7)
s.render.resolution_x=1024;s.render.resolution_y=720
fuente='Hipótesis provisional a partir de PNOA 13/09/2025, DGC 40227, contraste visual PECH 2016 y lectura de fachada DGC de 2015. Sin texturas de terceros. Ver LEEME.md.'
M=Model('Pretil_Trigo8',(42,-36,77),fuente)
canto=col('bdaa91');piedra=col('bba181');base=col('ac957a')
# Por defecto, dos mitades cuya primera sección sigue cada lado de la esquina DGC.
def construir(a,b,perfiles,material):
    def seccion(u):
        def vertice(v,q):
            x=u if u is not None else P.inicio(v)
            return (*P.xy(x,v),P.h(x)+q if q is not None else 75.14)
        return [vertice(w,z)for w,z in perfiles]
    M.prism(seccion(a),seccion(b),material,'Piedra',Vector)
w0=P.quiebro()
for i,j in [(-.261,w0),(w0,.261)]:
    construir(None,P.L-.021,[(i,None),(j,None),(j,-.29),(i,-.29)],base)
    construir(None,P.L-.019,[(i,-.51),(j,-.51),(j,-.358),(i,-.358)],piedra)
# Sección semicircular con punto intermedio en la arista de contacto.
for u,U in [(None,.634),(.634,1.306),(1.306,1.978),(1.978,P.L)]:
    tono=scale(canto,M.r.uniform(.911,1.037))
    for a,b in [(-P.R,w0),(w0,P.R)]:
        arcos=sorted([a,b]+[P.R*sin(-pi*.5+pi*j/20)for j in range(1,20)if a<P.R*sin(-pi*.5+pi*j/20)<b])
        perfil=[(a,-.373),(b,-.373)]+[(v,sqrt(max(0,P.R**2-v**2))-P.R)for v in arcos[::-1]]
        construir(u,U,perfil,tono)
M.finish(c)
metadatos=dict(referencia=fuente,uso='Comparación. Excluir de la escena, cruza el eje secundario 292739242. No es obstáculo jugable.',
    malla=M.export(),perimetro_estimado_xy_m=P.huella().round(5).tolist(),altura_superior_local_m=[round(P.h(P.inicio(0)),5),round(P.h(P.L),5)])
(aqui/'Pretil_Trigo8.json').write_text(json.dumps(metadatos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
cam=camera(s,l,(40.866,-39.174,78.429),(42.273,-35.829,77.753),24);cam.name='Desde el acceso del número 9'
cam=camera(s,l,(43.282,-32.689,79.48),(42.441,-35.525,78.039),22);cam.name='Desde la entrada al 8'
s.camera=cam
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(aqui/'Pretil_Trigo8.blend'),compress=True)
