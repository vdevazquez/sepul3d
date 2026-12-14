"""Selección de recursos para el paquete de desarrollo.
No altera originales. Las imágenes de prueba anteriores se conservan en el taller.
"""
from pathlib import Path
import re

PAV='Subida/Frentes/Bordes/Pavimento'
def seleccion_arte(base,f):
    # Solo productos propios o con derecho de redistribución comprobado.
    p=f.relative_to(base/'Arte')
    d=p.parent.as_posix()
    k=f.name
    ext=f.suffix
    if d.startswith('Geometria/Castillo/Mirada/') and p.parts[3]in ('Variante','Perfil','Trenza'):
        return
    if d=='Villa'and ext=='.blend' or d in ('Villa/Vegetacion','Villa/Texturas')and ext=='.png':
        return 'blender','Blender/Territorio'
    if ext=='.glb':
        if k.endswith('_ensayo.glb') or k in ('Casco_2025.glb','Salvador_H06.glb'):return 'web','Datos/Arquitectura'
        return 'blender','Blender/Alternativas'
    if ext=='.blend' and k not in ('Estudio_Sepulveda.blend','Copia.blend'):
        return 'blender','Blender/Taller_'+p.parts[0]
    if ext=='.png':
        if d in ('Calzada/Adoquin','Referencias/Pavimentos','Geometria/Castillo/Materiales/Regidor','Geometria/Castillo/Materiales/Torreones'):return 'blender','Blender/Acabados'
        if d in ('Trigo/Firme','Plaza','Geometria/Barbacana/Muro','Geometria/Jardin','Precision/Fueros/Tono','Calzada',PAV) and f.stem in ('Color','Altura','Rugosidad','RGB') or d in ('Luz/Caliza','Luz/Calzadas','Geometria/Planeamiento/Control'):
            return 'blender','Blender/Materiales'
        if d=='Geometria/Capturas':
            if k.startswith('Piloto_C'):return 'pruebas','Evidencias/Camaras'
            if not k.startswith('Atlas'):return 'pruebas','Evidencias/Geometria'
        elif d.startswith('Geometria/'):
            if d.startswith(('Geometria/Castillo/','Geometria/Portales/Corral/')):return 'pruebas','Evidencias/Plazas'
            if d in ('Geometria/Portales/Ladera','Geometria/Portales/Testero/Vistas'):return 'pruebas','Evidencias/Plazas'
            if d=='Geometria/Planeamiento/Capturas' and k not in ('B6_A.png','B6_B.png'):return
            if d.endswith(('Soportales/Vistas','Bajada/Anclajes','Planeamiento/Capturas','Portales/Revision')):return 'pruebas','Evidencias/Geometria'
        elif d.startswith('Referencias/'):
            if d=='Referencias/Capturas' and k.startswith(('Cuaderno','Control_','Paso_','Plazas.')):return
            return 'pruebas','Evidencias/'+p.parts[1]
        elif d.startswith('Subida/'):
            if d==PAV+'/Capturas' and k.endswith('_nativo.png'):return 'pruebas','Evidencias/Subida'
            if d=='Subida/Ladera/Capturas' and f.stem in ('P77_Conjunto','P77_Original','P81_Conjunto') or d=='Subida/Recta/Capturas' and f.stem in ('Recta_C106_N10','Recta_R01_N10','Recta_R03_PICO','Recta_R04_PICO'):
                return 'pruebas','Evidencias/Ladera'
            if '/Capturas' in d:return
            return 'pruebas','Evidencias/Subida'
        elif d in ('Precision','Precision/Interferencias','Precision/Barbacana'):return # Hito 03 en el árbol principal
        else:return 'pruebas','Evidencias/Medidas'
    if ext=='.jpg':
        if d in ('Referencias/Pavimentos/Vistas','Referencias/Sur18/Vistas'):return 'pruebas','Evidencias/Plazas'
        if d in ('Figuras/Elvira/Vistas',):return 'pruebas','Evidencias/Revision'
        if d=='Coloma/Manuscrito':return 'web','Datos/Manuscrito'
        if d in ('Precision/PieAzogue','Precision/Fueros/Eficiencia/Camaras',PAV+'/OpticaPuertas/Referencias'):
            return 'pruebas','Evidencias/Medidas'
    if ext=='.gpkg' and d=='Callejero':return 'web','Datos/Registro'
    if ext=='.tif' and d=='Precision':return 'pruebas','Evidencias/Superficies'
    if k in ('paños.npz','puntos.xyzc','Nube2025.html','Observaciones.npz'):return 'pruebas','Evidencias/Nube'
    if k in ('Atlas.html','Restitucion.html','Trigo_5.html'):return 'pruebas','Evidencias/Atlas'
    if k in ('Montar.html','Poses.json') and d=='Montura':return 'web','Datos/Montura'
    if k in ('Fachadas.html','Cuaderno.html','Lector.html'):return 'web','Datos/Cuadernos'
    if k.endswith('.gz'):return 'pruebas','Evidencias/Medidas'
    if k in ('Oclusion.json','Vidrios.json'):return 'web','Datos/Lectura'

def seleccion_prueba(base,f):
    p=f.relative_to(base/'Pruebas')
    if len(p.parts)<2:return
    cat=p.parts[0];nom=p.parts[1];d=p.parent.as_posix()
    if f.suffix=='.glb':
        if nom not in ('GLB','Alzado')and d!='Figuras/Espera/GLB':raise ValueError(f'Nueva malla a comprobar {f}')
        return 'web','Datos/Figuras'
    if cat=='UE':return
    if cat=='Figuras' and (
      nom=='Movimiento' and f.name in ('Comparativa.mp4','Vistas.mp4') or
      nom=='Continuidad' and 'Maniobra' in p.parts and d.endswith('/Calle/tercera') and f.name=='1538.jpg' or
      nom=='Espera' and (d.endswith('/CalleH') and f.stem in ('07','08','09','09_primera','09_suave','10') or
         d.endswith('/CalleH05') and f.stem=='09' or d.endswith('/MesaH') and f.stem in ('frente','original')) and f.suffix=='.jpg'):
        return 'pruebas','Evidencias/Antecedentes'
    if f.suffix in ('.mp4','.wav','.webm'):
        if f.name in ('La_descarga.mp4','Montura.mp4','La_pisada.mp4'):return 'pruebas','Evidencias/Audio_'+cat
        if cat=='Video' and f.suffix=='.wav':return 'pruebas','Evidencias/Audio'
        return
    if f.suffix in ('.jpg','.png'):
        if cat=='Revision'and nom in ('Portada','Movimiento_1'):return 'pruebas','Evidencias/Villa'
        if cat=='Web'and (nom=='Barbacana'and p.parts[2]=='AY1' or nom=='VistasH06'):return 'pruebas','Evidencias/Villa'
        if cat=='Revision' and nom in ('Cruces','CrucesCol'):return 'pruebas','Evidencias/Cruces'
        if cat=='Web' and (nom=='Sondas' or nom=='Llegada' and p.parts[2]=='H05'):return 'pruebas','Evidencias/Cruces'
        if cat in ('Mision','Video','Tomas','Coloma','Montura','Precision'):return 'pruebas','Evidencias/Pruebas_'+cat
        if cat=='Figuras' and (d.endswith(('Ramal','/Calle','/Carga/Vista','/Flanco/Talud','/Cordon/Vista','/Cordon/CalleH05','/Cordon/CalleP','/Cordon/CalleU')) or nom=='Capturas'):return 'pruebas','Evidencias/Pruebas_Figuras'
        if cat=='Revision' and nom in ('AK','Montura','Final','Final_1','Final_2','C'):return 'pruebas','Evidencias/Revision'
        if cat=='Web':
            if nom=='VistasH05' and (f.stem.endswith('Comparar') or f.stem.startswith(('C90','C91','C92','C93'))):return 'pruebas','Evidencias/Navegador'
            if nom in ('Solar','Contacto','Rescate','Hito05','EnsayoH05'):return 'pruebas','Evidencias/Navegador'
            if len(p.parts)<4:return
            if p.parts[2] in ('H05','Final') or (nom,p.parts[2]) in [('Fachadas','AK'),('Barbacana','AP1'),('Diario','AO4'),('Fuero','AO4')]:
                return 'pruebas','Evidencias/Navegador'
    if f.suffix=='.gz':return 'pruebas','Evidencias/Medidas'
    if f.suffix=='.json' and cat in ('Figuras','Web') and f.stat().st_size>150000:return 'pruebas','Evidencias/Medidas'
    if f.name in ('Galeria.html','Inspeccion.html'):return 'pruebas','Evidencias/Figuras'
