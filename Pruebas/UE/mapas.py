"""Prueba las decisiones de crear_mapas.py con archivos temporales y un editor simulado."""
import ast
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace


fuente = Path(__file__).resolve().parents[2] / 'Content/Python/crear_mapas.py'
arbol = ast.parse(fuente.read_text(encoding='utf-8'), filename=str(fuente))
funciones = {'crear', 'plano', 'preparar_modo', 'preparar_mapas'}
arbol.body = [f for f in arbol.body if isinstance(f, ast.FunctionDef) and f.name in funciones]
codigo = compile(arbol, str(fuente), 'exec')
mapas = ['L_Referencia', 'L_PasoLab', 'L_Subida', 'L_Recursos', 'L_Vacio']


class Propiedades(dict):
    set_editor_property = dict.__setitem__
    get_editor_property = dict.get


class Editor:
    """new_level deja un .umap vacío antes de asignar y guardar el modo."""

    def __init__(self, base, fallo=None):
        self.base = Path(base)
        self.paquetes = {}
        self.clases = {}
        self.guardados = []
        self.avisos = []
        self.actual = None
        self.fallo = fallo
        self.llamadas = []
        editor = SimpleNamespace(
            load_asset=self.paquetes.get, BlueprintFactory=Propiedades, Blueprint=object,
            load_class=lambda _, nombre: None if self.fallo == 'nativa' else nombre,
            BlueprintEditorLibrary=SimpleNamespace(compile_blueprint=lambda obj: self.clases.update({obj: Propiedades()})),
            get_default_object=self.clases.get, get_editor_subsystem=lambda _: self,
            UnrealEditorSubsystem=object, log=lambda _: None, log_warning=self.avisos.append)
        self.espacio = {
            'Path': Path, '__file__': str(self.base/'Content/Python/crear_mapas.py'),
            'biblioteca': self, 'niveles': self, 'herramientas': self, 'unreal': editor}
        exec(codigo, self.espacio)

    def iniciar(self):
        self.espacio['preparar_mapas'](self.espacio['preparar_modo']())

    def does_asset_exist(self, ruta):
        assert ruta.startswith('/Game/Puesta/'), 'La biblioteca de assets no acepta mapas'
        return ruta in self.paquetes

    def does_directory_exist(self, carpeta):
        return True

    def create_asset(self, nombre, carpeta, clase, fabrica):
        assert fabrica.get('parent_class')
        ruta = carpeta+'/'+nombre
        assert ruta not in self.paquetes
        self.paquetes[ruta] = ruta
        return ruta

    def save_loaded_asset(self, obj, solo_modificados):
        assert solo_modificados is False
        self.guardados.append(obj)
        return len(self.guardados) != self.fallo

    def load_blueprint_class(self, ruta):
        return ruta if ruta in self.clases and ruta.split('/')[-1] != self.fallo else None

    def archivo(self, ruta):
        return self.base/'Content/Mapas'/(ruta.split('/')[-1]+'.umap')

    def new_level(self, ruta):
        if self.fallo == 'nuevo':
            return False
        self.actual = self.archivo(ruta)
        assert not self.actual.exists(), 'Se iba a reemplazar un mapa'
        self.actual.touch()
        self.estado = Propiedades()
        self.llamadas.append(ruta)
        return True

    def load_level(self, ruta):
        if self.fallo == 'abrir':
            return False
        self.actual = self.archivo(ruta)
        self.estado = Propiedades(default_game_mode=self.actual.read_text(encoding='utf-8') or None)
        return True

    def get_editor_world(self):
        return None if self.fallo == 'mundo' else self

    def get_world_settings(self):
        return self.estado

    def save_current_level(self):
        if self.fallo == 'guardar':
            return False
        self.actual.write_text(self.estado['default_game_mode'], encoding='utf-8')
        return True


def rechazar(editor):
    try:
        editor.iniciar()
    except RuntimeError:
        return
    raise AssertionError('Se ignoró el fallo '+repr(editor.fallo))


with TemporaryDirectory(prefix='Sepúlveda con espacios ') as temporal:
    editor = Editor(temporal)
    editor.iniciar()
    assert len(editor.guardados) == 3
    assert len(editor.llamadas) == len(mapas)
    modo = '/Game/Puesta/BP_SepulvedaMode'
    for nombre in mapas:
        assert editor.archivo(nombre).read_text(encoding='utf-8') == modo
    assert editor.clases[modo]['default_pawn_class'] == '/Game/Puesta/BP_Elvira'
    editor.clases[modo]['default_pawn_class'] = 'mío'
    editor.archivo('L_Subida').write_text('personalizado', encoding='utf-8')
    editor.iniciar()
    assert len(editor.guardados) == 3 and not editor.avisos
    assert editor.clases[modo]['default_pawn_class'] == 'mío'
    assert editor.archivo('L_Subida').read_text(encoding='utf-8') == 'personalizado'
    assert editor.actual == editor.archivo('L_Referencia')
    editor.fallo = 'abrir'
    rechazar(editor)

fallos = ('nuevo', 'mundo', 'guardar', 'abrir', 'nativa', 'BP_Elvira', 'BP_SepulvedaMode', 1, 2, 3)
for fallo in fallos:
    with TemporaryDirectory() as temporal:
        editor = Editor(temporal, fallo)
        rechazar(editor)
        if fallo == 'guardar':
            editor.fallo = None
            editor.iniciar()
            assert len(editor.avisos) == 1 and 'L_Referencia' in editor.avisos[0]
            assert editor.archivo('L_Referencia').stat().st_size == 0
            assert len(editor.llamadas) == 5

print('59 OK  Doble de editor con cinco mapas y dos Blueprints. Once fallos detectados, '
      'ajustes propios conservados y aviso al abrir un mapa sin modo. Sin ejecutar Unreal.')
