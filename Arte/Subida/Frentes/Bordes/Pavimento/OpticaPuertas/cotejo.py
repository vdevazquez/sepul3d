"""Reproyección de los dos ensayos desde sus cámaras. Coordenadas sobre ancho 960."""
from optica import Camara,CAM,np,json,ROOT
from observaciones import PUNTOS_O
from propuesta import data,q
import sys
def proyectar(a,n,coord):
    r=a['camaras'][str(n)]
    c=Camara(np.r_[r['centro_sez'],r['angulos']],[r['f'],r['k']],n)
    px=c.proyectar(np.array(coord))
    c.k=0.
    return px,c.proyectar(np.array(coord))
def control():
    a=data('Ajustes.json');g=data('Geometria.json');v=data('Lectura.json')
    O=g['poniente'];centro=O['s_centro'];r=O['radio'];z=O['z_apoyo'];h=O['z_arranque_arco']
    sal={'criterio':'Las observaciones están normalizadas a 960 px. La columna óptica aplica la corrección radial estimada. La columna Blender usa cámara pinhole sin deformar las fotografías. Se conserva la planta de la pared de 0396.',
        'poniente':{},'levante':{}}
    for j in [17,19]:
        m={}
        for caso,c,w,bajo,alto in [('original',0.,.862,110.265,110+3.08+(3.08-.28)*.509/4.171),('prueba',centro,r,z,h)]:
            r0=[]
            for s,lado in [(c-w,'N'),(c+w,'S')]:
                for z0,tipo in [(bajo,'umbral'),(alto,'arco')]:
                    n=lado+' '+tipo
                    p,q0=proyectar(a['O']['comun'],j,[s,0,z0]);obj=np.array(PUNTOS_O[n][j])
                    r0.append(dict(id=n,objetivo=q(obj),optica=q(p),blender=q(q0),distancia_optica_px=q(np.linalg.norm(p-obj)),distancia_blender_px=q(np.linalg.norm(q0-obj))))
            m[caso]=dict(muestras=r0,media_optica=q(np.mean([r['distancia_optica_px']for r in r0])),media_blender=q(np.mean([r['distancia_blender_px']for r in r0])))
        sal['poniente'][j]=m
    for j in [25,28,41]:
        f=[]
        for t in g['levante']['frentes']:
            s,e,z=(.95 if j==28 else .5),t['e'],t['z_alto']
            p,pp=proyectar(a['E']['comun'],j,[s,e,z])
            l=v[str(j)]['lineas'][str(t['id'])]
            yy=lambda x:l['ordenada_x240']+l['pendiente']*(x-240)
            f.append(dict(id=t["id"],s_control=s,optica=q(p),blender=q(pp),distancia_vertical_optica=q(p[1]-yy(p[0])),distancia_vertical_blender=q(pp[1]-yy(pp[0])),fuera_lectura=not bool(l['x'][0]<=p[0]<=l['x'][1])))
        sal['levante'][j]=dict(bordes=f,mediana_optica_px=q(np.median([w['distancia_vertical_optica']for w in f])),mediana_blender_px=q(np.median([w['distancia_vertical_blender']for w in f])))
    return sal
if __name__=='__main__':
    r=control()
    print({j:[k['media_blender']for k in v.values()]for j,v in r['poniente'].items()})
    print({j:[k['mediana_optica_px'],k['mediana_blender_px'],sum(q['fuera_lectura']for q in k['bordes'])]for j,k in r['levante'].items()})
    if '--guardar'in sys.argv:(ROOT/'Cotejo.json').write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n')
