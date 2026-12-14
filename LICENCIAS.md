# Inventario de licencias y créditos

Este repositorio privado reúne fuentes de trabajo, datos de procedencias distintas y un prototipo para el autor de SEPÚLVEDA. El acceso al repositorio no concede una licencia general de explotación ni cambia las condiciones de cada obra. Conservar este archivo, los avisos individuales y [las fichas de procedencia](Docs/Fuentes.md) al trasladar los recursos. El uso comercial y la publicación abierta requieren una revisión específica.

## Territorio

| Material y crédito | Uso y condiciones |
|---|---|
| Obra derivada de PNOA MA 2023, [mosaicos PNOA MA consultados en diciembre de 2026](Arte/Referencias/IGN/Villa/Procedencia.json), ortoimagen expedita 2025, MDT05 y MDT25, [IGN y SCNE](https://www.ign.es/web/ign/portal/politica-datos), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Recortes, proyección métrica, cotas, perfiles, terrenos y controles visuales. Los años de vuelo conocidos y la fecha de recuperación se consignan por separado. Los tamaños de píxel del WMS se refieren a las solicitudes. |
| Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es y LiDAR-PNOA-cob2 2017 CC-BY 4.0 scne.es. © Junta de Castilla y León / ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. | Clasificación, recorte, traslado al origen local, reservas de validación e interpolación. Los vuelos del sector son de 2018 y septiembre de 2025. [Datos y fechas de cobertura](Docs/Fuentes.md). No se distribuyen las teselas LAZ. Revisar los productos concretos y condiciones de la coproducción antes de un lanzamiento público. |
| [Dirección General del Catastro, INSPIRE 40227](https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/40/40227-SEPULVEDA/A.ES.SDGC.BU.40227.zip) | Edificios, partes, plantas y comprobación de direcciones. Se transforman las coordenadas y se generan volúmenes y registros de trabajo sin carácter oficial. Las fotos catastrales se excluyen de la entrega. [Aviso legal](https://www.catastro.hacienda.gob.es/ayuda/avisolegal.htm). |
| © [Colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | Tramos, hitos y datos derivados en ficheros diferenciados. El ZIP jugable incluye el recorte en `Datos_OSM`. La copia restaurada conserva `BaseOriginal/Base_Sepulveda/Calles_OSM.json`, `Hitos_OSM.json` y `Arte/Callejero/Vias_OSM.gpkg`. Se incluyen también [atributos](Arte/Calles/Atributos_OSM.json) y [cauces y servicios](Arte/Calles/Cauces_OSM.json). Mantener la atribución y las obligaciones aplicables a las bases derivadas. |
| Maqueta y mapa aportados por el autor | Copia de referencia en el ámbito privado del proyecto. [Créditos de la base](BaseOriginal/Base_Sepulveda/LEEME.md). Se excluyen instrucciones, correspondencia y dossier de trabajo. |

La [nota sobre MapaCyL1](Arte/Subida/MapaCyL1/LEEME.md) describe su condición no comercial. Solo se entrega el código de comprobación opcional con un caso sintético. Se excluyen el mapa y sus resultados privados. También se excluyen los brutos de fuentes consultadas sin licencia de redistribución confirmada.

La [lista de vistas de La Peña](Arte/Villa/LaPena/Referencias.json) identifica a los autores y las licencias de las fotografías consultadas. Los nuevos materiales de caliza, revoco, teja, pavimentos y vegetación se han generado para el estudio. Las referencias métricas y cromáticas no autorizan la publicación de las imágenes de consulta.

Las vistas enlazadas por el Catastro para [Ortigales y el Vado](Arte/Villa/Ortigales/Camaras.json) y [Alfonso VI 2, 4 y 6](Arte/Villa/Pares/Camaras.json) sirvieron para la lectura de los alzados. En el proyecto se conservan puntos de encaje, parámetros de cámara y geometría derivada. Las fotos de consulta quedan fuera de los materiales y de la distribución. Las imágenes de la visita y de Blender muestran la reconstrucción provisional.

## Fotos, archivo y guion

- [Inventario de fotografías](Arte/Referencias/Fotografias.csv). Cada ficha conserva autor, fecha cuando se conoce, página de Wikimedia Commons, condiciones y SHA-256. Se aplican CC0, CC BY o CC BY-SA según la obra. Los cinco originales de referencia del juego mantienen el crédito bajo la fotografía. Los modelos se dibujan con geometría y materiales de ensayo.
- [Accesos de El Salvador](Arte/Subida/Frentes/Bordes/Pavimento/OpticaPuertas/LICENCIAS.md). Inventario adicional de imágenes y condiciones para las mediciones, anotaciones y recortes. Las fotografías originales conservan su licencia. Los estudios que constituyan adaptaciones se rigen por lo indicado en esa ficha.
- Universidad de Valladolid, Biblioteca Histórica de Santa Cruz, U/Bc Ms 158, [registro original](https://uvadoc.uva.es/handle/10324/316), [Public Domain Mark 1.0](https://creativecommons.org/publicdomain/mark/1.0/). [Extracción y procedencia](Arte/Coloma/Manuscrito/LEEME.md) de tres caras del manuscrito. Los folios del lector están identificados por separado de los comentarios.
- Los Fueros de Sepúlveda, edición de 1953, y demás estudios se citan en [Historia](Docs/Historia.md). El pleito, las soluciones y los personajes pertenecen a la ficción. No se incluyen libros digitalizados completos ni metraje o recursos gráficos de otros videojuegos.

## Software y arte

| Recurso | Aviso |
|---|---|
| Barlow Condensed y Manrope | Fuentes WOFF2 con [SIL Open Font License 1.1 de Barlow](PrototipoWeb/Tipografia/BarlowCondensed-OFL.txt) y [de Manrope](PrototipoWeb/Tipografia/Manrope-OFL.txt). Avisos y licencias en los archivos distribuidos. |
| Three.js r170, © 2010–2024 three.js authors | [MIT](PrototipoWeb/THREE-LICENSE.txt). Se empaqueta en el programa de navegador. |
| fzstd 0.1.1, © 2020 Arjun Barrett | [MIT](PrototipoWeb/FZSTD-LICENSE.txt). Restituye los flujos Zstandard en memoria. |
| DejaVu Sans y DejaVu Sans Bold | [Licencia y avisos de la familia](Arte/Subida/Planeamiento/Licencia_DejaVu.txt). Fuentes de las láminas y del estudio de perfil. |
| Blender, Node.js, esbuild, Python, GCC, GDAL, FFmpeg, PowerShell y herramientas científicas | Herramientas externas de producción y prueba. Las [versiones observadas](Docs/Entorno.md) y las dependencias [del prototipo](PrototipoWeb/package-lock.json) permiten preparar un entorno equivalente. |
| Unreal Engine 5 | Instalación independiente sujeta a la [licencia de Epic](https://www.unrealengine.com/eula/unreal). Se entrega código del proyecto, tablas y recursos para la integración. El motor y su contenido de ejemplo quedan fuera. |
| Modelado, texturas de procedimiento, vestuario, sonido generado por síntesis, letras de interfaz y diálogos | Recursos de trabajo del proyecto, con los datos, referencias y licencias individuales ya indicados. La versión jugable no utiliza servicios de generación en línea ni requiere claves. |

## Movimiento humano

Las referencias de marcha, carrera, giro, ascenso y descenso proceden de la [base de captura de movimiento de Carnegie Mellon](http://mocap.cs.cmu.edu/). Permite su inclusión en productos comerciales y prohíbe la reventa directa de los datos, incluso convertidos. Se entregan los métodos de cálculo, identificadores, huellas y mediciones derivadas. Los originales ASF, AMC y C3D y las trayectorias convertidas quedan fuera del repositorio y del juego. Las figuras y su sistema de animación se construyen en el proyecto.

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
