"""Traslada el Castillo G y la Cárcel F al montaje, usando las mismas primitivas que en la verificación.
La geometría parte de los dos controles de Planeamiento, independientes del lote activo.
"""
from pathlib import Path
import sys,shutil,json,runpy,hashlib
import bpy
out=Path(__file__).parent.resolve()
geom=out.parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def promover(nom,recalcular=True):
    script,origen={'Castillo':('castillo29.py','Castillo29G'),'Carcel':('carcel31.py','Carcel31F')}[nom]
    nombre=nom+'_ensayo'
    src=out/(origen+'.glb')
    if recalcular:
        if '--'not in sys.argv:sys.argv.extend(['--',str(geom.parents[1]/'BaseOriginal')])
        sys.argv.append('--cable' if nom=='Castillo' else '--enrasada')
        runpy.run_path(str(out/script),run_name='__main__')
    else:
        bpy.ops.wm.open_mainfile(filepath=str(out/(origen+'.blend')))
    assert Path(bpy.data.filepath).stem==origen
    data=json.loads((out/(origen+'.json')).read_text(encoding='utf-8'))
    h=sha(src)
    if not recalcular:
        if nom=='Castillo':
            assert json.loads((out/'Control_cables.json').read_text(encoding='utf-8'))['sha_propuesta']==h
        else:
            assert json.loads((out/'Control_enrasada.json').read_text(encoding='utf-8'))['modelos'][src.name]['sha256']==h
    assert data['sha256_variante']==h
    data.update(sha256_glb=h,version=origen[-1],
       comprobacion='Planeamiento/Control_enrasada.json',origen_control='Planeamiento/Control/'+nom+'.glb',
       estado='Ensayo de exterior. Conservar con Encuentro_ensayo y la otra pieza de la Cárcel. Lecturas de 2016, 2018, 2025 y gnomon documentado en 2026. No modifica la circulación.')
    if nom=='Castillo':
        for k in ('perfil','retranqueo'):
            data[k]=data[k].removeprefix('../')
        data['estado']+=' Oculta solo 0540 en la capa del montaje. Se conserva el apoyo catastral de las otras partes.'
        data['retirados']='La cubierta de 0542 de Encuentro_ensayo sustituye 49 remates exteriores de /29. Se conserva el canalón.'
        data['referencia']=data['referencia'].replace('Prueba independiente del alero','Ajuste del alero')
        data['control_frente_29']='Planeamiento/Verificacion_29G.json'
        data['control_cables']='Planeamiento/Control_cables.json'
    else:
        data['control_bajante']='Planeamiento/Alero31.json'
    # Los ensayos F y G quedan empaquetados con el material inicial de control.
    # En el montaje se aplica la versión vigente de Arte/Luz/Caliza.
    sys.path.insert(0,str(geom))
    from Castillo.mamposteria import aplicar
    for im in list(bpy.data.images):
        if im.name.startswith('Enrasada_'):bpy.data.images.remove(im)
    obj=next(o for o in bpy.data.objects if o.name.endswith(' · Mampostería clara'))
    aplicar(obj,clara=True)
    data['acabado_claro']=json.loads((geom.parent/'Luz/Caliza/Enrasada.json').read_text(encoding='utf-8'))
    palette=set()
    for im in bpy.data.images:
        if im.name.startswith(('Caliza_','Enrasada_'))and im.packed_file:
            im.filepath_raw='//../Luz/Caliza/'+im.name
            palette.add(im.name)
    assert len(palette)==(4 if nom=='Castillo'else 2)
    assert sum(o.name.endswith(' · Mampostería clara') for o in bpy.data.objects)==1
    assert sum(o.name.endswith(' · Mampostería') for o in bpy.data.objects)==(nom=='Castillo')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(geom/(nombre+'.blend')),compress=True)
    (geom/(nombre+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    shutil.copyfile(src,geom/(nombre+'.glb'))
    assert sha(geom/(nombre+'.glb'))==h
    print(nombre,h)
if __name__=='__main__':
    modelo=sys.argv[sys.argv.index('--')+1]
    del sys.argv[sys.argv.index('--'):]
    promover(modelo,recalcular=False)
