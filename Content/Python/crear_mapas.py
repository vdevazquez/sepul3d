"""Ejecutar en el Python de Unreal Editor 5.5 después de compilar el módulo.
Crea mapas, materiales y dos Blueprints. No reemplaza ningún paquete existente.
"""
import unreal
from pathlib import Path

biblioteca = unreal.EditorAssetLibrary
herramientas = unreal.AssetToolsHelpers.get_asset_tools()
niveles = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mat = unreal.MaterialEditingLibrary

def crear(nombre, carpeta, clase, fabrica):
    ruta = carpeta + '/' + nombre
    if biblioteca.does_asset_exist(ruta):
        unreal.log('Se conserva el recurso existente ' + ruta)
        return unreal.load_asset(ruta), False
    if not biblioteca.does_directory_exist(carpeta):
        biblioteca.make_directory(carpeta)
    obj = herramientas.create_asset(nombre, carpeta, clase, fabrica)
    if not obj:
        raise RuntimeError('No se pudo crear ' + ruta)
    return obj, True

def preparar_material(vertices):
    nombre = 'M_Ensayo' if vertices else 'M_Maqueta'
    m, nuevo = crear(nombre, '/Game/Materiales', unreal.Material, unreal.MaterialFactoryNew())
    if not nuevo:
        return
    m.set_editor_property('two_sided', True)
    if vertices:
        color = mat.create_material_expression(m, unreal.MaterialExpressionVertexColor, -460, -200)
    else:
        color = mat.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -460, -200)
        color.set_editor_property('parameter_name', 'Color')
        color.set_editor_property('default_value', unreal.LinearColor(0.55,0.5,0.46,1.0))
    if not mat.connect_material_property(color, '', unreal.MaterialProperty.MP_BASE_COLOR):
        raise RuntimeError('No se ha podido enlazar Base Color en '+nombre)
    for i, (clave, valor, salida) in enumerate((
        ('Rugosidad',0.88,unreal.MaterialProperty.MP_ROUGHNESS),
        ('Metal',0.0,unreal.MaterialProperty.MP_METALLIC)
    )):
        param = mat.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -430, 80 + 170*i)
        param.set_editor_property('parameter_name',clave)
        param.set_editor_property('default_value',valor)
        if not mat.connect_material_property(param, '', salida):
            raise RuntimeError('No se ha podido enlazar '+clave)
    mat.recompile_material(m)
    if not biblioteca.save_loaded_asset(m,False):
        raise RuntimeError('No se ha podido guardar '+nombre)

def plano(nombre, padre):
    fabrica=unreal.BlueprintFactory()
    fabrica.set_editor_property('parent_class',padre)
    obj, nuevo=crear(nombre,'/Game/Puesta',unreal.Blueprint,fabrica)
    if nuevo:
        unreal.BlueprintEditorLibrary.compile_blueprint(obj)
        biblioteca.save_loaded_asset(obj,False)
    return obj

def ortofoto():
    imagen=Path(__file__).resolve().parents[2]/'BaseOriginal'/'Base_Sepulveda'/'PNOA.jpg'
    if not imagen.exists():
        unreal.log_warning('Falta el JPG PNOA de referencia. Se omite la superposición técnica.')
        return
    textura='/Game/Materiales/PNOA'
    if not biblioteca.does_asset_exist(textura):
        tarea=unreal.AssetImportTask()
        tarea.set_editor_property('filename',str(imagen))
        tarea.set_editor_property('destination_path','/Game/Materiales')
        tarea.set_editor_property('automated',True)
        tarea.set_editor_property('save',True)
        tarea.set_editor_property('replace_existing',False)
        herramientas.import_asset_tasks([tarea])
    t=unreal.load_asset(textura)
    if not t:
        unreal.log_warning('No se pudo importar PNOA. Omitida la capa F2.')
        return
    m,nuevo=crear('M_Orto','/Game/Materiales',unreal.Material,unreal.MaterialFactoryNew())
    if not nuevo:
        return
    imagen_mat=mat.create_material_expression(m,unreal.MaterialExpressionTextureSample,-510,-50)
    imagen_mat.set_editor_property('texture',t)
    mat.connect_material_property(imagen_mat,'RGB',unreal.MaterialProperty.MP_BASE_COLOR)
    mat.recompile_material(m)
    biblioteca.save_loaded_asset(m,False)

preparar_material(True)
preparar_material(False)
ortofoto()
bp=plano('BP_Elvira',unreal.load_class(None,'/Script/Sepulveda.Elvira'))
nuevo_modo=not biblioteca.does_asset_exist('/Game/Puesta/BP_SepulvedaMode')
modo=plano('BP_SepulvedaMode',unreal.load_class(None,'/Script/Sepulveda.SepulvedaMode'))
clase_modo=biblioteca.load_blueprint_class('/Game/Puesta/BP_SepulvedaMode')
# No tocar el CDO de Blueprints que ya hubiera editado el usuario.
if nuevo_modo:
    predeterminado=unreal.get_default_object(clase_modo)
    predeterminado.set_editor_property('default_pawn_class',biblioteca.load_blueprint_class('/Game/Puesta/BP_Elvira'))
    biblioteca.save_loaded_asset(modo,False)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if not biblioteca.does_asset_exist('/Game/Mapas/L_Referencia'):
    if not biblioteca.does_directory_exist('/Game/Mapas'):
        biblioteca.make_directory('/Game/Mapas')

for nombre in ('L_Referencia','L_PasoLab','L_Subida','L_Recursos','L_Vacio'):
    ruta='/Game/Mapas/'+nombre
    if biblioteca.does_asset_exist(ruta):
        unreal.log('Se conserva el mapa '+ruta)
        continue
    if not niveles.new_level(ruta):
        raise RuntimeError('No se pudo crear '+ruta)
    editor.get_editor_world().get_world_settings().set_editor_property('default_game_mode',clase_modo)
    # Las coordenadas, la luz y los actores se levantan al jugar en modo nativo.
    # No se añade geometría de plantilla a ninguno de los mapas.
    if not niveles.save_current_level():
        # new_level puede guardar antes y no dejar cambios pendientes.
        if not biblioteca.does_asset_exist(ruta):
            raise RuntimeError('No se pudo guardar '+ruta)
niveles.load_level('/Game/Mapas/L_Referencia')
unreal.log('SEPULVEDA: recursos de editor listos. Pulsa Play para levantar la escena.')
