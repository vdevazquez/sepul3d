"""Variante independiente de Barbacana en Blender 4.3.2.
Preparar en una sesión nueva. Se anula el escritor ordinario antes de construir.
Las coordenadas se obtienen del paño de la maqueta y del suelo del vuelo de 2025.
La fotografía de archivo solo aporta la presencia de una segunda puerta.
"""
import csv
import hashlib
import json
from pathlib import Path
import runpy
import sys

import bpy
from mathutils import Vector

sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent
g=out.parent
sys.path.insert(0,str(g))
import taller
from Barbacana.lectura import entries,reports
from taller import col,scale

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def store(p,d):
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def xyz(v):
    return [round(float(z),6) for z in v]

def anadir_puerta(m,terrain_at):
    """Prueba de alzado. No corta el volumen del inmueble ni modifica la colisión."""
    f=reports[6]
    assert f['parte']==813
    a,b=Vector(f['desde']),Vector(f['hasta'])
    t=(b-a).normalized()
    n=Vector((t.y,-t.x))
    z0=f['rasante_a_40cm_m'][1]
    def paño(v):
        u,d,h=v
        return Vector((*(a+t*u+n*d),z0+h))
    work=entries[6]
    first=next(v for v in work if v[0]=='puerta')
    axis=max(v[1] for v in work if v[0]=='frances')
    w,up=first[2],first[4]
    assert (axis,w,up)==(6.04,1.19,2.47)
    left,right=axis-w/2,axis+w/2
    glass=next(v for v in work if v[0]=='reja')
    gap_left=left-.147-(glass[1]+glass[2]/2+.147)
    gap_right=(b-a).length-.44-right-.147
    assert min(gap_left,gap_right)>.4
    at=lambda u,d:terrain_at(*paño((u,d,0)).xy)
    zs=[at(left+w*j/40,.106) for j in range(41)]
    low=min(zs)-z0-.07
    # El paño de piedra y el tablero se solapan unos centímetros hacia el
    # interior del muro. No hay umbral saliente ni invención de peldaños.
    wall=col('c5b197')
    wood=col('49382d')
    alt=col('302e2e')
    m.map=paño
    for x in [left-.147,right]:
        m.box(x,x+.147,.015,.098,low,up+.165,wall)
    m.box(left,right,.014,.101,up,up+.165,scale(wall,1.035))
    m.box(left,right,.045,.065,low,up,alt,'Madera')
    # Frente oscuro opaco, sin rótulos ni herrajes supuestos. Modulación gráfica.
    m.box(left+.036,right-.036,.063,.078,low,up-.033,wood,'Madera')
    for x in [left+.035,right-.095]:
        m.box(x,x+.060,.077,.093,low,up-.027,scale(wood,.79),'Madera')
    m.box(left+.095,right-.095,.077,.094,up-.096,up-.029,scale(wood,.73),'Madera')
    u=left+.096
    for k in range(5):
        d=(w-.192)/5
        m.box(u+k*d+.006,u+(k+1)*d-.006,.077,.082,low,up-.096,scale(wood,[1.077,.926,1.06,.973,.909][k]),'Madera')
    return {
        'frente':'F0813-00-000',
        'lectura':'Barbacana 6. Segundo cierre oscuro en planta baja, a la derecha de la reja al mirar al frente desde la calle.',
        'fuente':'PECH, anexo 4, ficha 554, PDF p. 383, vista de calle. Coincide con un canto en la vista parcial DGC de 14/04/2015.',
        'fecha_foto_archivo':'sin confirmar, anterior a la aprobación del PECH en abril de 2016',
        'certeza_existencia_historica':'alta',
        'certeza_alineacion':'media, por coincidencia con el eje alto derecho de la maqueta',
        'certeza_carpinteria_y_dimensiones':'baja, anchura y dintel de trabajo tomados de la puerta izquierda de la maqueta',
        'vigencia_actual':'pendiente de comprobación en calle',
        'registro_previo':'Un acceso, una ventana con reja y el canto de otro hueco. Dos ejes altos en cada piso.',
        'origen_abscisas_desde_hacia_m':[xyz(a),xyz(b)],
        'eje_m':axis,'ancho_m':w,'dintel_Z_local_m':round(z0+up,5),
        'eje_XY_local_m':xyz(a+t*axis),'eje_EN_EPSG25830_m':[round(float((a+t*axis)[j])+o,5) for j,o in enumerate([437250,4572050])],
        'huelgo_lateral_izquierda_derecha_m':[round(v,5) for v in [gap_left,gap_right]],
        'normal_exterior':xyz(n),'saliente_max_m':.101,
        'rasante_Z_local_m':[round(min(zs),5),round(max(zs),5)],
        'altura_aparente_m':[round(z0+up-z,5) for z in [max(zs),min(zs)]],
        'apoyo':'41 muestras de suelo2025 a 0,106 m de la línea DGC. Plano vertical prolongado 0,07 m por debajo del mínimo muestreado.',
        'acceso':'Sin acceso, rótulo, escalón ni uso atribuido. Se conserva la huella de colisión.'
    }

def main():
    before=['Barbacana_ensayo.glb','Barbacana_ensayo.blend','Barbacana_ensayo.json','Frentes.csv','Barbacana/Tramos.csv','Barbacana/lectura.py','modelo_barbacana.py','taller.py','Techos/control_barbacana.json','../Nube/suelo2025.json']
    def previo(p):
        return g/'Barbacana'/('Control'+Path(p).suffix) if p.startswith('Barbacana_ensayo.') or p=='modelo_barbacana.py' else g/p
    hashes={p:sha(previo(p)) for p in before}
    if hashes['Barbacana_ensayo.glb']!='4cd6686574fc64bbb4a1bce45e201f1c5d93472605c5422f92269b047cdac440':
        raise ValueError('Se requiere la malla de control anterior a la variante. Ver Planeamiento/LEEME.md.')
    assert hashes['modelo_barbacana.py']=='278df33605cfb7eeaa8f3194fc5de4e0407cb1ac40445dda7693e5f7eceab363'
    info=out/'Control_B6.json'
    with (g/'Frentes.csv').open(encoding='utf-8-sig',newline='') as h:
        f=next(v for v in csv.DictReader(h,delimiter=';') if v['id']=='F0813-00-000')
    control={'sha256':hashes,'frente':f,'lectura_local':entries[6],'malla':taller.read(previo('Barbacana_ensayo.json'))}
    if info.exists():
        # La fecha de exportación del archivo Blender y el registro completo
        # pueden variar al incorporar estudios ajenos a F0813. Se conserva
        # íntegro el inventario histórico, comprobando la ficha y los insumos.
        prev=taller.read(info)
        test=json.loads(json.dumps(control))
        for key in ['frente','lectura_local','malla']:
            assert prev[key]==test[key],key
        for key in hashes:
            if key not in ['Barbacana_ensayo.blend','Frentes.csv']:
                assert prev['sha256'][key]==hashes[key],key
    else:
        store(info,control)
    captured=[]
    old=taller.write
    # Impide la exportación rutinaria. Se mantiene la misma secuencia de ejecución
    # y el mismo generador aleatorio de los edificios de referencia.
    try:
        taller.write=lambda s,m,i:captured.append((s,m,i))
        data=runpy.run_path(str(previo('modelo_barbacana.py')))
    finally:
        taller.write=old
    assert len(captured)==1 and taller.root==g
    s,m,report=captured[0]
    assert m.name=='Barbacana_ensayo' and report['huecos_en_ensayo']==104
    proposal=anadir_puerta(m,data['at'])
    m.reference+=' Variante independiente F0813-00-000. Segunda puerta inferior según ficha 554 del PECH, posición aproximada.'
    m.finish(bpy.data.collections['01 · Modelo provisional'])
    # El nombre de cada material se conserva para el importador.
    m.name='Barbacana6'
    prior=taller.root
    try:
        taller.root=out
        stats=m.export()
    finally:
        taller.root=prior
    assert stats['primitivas']==6 and stats['triangulos']==55816+13*12
    source=hashes['Barbacana_ensayo.glb']
    report.update(referencia=m.reference,huecos_en_ensayo=105,malla=stats,
        sha256_origen=source,sha256_variante=sha(out/'Barbacana6.glb'),detalle_F0813=proposal,
        tramos='../Barbacana/Tramos.csv',lona_0815='../Techos/control_terraza.json',
        estado='Candidato aislado. Sustituye el lote completo de Barbacana solo al aprobar su integración. Evitar la visualización simultánea.')
    store(out/'Barbacana6.json',report)
    for o in m.objs:
        o['frente_revisado']='F0813-00-000. Variante pendiente de validación.'
    s.name='Barbacana 6 · contraste de alzado'
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Barbacana6.blend'),compress=True)
    assert hashes=={p:sha(previo(p)) for p in before}
    print('Control intacto. Variante en',out)

if __name__=='__main__':main()
