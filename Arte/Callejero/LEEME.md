# Sepúlveda de hoy · Fichas de calle

Abre **Fachadas.html** en un navegador tras descomprimir la carpeta. Funciona sin internet. Permite buscar una parte catastral, leer la evidencia disponible, alternar entre dos ortofotos y tomar notas vinculadas a la arista correcta.

## Una prueba al pie del Ayuntamiento

1. Escribe **Ayuntamiento** o **0551**. El primer término selecciona el tramo F0551-00-001. Con el número puedes pasar también a la fachada contigua de la misma parte. Cada línea representa una arista en planta.
2. Pulsa **PNOA · jul 2023** y después **PNOA · 2025**. El botón indica la siguiente capa. La etiqueta sobre el mapa identifica la que se está viendo. Comprueba el giro de la calle y la anchura del solar. Un vuelo puede ocultar los bajos bajo el alero o en la sombra. La cobertura de las dos fotografías es de 450 m de lado. Las huellas abarcan una zona mayor.
3. En **Posición y cotas** verás las coordenadas del centro y de los extremos de la arista. El ancho se mide sobre el plano horizontal. La orientación es la normal exterior en grados desde el norte de la cuadrícula. Las cotas del terreno interpoladas justo bajo una fachada sirven de alerta ante desniveles y muros. Para medir el umbral hay que tomar la cota a ambos lados.
4. Si hay un círculo **Toma**, expande **Fotografiar desde la calle**. Es una propuesta geométrica. Comprueba primero que el lugar sea de uso público y seguro. Decide sobre el terreno si tienes una vista mejor. Si puedes, registra hora, dirección, distancia, altura de cámara y una medida de control. Evita rostros, matrículas, nombres particulares e interiores.
5. En **Apuntes de campo** escribe, por ejemplo, qué lado de la puerta mediste. Pulsa **Guardar ficha JSON** antes de recargar o cerrar. El archivo incluye la selección y todos los apuntes de esa sesión. **Abrir apuntes** permite recuperarlos en esta herramienta o desde la próxima versión del juego que incluya el buscador. Al importar, el texto que ya estaba abierto tiene preferencia si dos notas del mismo tramo difieren.

Otros lugares que conviene probar son **Azogue**, **F0542-00-030** en el giro de la antigua Cárcel y **F0543-00-004** para examinar el cambio entre los dos vuelos en el Trigo. Para localizar un tramo sin saber su nombre, borra la búsqueda y toca la línea de fachada. Gira la rueda o separa dos dedos para acercarte. Las flechas mueven el plano cuando tiene el foco. Av Pág y Re Pág cambian de tramo.

## Qué se puede comprobar

El inventario identifica tramos candidatos a dar a la vía pública. Las plantas de Catastro pueden dividir una sola casa en varias partes. Un paño aproximado tiene indicios contrastados y aún puede contener errores de trazado, fecha, material o altura. El estado de verificación lo establece el registro de producción. Las notas nuevas se mantienen aparte. Una calle candidata se deduce de la huella y del eje cercano. Para comprobar un domicilio hay que cotejar la numeración real.

En la versión del juego que incluye esta función se accede con **M → Buscar una fachada** o pulsando una huella en M y eligiendo el tramo más cercano. Los botones C abren el par de vistas de Catastro y ensayo desde la calle. Los F abren una fotografía autorizada y el modelo. Esc regresa a la ficha sin alterar el tiempo de la historia. Las cámaras muestran solo el sector visible desde una posición concreta. La ficha independiente conserva sus códigos para que se puedan anotar en el cuaderno sin cargar los gráficos del juego.

## Archivos geográficos opcionales

Los dos GeoPackage se pueden abrir directamente en QGIS. Su sistema métrico es ETRS89 / UTM 30N, **EPSG:25830**. Origen local del juego en E 437250, N 4572050, cota 900 m. En las capas geográficas se recuperan las coordenadas absolutas. Las latitudes y longitudes de la ficha y del JSON se expresan en grados decimales ETRS89, EPSG:4258. La longitud oeste va en negativo en los datos.

| Archivo | Capas y relación |
|---|---|
| Sepulveda.gpkg | `huellas` conserva los polígonos y patios de Catastro. `frentes` da el ancho sobre planta, los alzados, las observaciones y las vistas por cada arista. Unir por `parte`. `camaras` conserva las perspectivas virtuales de Blender, con Z de la lente y orientación. |
| Vias_OSM.gpkg | `ejes` conserva los trazados orientativos, incluidos los escalonados, túneles y puentes. `candidatas` identifica la relación tentativa con un tramo a través de `id`. `tomas` contiene propuestas prioritarias de visita con el mismo identificador. |
| Frentes.csv y Tomas.csv | Para hoja de cálculo. Abrir en UTF-8 y elegir punto y coma como separador. Mantener el ID textual. |
| Comprobacion.json y SIG.json | Pruebas sobre los datos entregados. Se contrasta la inversa UTM del navegador con PROJ para A, B, el centro y las tomas. Se comprueba el EPSG de cada capa y se comparan todos los vértices y campos tras escribir los GeoPackage. |

La prueba verifica la transferencia de datos. El error numérico de conversión no determina la precisión de las fuentes. El dibujo de una vía cercana no acredita su conexión ni la existencia de un paso a un nivel distinto.

## Créditos

- Dirección General del Catastro, INSPIRE Buildings, municipio catastral 40227, 21 de agosto de 2026. [Información de reutilización](https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf). Obra derivada sin carácter oficial.
- Ejes y nombres de vías © OpenStreetMap contributors. Base de vías y correspondencias ofrecida bajo [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Autoría y derechos](https://www.openstreetmap.org/copyright). Se distribuye por separado de las huellas y el relieve.
- IGN · MDT05, PNOA MA julio 2023 y PNOA LiDAR, ortoimágenes expeditas, tercera cobertura 2025. CC BY 4.0 scne.es. Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.
- Los nombres y fechas de las fotografías de consulta figuran en sus fichas. Este visor de campo contiene ortofotos y citas de procedencia. Las fotografías de calle autorizadas se consultan en el comparador del juego.

## Regeneración en el proyecto completo

Una vez restauradas las fuentes y las dependencias de desarrollo, desde la raíz de Sepulveda se ejecutan estos comandos. El segundo genera el visor independiente. El tercero requiere libproj y el cuarto los módulos de Python de GDAL/OGR.

```sh
python Herramientas/vistas.py
node Herramientas/cuaderno_calles.mjs
python Pruebas/coordenadas.py --guardar
/usr/bin/python3 Arte/Callejero/cartografia.py
python Pruebas/fachadas.py Control --campo
node PrototipoWeb/build.mjs
MESA=1 python Pruebas/fachadas.py Control
```
