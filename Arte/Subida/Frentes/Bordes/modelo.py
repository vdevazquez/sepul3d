"""Blender, v4.3.2. Dos hipótesis exteriores independientes, sin tocar las huellas de la simulación."""
from pathlib import Path
import math,sys,os,json
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parents[2]/'Geometria'))
sys.path.insert(0,str(aqui))
import taller
from fabrica import nucleo,relieve
from taller import *
taller.root=aqui
data=read(aqui/'Formas.json');d=read(aqui/'Contraste.json')
z0=read(aqui.parents[2]/'Nube'/'suelo2025.json')
def zsuelo(p):
    u=(152.5-p[1])*2;v=(152.5+p[0])*2;i=int(u);j=int(v);u-=i;v-=j
    if u+v<=1:return (1-u-v)*z0[i][j]+u*z0[i+1][j]+v*z0[i][j+1]
    return (u+v-1)*z0[i+1][j+1]+(1-u)*z0[i][j+1]+(1-v)*z0[i+1][j]
def P(q,h):return Vector((q[0],q[1],h))
def triangular(m):
    # Dejar las superficies regladas sin caras alabeadas antes de construir las UV en metros.
    from mathutils.geometry import tessellate_polygon
    for name,(v,f,c)in m.mesh.items():
        out=[]
        for face in f:
            if len(face)==3:out.append(face);continue
            if len(face)==4:
                out.extend([[face[0],face[1],face[2]],[face[0],face[2],face[3]]])
                continue
            for tri in tessellate_polygon([[v[j]for j in face]]):out.append([face[j]for j in tri])
        m.mesh[name]=(v,out,c)
def pieza(nombre,centro,atribucion):
    s,c,luces=setup(nombre)
    s.render.resolution_x=1440;s.render.resolution_y=810
    s.render.threads=int(os.getenv('HILOS','2'))
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    M=Model(nombre+'_estudio',centro,atribucion)
    f=data[nombre];curva=nombre=='Cierre'
    r=f['ancho']/2;pos=list(map(Vector,f['posiciones']));N=list(map(Vector,f['direcciones']));L=f['abscisa']
    nucleo(M,f,r,pos,N,L,curva)
    if curva:relieve(M,f,r,pos,N,L,zsuelo)
    for i,tag in enumerate(f['tramos']):
        largo=L[i+1]-L[i]
        def p(u,v,h):
            q=pos[i].lerp(pos[i+1],u)+N[i].lerp(N[i+1],u)*v
            return P(q,h)
        def h(u):return f['alto'][i]*(1-u)+f['alto'][i+1]*u
        def b(u):return f['base'][i]*(1-u)+f['base'][i+1]*u
        rd=r+.013
        # Mantener el remate inferior y el del giro separados por un empalme a testa.
        if curva and tag not in ['G','encuentro','testero']:
            seccion=[(-rd,-.099),(-rd,-.075),(-rd+.014,-.047),(-rd+.057,-.021),(-.084,-.006),(0,0),(.084,-.006),(rd-.057,-.021),(rd-.014,-.047),(rd,-.075),(rd,-.099)]
        else:
            seccion=[(-rd,-.099),(-rd,-.012),(-rd+.012,0),(rd-.012,0),(rd,-.012),(rd,-.099)]
        n=max(1,int(round(largo/.445)))
        for j in range(n):
            gap=.0022/largo
            def corona(u):return [p(u,y,h(u)+dz)for y,dz in seccion]
            M.prism(corona(j/n+gap),corona((j+1)/n-gap),scale(col('c5b391' if curva else'cfc3aa'),M.r.uniform(.856,1.076)),'Piedra',Vector)
    triangular(M)
    if curva:
        camaras=[('Giro',(-11.82,21.10),(-18.69,23.12,97.68)),('Subida',(-22.8,29.52),(-30.,26.42,100.86)),('Descenso',(-42.943,32.037),(-29.37,25.79,102.38))]
        sobre=[506,507];sust=[]
        limites='El alzado de prueba incorpora el testero de cota mediana 101,827 m sin afirmar el material. El trazado sigue la tendencia de las secciones de retorno y el linde CP. Se mantiene una hipótesis continua entre ellas. Sin fuente, accesos, relleno, copa ni peldaños. El grado de certeza disminuye en las bandas O3, L2 y G.'
    else:
        camaras=[('Inicio',(15.783,4.444),(6.1,4.29,90.88)),('Recodo',(6.17,8.65),(4.5,4.92,91.55)),('Bajada',(-3.88,14.7),(1.44,6.,92.5))]
        sobre=[];sust=[514,515]
        limites='Perfil parcial de las tres bandas elevadas. Suelo medido en ambas huellas, cierre sur junto a 0512, extensión O hasta los retornos altos. El acabado es neutro y provisional. Sin interpretación de interiores, accesos, ventanas ni puertas. No abrir el paso de 0515.'
    floor2025(s,luces,tuple(round(q)for q in centro[:2]),22)
    for (n,eye,objetivo) in camaras:
        cam=camera(s,luces,P(eye,zsuelo(eye)+1.65),objetivo,20.15);cam.name=nombre+'_'+n
    info=dict(proyecto='Subida El Salvador · estudio exterior sin activar',sustituye_visual=sust,sobre_parte=sobre,mobiliario='prismas_'+nombre.lower()+'.json',geometria='Formas.json',medicion='Contraste.json',escala_m=1.,altura_camara_m=1.65,limites=limites,creditos=d['credito'])
    os.environ.pop('RENDER',None);write(s,M,info)
if __name__=='__main__':
    pieza('Cierre',(-27.46,26.58,98.84),'Catastro CP 40227 y LiDAR-PNOA-cob3 2025. Datos visibles en exteriores de Subida 3 y 8, PECH catálogo p. 194 y galería municipal de Sepúlveda. Estudio sin fotografías ni texturas externas.')
    pieza('Patio',(3.7,3.8,89.32),'Catastro BU y CP 40227, LiDAR PNOA de 13 de septiembre de 2025. Sin vista alzada suficiente. Estudio de tres secciones de la nube.')
