"""Comprueba el cableado de los materiales del editor con un doble local.

No importa unreal ni verifica compilación de shaders o interpretación en GPU.
"""
import ast
from pathlib import Path
from types import SimpleNamespace

fuente=Path(__file__).resolve().parents[2]/'Content/Python/crear_mapas.py'
arbol=ast.parse(fuente.read_text(encoding='utf-8'),filename=str(fuente))
funciones={'crear','textura_local','caliza','pavimento','coordenada_precisa'}
arbol.body=[f for f in arbol.body if isinstance(f,ast.FunctionDef) and f.name in funciones]
codigo=compile(arbol,str(fuente),'exec')

class Propiedades(dict):
    set_editor_property=dict.__setitem__

def constantes(*nombres):
    return SimpleNamespace(**{k:k for k in nombres})

class Editor:
    def __init__(self,fallo=None):
        self.fallo=fallo
        self.paquetes={}
        self.guardados=[]
        self.ruta='/Game/Materiales/'
        editor=SimpleNamespace(
            load_asset=self.paquetes.get,AssetImportTask=Propiedades,Material='material',
            MaterialFactoryNew=Propiedades,MaterialExpressionTextureSample='textura',
            MaterialExpressionVertexColor='vertice',MaterialExpressionMultiply='multiplicar',
            MaterialExpressionTextureCoordinate='coordenada',MaterialExpressionAdd='suma',
            MaterialExpressionConstant='constante',log=lambda _:None,
            MaterialExpressionConstant3Vector='vector',MaterialExpressionLinearInterpolate='mezcla',
            LinearColor=lambda *tupla:tupla,
            TextureCompressionSettings=constantes('TC_DEFAULT','TC_NORMALMAP','TC_MASKS'),
            TextureAddress=constantes('TA_WRAP','TA_CLAMP'),
            MaterialSamplerType=constantes('SAMPLERTYPE_COLOR','SAMPLERTYPE_NORMAL','SAMPLERTYPE_MASKS'),
            MaterialProperty=constantes('MP_BASE_COLOR','MP_ROUGHNESS','MP_NORMAL'))
        self.espacio={'Path':Path,'__file__':str(fuente),'biblioteca':self,'herramientas':self,'mat':self,'unreal':editor}
        exec(codigo,self.espacio)

    def iniciar(self):
        for tipo in ('Caliza','Enrasada','Muro','Jardin','Regidor','Torreones'):self.espacio['caliza'](tipo)
        for zona in ('P01','P05','T01','T02','ES01','Losa','Azogue','Plaza','LF02','BA01','Hiladas'):self.espacio['pavimento'](zona)

    def existe(self,nombre):
        return self.paquetes[self.ruta+nombre]

    def does_asset_exist(self,ruta):
        return ruta in self.paquetes

    def does_directory_exist(self,ruta):
        return ruta+'/'==self.ruta

    def crear(self,ruta,nombre,clase):
        clave=ruta+'/'+nombre
        assert clave not in self.paquetes
        self.paquetes[clave]=Propiedades(nombre=nombre,clase=clase)
        return self.paquetes[clave]

    def create_asset(self,nombre,carpeta,clase,fabrica):
        self.actual=self.crear(carpeta,nombre,clase)
        self.actual['pines']={}
        return self.actual

    def import_asset_tasks(self,tareas):
        for t in tareas:
            assert t['automated'] and not t['save'] and not t['replace_existing']
            fichero=Path(t['filename'])
            assert fichero.suffix=='.png' and fichero.is_file()
            if self.fallo!=fichero.stem:self.crear(t['destination_path'],fichero.stem,'imagen')

    def save_loaded_asset(self,objeto,solo_modificados):
        assert not solo_modificados
        self.guardados.append(objeto['nombre'])
        return self.fallo!='guardar '+objeto['nombre']

    def create_material_expression(self,material,clase,x,y):
        assert material is self.actual
        return Propiedades(clase=clase)

    def connect_material_expressions(self,nodo,pin,destino,entrada):
        destino[entrada]=nodo,pin
        return True

    def connect_material_property(self,nodo,pin,salida):
        self.actual['pines'][salida]=nodo,pin
        return self.fallo!=self.actual['nombre']+' '+salida

    def recompile_material(self,material):
        assert material is self.actual and material['two_sided']
        assert set(material['pines'])=={'MP_ROUGHNESS','MP_NORMAL','MP_BASE_COLOR'}

def comprobar():
    e=Editor()
    e.iniciar()
    assert len(e.paquetes)==len(e.guardados)==len(set(e.guardados))==50
    for imagen in e.paquetes.values():
        if imagen['clase']!='imagen':continue
        color=imagen['nombre'] in ('T_Adoquin','T_Trigo','T_Canal','T_Jardin','T_Losa','T_Azogue','T_Plaza','T_Tono','T_Calzada','T_Carcel','T_Barbacana')
        normal=imagen['nombre'].endswith('_N')
        borde='TA_CLAMP' if imagen['nombre'].startswith(('T_Trigo','T_Canal','T_Regidor','T_Carcel')) else 'TA_WRAP'
        assert imagen['srgb']==color and imagen['address_x']==imagen['address_y']==borde
        assert imagen['compression_settings']==('TC_NORMALMAP' if normal else 'TC_DEFAULT' if color else 'TC_MASKS')
        if color:assert not imagen['compression_no_alpha']
        if normal:assert not imagen['flip_green_channel']
    for nombre in ('P01','P05','T01','T02','ES01','Losa','Azogue','Plaza'):
        p=e.existe('M_Canal_ES01' if nombre=='ES01' else 'M_Losas_'+nombre if nombre in ('T01','T02') else 'M_Adoquin_'+nombre)['pines']
        color={'ES01':'T_Canal','T01':'T_Trigo','T02':'T_Carcel'}.get(nombre,'T_Adoquin')
        normal=color+'_N' if nombre in ('ES01','T01','T02') else 'T_Adoquin_'+nombre+'_N'
        if nombre in ('Losa','Azogue','Plaza'):color,normal='T_'+nombre,'T_'+nombre+'_N'
        base,pin=p['MP_BASE_COLOR']
        assert base['texture'] is e.existe(color) and base['sampler_type']=='SAMPLERTYPE_COLOR' and pin=='RGB'
        assert p['MP_ROUGHNESS'][0] is base and p['MP_ROUGHNESS'][1]=='A'
        n,pin=p['MP_NORMAL']
        assert n['texture'] is e.existe(normal) and pin=='RGB'
        assert n['sampler_type']=='SAMPLERTYPE_NORMAL'
        suma=base['UVs'][0]
        assert suma['clase']=='suma' and n['UVs'][0] is suma
        assert suma['A'][0]['coordinate_index']==1 and suma['B'][0]['coordinate_index']==2
    for material,textura in (('M_Tono_LF02','T_Tono'),('M_Calzada','T_Calzada'),('M_Adoquin_BA01','T_Barbacana')):
        p=e.existe(material)['pines']
        peso=p['MP_BASE_COLOR'][0]['Alpha']
        assert peso[0]['clase']=='vertice' and peso[1]=='A'
        assert all(n['clase']=='mezcla' and pin=='' and n['Alpha']==peso for n,pin in p.values())
        base=p['MP_BASE_COLOR'][0]
        assert base['A'][0]['constant']==tuple(((v/255.+.055)/1.055)**2.4 for v in (136,134,123))+(1.,)
        pigmento=base['B'][0]
        assert pigmento['clase']=='multiplicar' and pigmento['A'][0] is peso[0]
        assert pigmento['B'][0]['texture'] is e.existe(textura) and pigmento['B'][1]=='RGB'
        rugoso=p['MP_ROUGHNESS'][0]
        assert rugoso['A'][0]['r']==.88 and rugoso['B']==(pigmento['B'][0],'A')
        n=p['MP_NORMAL'][0]
        assert n['A'][0]['constant']==(0.,0.,1.,1.) and n['B'][0]['texture'] is e.existe(textura+'_N')
        assert n['B'][1]=='RGB' and n['B'][0]['UVs'][0] is pigmento['B'][0]['UVs'][0]
    p=e.existe('M_Caliza')['pines']
    assert p['MP_NORMAL'][0]['texture'] is e.existe('T_Caliza_N')
    assert p['MP_ROUGHNESS'][0]['r']==.90
    assert p['MP_BASE_COLOR'][0]['B'][0]['texture'] is e.existe('T_Caliza')
    p=e.existe('M_Enrasada')['pines']
    assert p['MP_NORMAL'][0]['texture'] is e.existe('T_Enrasada_N')
    n=p['MP_BASE_COLOR'][0]
    assert n['B'][0]['r']==1.12 and n['A'][0]['B'][0]['texture'] is e.existe('T_Enrasada')
    assert n['A'][0]['A'][0]['clase']=='vertice'
    for nombre in ('Caliza','Enrasada','Muro','Jardin','Regidor','Torreones'):
        p=e.existe('M_'+nombre)['pines']
        base=p['MP_BASE_COLOR'][0]
        assert p['MP_ROUGHNESS'][0]['r']==(.96 if nombre=='Jardin' else .94 if nombre=='Muro' else .90)
        assert p['MP_NORMAL'][0]['texture'] is e.existe('T_'+nombre+'_N')
        if nombre in ('Enrasada','Jardin'):
            assert base['B'][0]['r']==(1.2 if nombre=='Jardin' else 1.12)
            base=base['A'][0]
        assert base['B'][0]['texture'] is e.existe('T_'+nombre)
        assert base['A'][0]['clase']=='vertice'
        suma=base['B'][0]['UVs'][0]
        assert suma['clase']=='suma' and suma is p['MP_NORMAL'][0]['UVs'][0]
        assert suma['A'][0]['coordinate_index']==1 and suma['B'][0]['coordinate_index']==2
    e.existe('M_Adoquin_P01')['two_sided']=False
    e.existe('T_Adoquin')['address_y']='EDICION'
    e.iniciar()
    assert len(e.guardados)==50 and not e.existe('M_Adoquin_P01')['two_sided']
    assert e.existe('T_Adoquin')['address_y']=='EDICION'
    fallos=['T_Adoquin','T_Adoquin_P01_N','T_Adoquin_P05_N','guardar M_Adoquin_P01','guardar T_Adoquin',
            'guardar T_Adoquin_P05_N','M_Adoquin_P05 MP_ROUGHNESS','M_Adoquin_P01 MP_BASE_COLOR',
            'M_Adoquin_P01 MP_NORMAL','T_Caliza','guardar M_Caliza','T_Trigo_N',
            'M_Losas_T01 MP_ROUGHNESS','guardar T_Trigo','guardar M_Losas_T01','T_Enrasada',
            'T_Enrasada_N','M_Enrasada MP_BASE_COLOR', 'guardar M_Enrasada',
            'T_Muro','T_Muro_N','M_Muro MP_ROUGHNESS','guardar M_Muro',
            'T_Canal','T_Canal_N','guardar M_Canal_ES01','M_Canal_ES01 MP_NORMAL',
            'T_Jardin','T_Jardin_N','guardar M_Jardin','M_Jardin MP_ROUGHNESS',
            'T_Losa','T_Azogue_N','guardar M_Adoquin_Plaza','M_Adoquin_Losa MP_NORMAL',
            'M_Adoquin_Plaza MP_BASE_COLOR','M_Adoquin_Azogue MP_ROUGHNESS',
            'T_Tono','T_Tono_N','guardar M_Tono_LF02','M_Tono_LF02 MP_NORMAL','M_Tono_LF02 MP_BASE_COLOR',
            'T_Calzada','T_Calzada_N','guardar M_Calzada','M_Calzada MP_ROUGHNESS',
            'T_Regidor','T_Regidor_N','guardar M_Regidor','M_Regidor MP_NORMAL',
            'T_Torreones','T_Torreones_N','guardar M_Torreones','M_Torreones MP_BASE_COLOR',
            'T_Carcel','T_Carcel_N','guardar M_Losas_T02','M_Losas_T02 MP_ROUGHNESS',
            'T_Barbacana','T_Barbacana_N','guardar M_Adoquin_BA01','M_Adoquin_BA01 MP_NORMAL']
    for caso in fallos:
        try:Editor(caso).iniciar()
        except RuntimeError:continue
        raise AssertionError('No se detectó '+caso)
    print(f'65 OK  Materiales · 33 texturas, 17 grafos, preservación de cambios y {len(fallos)} errores. Editor simulado.')

if __name__=='__main__':comprobar()
