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
        obj = unreal.load_asset(ruta)
        if not obj:
            raise RuntimeError('No se pudo cargar el recurso existente ' + ruta)
        unreal.log('Se conserva el recurso existente ' + ruta)
        return obj, False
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
    if not padre:
        raise RuntimeError('No se pudo cargar la clase nativa de ' + nombre)
    fabrica=unreal.BlueprintFactory()
    fabrica.set_editor_property('parent_class',padre)
    obj, nuevo=crear(nombre,'/Game/Puesta',unreal.Blueprint,fabrica)
    if nuevo:
        unreal.BlueprintEditorLibrary.compile_blueprint(obj)
        if not biblioteca.save_loaded_asset(obj,False):
            raise RuntimeError('No se pudo guardar el Blueprint ' + nombre)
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
    if not mat.connect_material_property(imagen_mat,'RGB',unreal.MaterialProperty.MP_BASE_COLOR):
        unreal.log_warning('No se pudo conectar la salida de la ortofoto. Revisa M_Orto.')
        return
    mat.recompile_material(m)
    if not biblioteca.save_loaded_asset(m,False):
        unreal.log_warning('No se pudo guardar M_Orto. Revisa la capa F2.')

def tejido():
    """Trama de prendas, cuero, pelo y vellón a partir del banco de figuras."""
    ruta='/Game/Materiales'
    if biblioteca.does_asset_exist(ruta+'/M_Tejido'):
        return
    base=Path(__file__).resolve().parents[2]
    tabla=base/'Pruebas'/'UE'/'Tramas.tga'
    fuente=base/'Content'/'Python'/'Tejidos.ush'
    if not tabla.is_file() or not fuente.is_file():
        raise FileNotFoundError('Revisar Tramas.tga y Tejidos.ush')
    if not biblioteca.does_asset_exist(ruta+'/Tramas'):
        tarea=unreal.AssetImportTask()
        tarea.set_editor_property('filename',str(tabla))
        tarea.set_editor_property('destination_path',ruta)
        tarea.set_editor_property('automated',True)
        tarea.set_editor_property('save',False)
        tarea.set_editor_property('replace_existing',False)
        herramientas.import_asset_tasks([tarea])
        textura=unreal.load_asset(ruta+'/Tramas')
        if not textura:
            raise RuntimeError('No se pudo importar el muestrario de tejidos')
        textura.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
        textura.set_editor_property('srgb',False)
        if not biblioteca.save_loaded_asset(textura,False):
            raise RuntimeError('No se pudo guardar la textura de máscaras')
    textura=unreal.load_asset(ruta+'/Tramas')
    m,nuevo=crear('M_Tejido',ruta,unreal.Material,unreal.MaterialFactoryNew())
    if not nuevo:
        return
    m.set_editor_property('two_sided',True)
    crear_nodo=lambda clase,x,y:mat.create_material_expression(m,clase,x,y)
    def enlazar(origen,salida,destino,entrada):
        if not mat.connect_material_expressions(origen,salida,destino,entrada):
            raise RuntimeError('Revisar la entrada '+entrada+' desde '+salida+' en M_Tejido')
    coordenadas=[]
    for i in range(3):
        uv=crear_nodo(unreal.MaterialExpressionTextureCoordinate,-1250,-540+i*210)
        uv.set_editor_property('coordinate_index',i)
        coordenadas.append(uv)
    tramas=crear_nodo(unreal.MaterialExpressionTextureSample,-925,10)
    tramas.set_editor_property('texture',textura)
    tramas.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    enlazar(coordenadas[2],'',tramas,'UVs')
    color=crear_nodo(unreal.MaterialExpressionVertexColor,-910,-760)
    distancia=crear_nodo(unreal.MaterialExpressionPixelDepth,-915,460)
    material=crear_nodo(unreal.MaterialExpressionCustom,-590,-180)
    material.set_editor_property('description','Paño y orlas de la recua')
    material.set_editor_property('code',fuente.read_text(encoding='utf-8'))
    material.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT4)
    fuentes=[('Tinte',color,''),('HiloXY',coordenadas[0],''),('HiloZK',coordenadas[1],''),
             ('Muestra',tramas,'RGB'),('Poro',tramas,'A'),('Distancia',distancia,'')]
    entradas=[]
    for nombre,_,_ in fuentes:
        entrada=unreal.CustomInput()
        entrada.set_editor_property('input_name',unreal.Name(nombre))
        entradas.append(entrada)
    material.set_editor_property('inputs',entradas)
    for nombre,nodo,pin in fuentes:
        enlazar(nodo,pin,material,nombre)
    for canal,propiedad in [(False,unreal.MaterialProperty.MP_BASE_COLOR),(True,unreal.MaterialProperty.MP_ROUGHNESS)]:
        mascara=crear_nodo(unreal.MaterialExpressionComponentMask,-250,170 if canal else -210)
        for componente in ('r','g','b','a'):
            mascara.set_editor_property(componente,(componente=='a')==canal)
        enlazar(material,'',mascara,'')
        if not mat.connect_material_property(mascara,'',propiedad):
            raise RuntimeError('Falta una salida del material de tejidos')
    mat.recompile_material(m)
    if not biblioteca.save_loaded_asset(m,False):
        raise RuntimeError('No se pudo guardar el material de tejidos')

def textura_local(nombre,compresion,srgb,repetir=True):
    """Importa una sola vez. Los atlas sin repetición conservan la muestra del borde."""
    carpeta='/Game/Materiales'
    ruta=carpeta+'/'+nombre
    if biblioteca.does_asset_exist(ruta):
        imagen=unreal.load_asset(ruta)
        if not imagen:
            raise RuntimeError('No se pudo abrir '+ruta)
        return imagen
    fichero=Path(__file__).resolve().parents[2]/'Pruebas'/'UE'/(nombre+'.png')
    if not fichero.is_file():
        raise FileNotFoundError('Falta '+str(fichero))
    tarea=unreal.AssetImportTask()
    tarea.set_editor_property('filename',str(fichero))
    tarea.set_editor_property('destination_path',carpeta)
    tarea.set_editor_property('automated',True)
    tarea.set_editor_property('save',False)
    tarea.set_editor_property('replace_existing',False)
    herramientas.import_asset_tasks([tarea])
    imagen=unreal.load_asset(ruta)
    if not imagen:
        raise RuntimeError('No se pudo importar '+nombre)
    imagen.set_editor_property('compression_settings',compresion)
    imagen.set_editor_property('srgb',srgb)
    borde=unreal.TextureAddress.TA_WRAP if repetir else unreal.TextureAddress.TA_CLAMP
    imagen.set_editor_property('address_x',borde)
    imagen.set_editor_property('address_y',borde)
    if compresion==unreal.TextureCompressionSettings.TC_NORMALMAP:
        imagen.set_editor_property('flip_green_channel',False)
    if srgb:
        # El alfa contiene la rugosidad de gris lineal.
        imagen.set_editor_property('compression_no_alpha',False)
    if not biblioteca.save_loaded_asset(imagen,False):
        raise RuntimeError('No se pudo guardar '+nombre)
    return imagen

def coordenada_precisa(m,nombre,base,relieve,x):
    # Protege las juntas milimétricas si el almacén de vértices usa FP16.
    # El canal 0 conserva la coordenada ordinaria para las herramientas.
    suma=mat.create_material_expression(m,unreal.MaterialExpressionAdd,x,-95)
    for indice,entrada in ((1,'A'),(2,'B')):
        uv=mat.create_material_expression(m,unreal.MaterialExpressionTextureCoordinate,x-280,indice*190-370)
        uv.set_editor_property('coordinate_index',indice)
        if not mat.connect_material_expressions(uv,'',suma,entrada):
            raise RuntimeError('No se pudo conectar una coordenada de '+nombre)
    for salida in (base,relieve):
        if not mat.connect_material_expressions(suma,'',salida,'UVs'):
            raise RuntimeError('No se pudo conectar el muestreo de '+nombre)

def pavimento(sector):
    """Cada paño tiene su propia normal, derivada con el módulo métrico de su aparejo."""
    carpeta='/Game/Materiales'
    atlas=sector in ('T01','T02','ES01')
    nombres={'BA01':'M_Calzada','LF02':'M_Tono_LF02','ES01':'M_Canal_ES01','T01':'M_Losas_T01',
             'T02':'M_Losas_T02','Hiladas':'M_Adoquin_BA01'}
    nombre=nombres.get(sector,'M_Adoquin_'+sector)
    if biblioteca.does_asset_exist(carpeta+'/'+nombre):
        return
    c={'T01':'T_Trigo','T02':'T_Carcel','ES01':'T_Canal'}.get(sector,'T_Adoquin')
    n=c+'_N' if atlas else 'T_Adoquin_'+sector+'_N'
    if sector in ('Losa','Azogue','Plaza'):
        c,n='T_'+sector,'T_'+sector+'_N'
    if sector=='LF02':c,n='T_Tono','T_Tono_N'
    if sector=='BA01':c,n='T_Calzada','T_Calzada_N'
    if sector=='Hiladas':c,n='T_Barbacana','T_Barbacana_N'
    color=textura_local(c,unreal.TextureCompressionSettings.TC_DEFAULT,True,not atlas)
    normal=textura_local(n,unreal.TextureCompressionSettings.TC_NORMALMAP,False,not atlas)
    m,nuevo=crear(nombre,carpeta,unreal.Material,unreal.MaterialFactoryNew())
    if not nuevo:
        return
    m.set_editor_property('two_sided',True)
    def muestra(textura,tipo,y):
        nodo=mat.create_material_expression(m,unreal.MaterialExpressionTextureSample,-510,y)
        nodo.set_editor_property('texture',textura)
        nodo.set_editor_property('sampler_type',tipo)
        return nodo
    base=muestra(color,unreal.MaterialSamplerType.SAMPLERTYPE_COLOR,-260)
    relieve=muestra(normal,unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,110)
    coordenada_precisa(m,nombre,base,relieve,-830)
    conexiones=((base,'RGB',unreal.MaterialProperty.MP_BASE_COLOR),
                (base,'A',unreal.MaterialProperty.MP_ROUGHNESS),
                (relieve,'RGB',unreal.MaterialProperty.MP_NORMAL))
    if sector in ('LF02','BA01','Hiladas'):
        # Mezcla opaca sobre la misma rasante que emplea ACalle::Tinte.
        # El alfa de vértice suaviza también el relieve y la rugosidad.
        def nodo_mezcla(clase,x,y):
            return mat.create_material_expression(m,clase,x,y)
        def unir(fuente,pin,salida,entrada):
            if not mat.connect_material_expressions(fuente,pin,salida,entrada):
                raise RuntimeError('Sin entrada '+entrada+' en '+nombre)
        peso=nodo_mezcla(unreal.MaterialExpressionVertexColor,-510,-650)
        tinte=nodo_mezcla(unreal.MaterialExpressionMultiply,-270,-470)
        unir(peso,'',tinte,'A')
        unir(base,'RGB',tinte,'B')
        def interpolar(valor,detalle,canal,y):
            if isinstance(valor,tuple):
                neutro=nodo_mezcla(unreal.MaterialExpressionConstant3Vector,-240,y)
                neutro.set_editor_property('constant',unreal.LinearColor(*valor,1.))
            else:
                neutro=nodo_mezcla(unreal.MaterialExpressionConstant,-240,y)
                neutro.set_editor_property('r',valor)
            r=nodo_mezcla(unreal.MaterialExpressionLinearInterpolate,10,y)
            unir(neutro,'',r,'A')
            unir(detalle,canal,r,'B')
            unir(peso,'A',r,'Alpha')
            return r
        superficie=tuple(((v/255.+.055)/1.055)**2.4 for v in (136,134,123))
        conexiones=((interpolar(superficie,tinte,'',-305),'',unreal.MaterialProperty.MP_BASE_COLOR),
                    (interpolar(.88,base,'A',-115),'',unreal.MaterialProperty.MP_ROUGHNESS),
                    (interpolar((0.,0.,1.),relieve,'RGB',75),'',unreal.MaterialProperty.MP_NORMAL))
    for nodo,pin,salida in conexiones:
        if not mat.connect_material_property(nodo,pin,salida):
            raise RuntimeError('No se pudo conectar '+nombre)
    mat.recompile_material(m)
    if not biblioteca.save_loaded_asset(m,False):
        raise RuntimeError('No se pudo guardar '+nombre)

def caliza(tipo='Caliza'):
    """Piedra de junta profunda o enrasada y paño de Barbacana con su propio marco métrico."""
    carpeta='/Game/Materiales'
    nombre='M_'+tipo
    if biblioteca.does_asset_exist(carpeta+'/'+nombre):
        return
    repetir=tipo!='Regidor'
    jardin=tipo=='Jardin'
    compresion=unreal.TextureCompressionSettings.TC_DEFAULT if jardin else unreal.TextureCompressionSettings.TC_MASKS
    texturas=[textura_local('T_'+tipo,compresion,jardin,repetir),
              textura_local('T_'+tipo+'_N',unreal.TextureCompressionSettings.TC_NORMALMAP,False,repetir)]
    m,nuevo=crear(nombre,carpeta,unreal.Material,unreal.MaterialFactoryNew())
    if not nuevo:
        return
    m.set_editor_property('two_sided',True)
    crear_nodo=lambda clase,x,y:mat.create_material_expression(m,clase,x,y)
    color=crear_nodo(unreal.MaterialExpressionVertexColor,-810,-470)
    producto=crear_nodo(unreal.MaterialExpressionMultiply,-320,-270)
    if not mat.connect_material_expressions(color,'',producto,'A'):
        raise RuntimeError('No se pudo conectar el color de la piedra')
    muestras=[]
    pigmento=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if jardin else unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
    for i,lectura in enumerate([pigmento,unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL]):
        muestra=crear_nodo(unreal.MaterialExpressionTextureSample,-820,-190+440*i)
        muestra.set_editor_property('texture',texturas[i])
        muestra.set_editor_property('sampler_type',lectura)
        muestras.append(muestra)
    # UV1 y UV2 reconstruyen el mapa de cada paño sin perder precisión.
    coordenada_precisa(m,nombre,*muestras,-1140)
    if not mat.connect_material_expressions(muestras[0],'RGB',producto,'B'):
        raise RuntimeError('No se pudo conectar la textura de caliza')
    base=producto
    if tipo=='Enrasada' or jardin:
        # No se recorta a RGB8 la corrección del factor de luz, que puede superar 1.
        factor=crear_nodo(unreal.MaterialExpressionConstant,-320,-100)
        factor.set_editor_property('r',1.20 if jardin else 1.12)
        base=crear_nodo(unreal.MaterialExpressionMultiply,-110,-270)
        if not (mat.connect_material_expressions(producto,'',base,'A') and
                mat.connect_material_expressions(factor,'',base,'B')):
            raise RuntimeError('No se pudo multiplicar el color de la piedra enrasada')
    rugosidad=crear_nodo(unreal.MaterialExpressionConstant,-320,40)
    rugosidad.set_editor_property('r',.96 if jardin else .94 if tipo=='Muro' else .90)
    for nodo,pin,salida in ((base,'',unreal.MaterialProperty.MP_BASE_COLOR),
                            (muestras[1],'RGB',unreal.MaterialProperty.MP_NORMAL),
                            (rugosidad,'',unreal.MaterialProperty.MP_ROUGHNESS)):
        if not mat.connect_material_property(nodo,pin,salida):
            raise RuntimeError('No se pudo conectar una salida de '+nombre)
    mat.recompile_material(m)
    if not biblioteca.save_loaded_asset(m,False):
        raise RuntimeError('No se pudo guardar '+nombre)

def preparar_modo():
    plano('BP_Elvira',unreal.load_class(None,'/Script/Sepulveda.Elvira'))
    nuevo_modo=not biblioteca.does_asset_exist('/Game/Puesta/BP_SepulvedaMode')
    modo=plano('BP_SepulvedaMode',unreal.load_class(None,'/Script/Sepulveda.SepulvedaMode'))
    clase_modo=biblioteca.load_blueprint_class('/Game/Puesta/BP_SepulvedaMode')
    if not clase_modo:
        raise RuntimeError('No se pudo cargar el modo generado para el juego')
    # Se conserva cualquier personalización de un Blueprint anterior.
    if nuevo_modo:
        clase_elvira=biblioteca.load_blueprint_class('/Game/Puesta/BP_Elvira')
        if not clase_elvira:
            raise RuntimeError('No se pudo cargar BP_Elvira')
        predeterminado=unreal.get_default_object(clase_modo)
        predeterminado.set_editor_property('default_pawn_class',clase_elvira)
        if not biblioteca.save_loaded_asset(modo,False):
            raise RuntimeError('No se pudo guardar el personaje del modo de juego')
    return clase_modo


def preparar_mapas(clase_modo):
    editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    carpeta=Path(__file__).resolve().parents[1]/'Mapas'
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre in ('L_Referencia','L_PasoLab','L_Subida','L_Recursos','L_Vacio'):
        ruta='/Game/Mapas/'+nombre
        archivo=carpeta/(nombre+'.umap')
        # EditorAssetLibrary no admite niveles en does_asset_exist.
        if archivo.is_file():
            unreal.log('Se conserva el mapa '+ruta)
            if not niveles.load_level(ruta):
                raise RuntimeError('No se pudo abrir el mapa existente '+ruta)
            mundo=editor.get_editor_world()
            if not mundo:
                raise RuntimeError('No se pudo leer el mundo de '+ruta)
            if not mundo.get_world_settings().get_editor_property('default_game_mode'):
                unreal.log_warning('Mapa sin GameMode Override en '+ruta+
                                   '. Si la preparación anterior falló, comprueba BP_SepulvedaMode en World Settings.')
            continue
        if not niveles.new_level(ruta):
            raise RuntimeError('No se pudo crear '+ruta)
        mundo=editor.get_editor_world()
        if not mundo:
            raise RuntimeError('El editor no ha abierto '+ruta)
        mundo.get_world_settings().set_editor_property('default_game_mode',clase_modo)
        # new_level guarda un mapa vacío. Es preciso guardar después el modo de juego.
        if not niveles.save_current_level() or not archivo.is_file():
            raise RuntimeError('No se pudo guardar el modo de juego en '+ruta)
    if not niveles.load_level('/Game/Mapas/L_Referencia'):
        raise RuntimeError('No se pudo abrir /Game/Mapas/L_Referencia')


preparar_material(True)
preparar_material(False)
for tipo_piedra in ('Caliza','Enrasada','Muro','Jardin','Regidor','Torreones'):
    try:
        caliza(tipo_piedra)
    except Exception as error:
        unreal.log_warning('Piedra '+tipo_piedra+' sin preparar. Se conserva el color de vértice. '+str(error))
for sector_plaza in ('P01','P05','T01','T02','ES01','Losa','Azogue','Plaza','LF02','BA01','Hiladas'):
    try:
        pavimento(sector_plaza)
    except Exception as error:
        unreal.log_warning('Pavimento sin mapa en '+sector_plaza+'. Se conserva el color de vértice. '+str(error))
ortofoto()
try:
    tejido()
except Exception as error:
    unreal.log_warning('Tejido opcional sin preparar. El cliente admite color de vértice con -SinTejidos. '+str(error))
preparar_mapas(preparar_modo())
unreal.log('Recursos de Sepúlveda preparados. Pulsa Play para levantar la escena.')
