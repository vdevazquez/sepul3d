"""Conjunto de cubiertas de fondo, sin cambiar el resto de la ciudad. Ejecutar desde Blender."""
from pathlib import Path
import sys
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base.parents[2]/'Geometria')]
sys.dont_write_bytecode=True
import taller
from taller import *
activa=os.environ.get('NOMBRE_FONDO')=='Fondo_ensayo'
nombre='Fondo_ensayo' if activa else 'Cubiertas'
taller.root=base.parents[1] if activa else base
s,c,l=setup('San Gil y Sancho García · cubiertas de fondo')
M=Model(nombre,(10,-109,56),'DGC 40227, 12 partes propias de la maqueta recibida. Cubiertas ajustadas con retornos LiDAR de septiembre de 2025, IGN e ITACyL, CC BY 4.0 scne.es. Control en Arte/Referencias/Lucernarios/Fondo. Sin huecos inferidos.')
ids=[280,442,444,479,480,487,726,727,732,744,779,781]
propuestas=read(base/'Propuestas.json')
for q in propuestas:
    i=q['id']
    if i not in ids:continue
    # Envolvente exacta en planta. Las dos capas se cierran por separado, sin sustituir fachadas por decorados.
    M.envelope(q,q['z_base_m'],col('d6c8af'),col(q['tono']))
M.mesh['Revoco']=M.mesh.pop('Piedra')
cam=camera(s,l,Vector((37.1613,-25.7067,97.8542)),Vector((38,-99,64)),15)
cam.name='Contexto de las doce piezas'
s.render.resolution_x=1280;s.render.resolution_y=720
write(s,M,dict(origen='EPSG 25830. Blender (E−437250,N−4572050,H−900). GLB (X,Z,−Y).',
   referencia=M.reference,sustituye_visual=ids,sobre_parte=[],colision='Huellas de cada parte DGC intactas. No se incorporan pasos, vuelos ni mobiliario.',
   limite='Estudio de cubiertas y alturas exteriores. Acabados de ensayo. Sin alzados fotográficos, instalaciones ni vanos inventados. Revisar las máscaras laterales de 0744 y los retornos de 0779.'))
