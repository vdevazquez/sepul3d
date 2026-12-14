"""Extremos inferiores de la reja en la escena 03. Solo inspección del montaje."""
from pathlib import Path
import json,sys,hashlib
import bpy,numpy as np
from mathutils import Vector
aqui=Path(__file__).resolve().parent
G=aqui.parents[1]
S=G.parent/'Subida'/'Poniente'
sys.dont_write_bytecode=True
sys.path.insert(0,str(G))
from variantes import fuente,sha
from leer_glb import primitivas
def leer(p):return json.loads(p.read_text(encoding='utf8'))
ruta=fuente('Salvador').with_suffix('.glb')
escena=next(s for s in bpy.data.scenes if s.name.startswith('03 ·'))
bpy.context.window.scene=escena;bpy.context.view_layer.update()
hierro=next(o for o in escena.objects if o.name.endswith('Salvador_ensayo · Hierro de poniente'))
suelo=next(o for o in escena.objects if o.name.startswith('Rasante de ensayo'))
ref=leer(S/'Conjunto_poniente.json')['metal']['perfiles']
c=leer(G/'Opticas.json')['C96']
control=next(o for o in leer(G/'control_montaje.json')['composiciones'] if o['camara'].startswith('C96 ·'))
assert control['primer_impacto']==hierro.name
def foto(p):
    d=np.array(p)-c['xyz']
    X,Y,Z=np.cross(c['frente'],c['arriba']),c['arriba'],c['frente']
    return np.asarray(c['centro_px'])+np.asarray([d@X,-d@Y])*c['focal_px']/(d@Z)
def muestra(p):
    x,y,z=p
    bien,g,_,_=suelo.ray_cast(Vector((x,y,158)),Vector((0,0,-1)),distance=180)
    assert bien
    return float(g.z-z),float(np.linalg.norm(foto(g)-foto(p)))
v=np.unique(np.asarray([tuple(hierro.matrix_world@q.co)for q in hierro.data.vertices]),axis=0)
ext=next(np.unique(x,axis=0)for n,x,*otros in primitivas(ruta)if 'Poniente' in n)
# Misma topología exportada, con coordenadas Blender en float32.
v=np.unique(v.astype('f4'),axis=0);ext=np.unique(ext.astype('f4'),axis=0)
assert np.array_equal(v,ext)
P=ext[ext[:,2]==ext[:,2].min()].astype(float)
P=P[np.argsort(P[:,1])]
grupos=np.split(P,1+np.where(np.diff(P[:,1])>.05)[0])
assert len(grupos)==len(ref)==13
seccion=[]
for grupo in grupos:
    centro=grupo.mean(0)
    dist,pix=muestra(centro)
    bordes=[muestra(p)for p in grupo]
    seccion.append(dict(centro=centro.tolist(),vertices=len(grupo),suelo_menos_extremo_m=dist,
        intervalo_en_perimetro_m=np.asarray([min(bordes)[0],max(bordes)[0]]).tolist(),
        separacion_aparente_px=pix))
proy=np.array([r['suelo_menos_extremo_m'] for r in seccion])
base=np.array([r['suelo_menos_metal']for r in ref])
d=min(np.max(np.abs(base-v))for v in (proy,proy[::-1]))
assert d<.00004
assert min(proy)<0<max(proy)
salida=dict(escena=escena.name,objeto=hierro.name,archivo=ruta.relative_to(G.parent).as_posix(),
    glb=sha(ruta),terreno=sha(G/'control_terreno.json'),opticas=sha(G/'Opticas.json'),
    otros_perfiles=sha(S/'Conjunto_poniente.json'),verificacion_vertices_glb_y_blender=True,
    perfiles_sur_a_norte=seccion,max_desfase_entre_lecturas_m=d,hundimiento_maximo_centro_m=float(max(proy)),
    holgura_maxima_centro_m=float(-min(proy)),holgura_maxima_proyectada_c96_px=max(r['separacion_aparente_px']for r in seccion if r['suelo_menos_extremo_m']<0),
    alcance='La cota constante responde a una lectura de 13 barrotes de ensayo. No implica recuento certificado ni documentación de anclajes o umbral. La presentación no abre la galería al tránsito.')
(aqui/'Poniente.json').write_text(json.dumps(salida,ensure_ascii=False,indent=1)+'\n')
print({k:v for k,v in salida.items()if k!='perfiles_sur_a_norte'})
