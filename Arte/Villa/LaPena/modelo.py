"""Blender 4.3.2. Santuario de la Peña, seis partes en su posición ENU.
Generar Cubiertas, Camaras y Muros con los scripts de esta carpeta.
"""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from campanario import *
techos()
torre()
from galeria import galeria
galeria()
from portal import entrada
entrada()
from cabecera import cabecera,escalinata
cabecera()
escalinata()
pavimentos()
from paseo import mobiliario
mobiliario()
estaciones={k:camara_ajustada(s,l,q,k)for k,q in fotos.items()if k!='Frontal'}
camera(s,l,en((4,-36,84)),en((11,8,85)),33)
s.render.resolution_x=1440;s.render.resolution_y=904;s.render.threads=2
info=dict(sustituye_visual=F['ids'],sobre_parte=[],origen=F['origen_local_m'],
   estado='Estudio de los alzados del santuario. Sin comprobación in situ.',limites='Las cotas de cubierta se han ajustado al vuelo de 2025. Huecos, herrajes, espesor, talla y color están interpretados. No se ha reconstruido la iglesia interior. Continúan pendientes los anexos, los paramentos no observados y los accesos.',
   referencia=ref,control='LaPena/Cubiertas.json',mobiliario='LaPena/Obstaculos.json',
   aproximados=['F0429-00-000','F0429-00-024','F0429-00-025','F0429-00-026','F0430-00-002','F0430-00-003','F0430-00-004','F0433-00-008','F0433-00-009','F0433-00-010','F0433-00-011'])
suelo_estudio(s,aqui/'Barrio.json')
write(s,M,info)
if os.getenv('VISTAS'):
    s.render.resolution_percentage=100
    s.cycles.samples=int(os.getenv('MUESTRAS',5));s.render.threads=2
    for k,cam in estaciones.items():
        if os.getenv('VISTAS')!='1' and k not in os.getenv('VISTAS').split(','):continue
        s.render.resolution_x,s.render.resolution_y=fotos[k]['lienzo_px']
        s.camera=cam;s.render.filepath=str(taller.root/'Capturas'/(k+'.png'))
        bpy.ops.render.render(write_still=True)
