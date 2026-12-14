"""Paquete de campo validado con los datos del juego."""
import zipfile,json,hashlib,sys
from pathlib import Path
src=Path(__file__).resolve().parents[1]
c=src/'Arte/Callejero'
dest=Path(sys.argv[1])
dest.parent.mkdir(exist_ok=True,parents=True)
sig=json.loads((c/'SIG.json').read_text(encoding='utf-8'))
ctrl=json.loads((c/'Comprobacion.json').read_text(encoding='utf-8'))
pruebas=src/'Pruebas/Web/Fachadas'/sys.argv[2]/'Campo/control.json'
def firma(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for a in sig['archivos']:assert firma(c/a['nombre'])==a['sha256']
assert firma(src/'Arte/Geometria/Frentes.csv')==ctrl['registro_sha256']
assert firma(c/'Fachadas.html')==json.loads(pruebas.read_text())['documento_sha256']
for f,h in ctrl['fuentes'].items():assert firma(src/f)==h
with zipfile.ZipFile(dest,'w')as z:
    def agregar(path,data):
        h=zipfile.ZipInfo(path,(2026,12,14,0,0,0))
        h.create_system=3;h.external_attr=0o100644<<16
        z.writestr(h,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    for n in ('Fachadas.html','LEEME.md','Sepulveda.gpkg','Vias_OSM.gpkg','SIG.json','Comprobacion.json'):
        agregar(n,(c/n).read_bytes())
    for n in ('Frentes.csv','Tomas.csv','Vias_candidatas_OSM.csv','Visibilidad.csv'):
        agregar(n,(src/'Arte/Geometria'/n).read_bytes())
    agregar('Prueba_navegador.json',pruebas.read_bytes())
    agregar('ABRIR.txt',('SEPÚLVEDA — EL PESO DEL AGUA\n\nExtrae la carpeta antes de abrir Fachadas.html en un navegador. En móvil, ábrelo con un navegador que permita ejecutar archivos HTML locales. No se envían notas ni coordenadas a ningún servidor. Guarda las notas con Guardar ficha JSON antes de recargar o cerrar.\n\nPrueba Ayuntamiento, Azogue o F0543-00-004. Los códigos de cámara sirven para localizar las vistas de comparación en la versión del juego con buscador. Los dos GeoPackage son para QGIS. Créditos y pasos en LEEME.md.\n').encode())
with zipfile.ZipFile(dest)as z:
    assert not z.testzip()
    assert z.read('Fachadas.html')==(c/'Fachadas.html').read_bytes()
    print(len(z.namelist()),dest,dest.stat().st_size,firma(dest))
