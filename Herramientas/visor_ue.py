"""Cuaderno de los binarios de geometría, sin el editor."""
from pathlib import Path
import sys,zipfile,hashlib
raiz=Path(__file__).resolve().parents[1]
src=raiz/'Pruebas/UE'
dest=Path(sys.argv[1])
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
    for s in ['Visibilidad.html','Visibilidad.csv','Visibilidad.json','PruebaVisor.json','Inventario.md']:
        z.write(src/s,s)
    for s in ['Fuentes.md','Unreal.md']:z.write(raiz/'Docs'/s,s)
    z.write(raiz/'Content/Datos/Creditos.txt','Creditos.txt')
    z.writestr('ABRIR.txt',"""SEPÚLVEDA — EL PESO DEL AGUA

Extrae la carpeta completa y abre Visibilidad.html con un navegador moderno.
No requiere red, instalación del motor ni una tarjeta gráfica dedicada.
Selecciona una cámara. Desplaza la división para alternar masas y ensayo.
Con el ratón o con las flechas, elige un punto y mira a qué distancia queda cada superficie en esa dirección.
La profundidad es axial, no una distancia a pie ni una lectura topográfica.

C73 y C74 · esquina de los números 7 y 8 de la Plaza del Trigo.
C75 · el cambio de rasante ante la Casa Consistorial.
C77 · detente en la muestra 149, 60 para ver la parte alta del Teatro desde Barbacana.

La aplicación dibuja los resultados de una prueba de triángulos en C++ portátil.
Se han usado los datos preparados para el proyecto de Unreal Engine 5.
El editor y el cliente de Unreal no se han ejecutado. Los colores identifican piezas.
El informe y los créditos se pueden leer en la misma carpeta.
Los enlaces de documentación a los programas y datos completos son relativos al repositorio de desarrollo.
""")
with zipfile.ZipFile(dest)as z:
    assert not z.testzip()
    assert z.read('Visibilidad.html')==(src/'Visibilidad.html').read_bytes()
print(dest,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
