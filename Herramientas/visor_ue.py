"""Paquete independiente de la comparación de mallas de Unreal."""
from pathlib import Path
import zipfile,html,re,hashlib,json,sys
d=Path(__file__).resolve().parents[1]
src=d/'Pruebas/UE'
p=src/'Visibilidad.html'
prueba=json.loads((src/'PruebaVisor.json').read_text(encoding='utf-8'))
assert hashlib.sha256(p.read_bytes()).hexdigest()==prueba['sha256']
c=prueba['vistas']
with zipfile.ZipFile(sys.argv[1],'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    z.writestr('LEEME.txt',f"""SEPÚLVEDA — EL PESO DEL AGUA

Extrae la carpeta completa y abre Visibilidad.html en un navegador de escritorio.
Puedes elegir entre {c} vistas. Busca C100 para el Reloj, C110 para la Cárcel,
C111 a C113 para los adoquines de Barbacana y C114 para el soportal de España 18.
Pulsa P para cambiar de capa. Pulsa las flechas para cambiar de vista.
El puntero indica qué superficie se ve en ese punto y a qué profundidad.

Este visor permite inspeccionar la geometría preparada para el proyecto Unreal Engine 5.
El cálculo se hizo con el lector de mallas y el comparador de Blender. El editor de
Unreal queda pendiente de ejecución. Las distancias son valores de la maqueta.
El ensayo de la Puerta del Azogue sigue abierto a comprobación de campo.

En la carpeta tienes el inventario de modelos, sus huellas de control,
las fuentes de los datos y la prueba del visor en Chromium. En esta copia
se han adaptado los enlaces al contenido del archivo descargable.
""")
    pagina=p.read_text(encoding='utf-8').replace('../../Content/Datos/Creditos.txt','Creditos.txt')
    indice=(src/'Inventario.md').read_text(encoding='utf-8')
    z.writestr('Visibilidad.html',pagina)
    z.writestr('Inventario.md',re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',indice))
    z.write(d/'Content/Datos/Creditos.txt','Creditos.txt')
    z.write(src/'PruebaVisor.json','PruebaVisor.json')
    z.write(src/'Visibilidad.csv','Visibilidad.csv')
with zipfile.ZipFile(sys.argv[1])as z:
    assert z.testzip() is None
    enlaces=[html.unescape(s)for s in re.findall(r'href="([^"]+)"',pagina)]
    assert enlaces and all(s in z.namelist()for s in enlaces)
    print(c,'vistas y',len(enlaces),'enlaces comprobados.',hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
