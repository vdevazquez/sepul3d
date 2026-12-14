# SEPÚLVEDA — EL PESO DEL AGUA

**Hito 07 · Las dos alturas de Alfonso VI y los tejados de la villa**

**[Descargar la visita libre · 12,58 MB](Jugar/Visitar.zip)**  ·   [Ampliación HD · 11,66 MB](Jugar/Sepulveda.zip)  ·   [Controles](PrototipoWeb/VISITAR.txt)  ·   [Estado del modelo](Docs/Villa.md)

![El Castillo, la Barbacana y las pasarelas de Alfonso VI con los tejados orientados por pendiente](Docs/Capturas/Villa/BarbacanaAire.jpg)

## Primera visita

En GitHub, abre [Visitar.zip](Jugar/Visitar.zip) y pulsa **Download raw file**. Extrae el ZIP y abre **Visitar.html** en un navegador de escritorio con WebGL 2. La visita funciona sin conexión, sin personajes ni guardados.

1. Pulsa **1** para ver la villa desde arriba. **0** te acerca al casco.
2. Pulsa **2** y después **V**. Estás en la Plaza del Trigo. Arrastra para mirar, usa **WASD** para caminar y **Mayús** para acelerar.
3. Pulsa **V** otra vez para elevarte sobre ese punto. Gira con el botón derecho y mueve la rueda para acercarte.
4. Abre **L**, escribe **castron** y pulsa **Intro**. Con **V** y **W** recorrerás la plaza entre las dos hileras de casas. Prueba también **La Peña**, **Figón** y **Campo de la Virgen**.
5. Busca **Paso inferior**. Con **V** y **W** pasas bajo las pasarelas de Alfonso VI. Vuelve a **L**, busca **Acceso 7** y repite para subir por una de ellas. Con **S** regresas. Para cambiar de acera, busca **Acceso 4**.

| Desde la calle de Alfonso VI | Desde el nivel inferior |
|---|---|
| ![Vista de las pasarelas de Alfonso VI en la visita](Docs/Capturas/Villa/Ortigales22Vuelo.jpg) | ![Desde Ortigales en el navegador](Docs/Capturas/Villa/Ortigales23Inferior.jpg) |

**Para mayor resolución**, descarga también [Sepulveda.zip](Jugar/Sepulveda.zip). Extrae este segundo archivo, abre **Ampliar.html** en Chrome o Edge de escritorio y elige el primer ZIP, **Visitar.zip**, o el **Visitar.html** que contiene. Guarda **Visitar_HD.html**. En adelante basta con abrirlo. La ampliación comprueba las huellas SHA-256 en tu equipo. Los dos ZIP deben corresponder al mismo hito.

**La historia sigue disponible por separado.** La misma pantalla permite guardar **Jugar.html** con los controles de mapa actualizados. La visita libre se puede abrir desde allí con **G**. [Controles del juego](PrototipoWeb/JUGAR.txt) · [Los dos sacos](Docs/Mision.md) · [Pruebas anteriores](Docs/Pruebas.md).

## Orientarse

| Acción | Control |
|---|---|
| Mapa y búsqueda | **M** abre el mapa. **L** abre lugares y calles. **Esc** vuelve atrás |
| Señalar una posición | En el mapa, clic derecho o **F**. La distancia es en línea recta |
| Encuadre aéreo | **C** alterna entre perspectiva y vista cenital. **N** orienta al norte de cuadrícula |
| Recorrido de las plazas | **2** Trigo · **3** España · **4** Barbacana · **5** Azogue · **6** Museo |
| Cuesta y puntos altos | **7** Subida El Salvador · **8** Iglesia · **9** Castillo y Reloj |
| Consultar el modelo | Haz clic en un punto en vuelo. Cambia entre modelo, avance y ortofoto |
| Interfaz y luz | **U** etiquetas · **X** imagen limpia · **H** ayuda · icono del sol para luz, árboles, coches y paisaje |

![Plano de Sepúlveda en la visita libre](Docs/Capturas/Villa/Mapa.jpg)

## Qué reproduce la maqueta

El [contraste de la copia en Blender con el visor](Arte/Geometria/control_blender.json) cubre **1.123 partes catastrales**, 7.809 vértices en planta, 90.000 nodos de relieve y 186 ejes dibujados. Un edificio puede ocupar varias partes. Se trabaja a escala 1:1 sobre ETRS89 / UTM 30N, EPSG 25830, con origen E 437250, N 4572050, cota 900 m. Blender usa este, norte y altura en metros. Unreal usa norte, este y altura en centímetros. Las comprobaciones de transferencia entre formatos se distinguen del error respecto a la calle.

El ámbito de detalle mide unos 1,5 km de lado. Alrededor continúa el relieve hasta unos 5 km de lado. La versión HD usa la ortofoto a 25 cm por píxel en la villa. La ligera usa 1 m por píxel y conserva el recorte central de 25 cm. El relieve, las mallas y el control son comunes.

| Sector | Qué se puede comprobar | Pendiente |
|---|---|---|
| [Trigo](Docs/Capturas/Villa/Trigo.jpg) y [España](Docs/Capturas/Villa/Espana.jpg) | Ayuntamiento, cárcel, soportales, Castillo, balcones y pavimentos | Texturas de fachadas, plantas bajas, terrazas, rasantes ocultas y obras recientes |
| [Barbacana](Docs/Capturas/Villa/Barbacana.jpg) y [Azogue](Docs/Capturas/Villa/Azogue.jpg) | Eje de Barbacana de 94,81 m y paso hacia el Museo | Medida de las jambas y del encuentro con el suelo. En la maqueta de origen la parte 0591 cierra el paso |
| [Subida El Salvador](Docs/Capturas/Villa/Subida.jpg) | Eje de 92,83 m con un desnivel estimado de 20,89 m | Recuento de los 46 peldaños indicados por OSM y medición de cantos y descansillos |
| [San Bartolomé](Docs/Capturas/Villa/Figon.jpg) | Dos niveles de calle, pretil, Figón y giro hacia La Picota | Sur de la manzana, colores recientes y accesos |
| [La Peña](Docs/Capturas/Villa/EscaleraPie.jpg) y [Castrón](Docs/Capturas/Villa/CastronVuelo.jpg) | Galería, campanario, cubiertas, cruz del paseo, escalera, rampa y cuatro portales | Testeros, traseras, acabados, cambios recientes y cotas de los peldaños |
| [Plaza de Ortigales](Docs/Capturas/Villa/Ortigales21Pie.jpg) y [El Vado](Docs/Capturas/Villa/Ortigales28Pie.jpg) | Calle inferior, rampa, once pasos elevados, farolas y arbolado | Medir la anchura libre de los pasos, contar los escalones y confirmar el acabado de los portales |
| [Alfonso VI 2, 4 y 6](Docs/Capturas/Villa/Alfonso29Pie.jpg) | Piedra y arcos, escalera sobre el patio, pretil y taller en la cuesta | Traseras de la Barbacana, desagües y sección real del portón |

**La reproducción edificio a edificio sigue en curso.** El registro de la visita distingue 173 tramos de fachada aproximados y 2.729 pendientes. Ninguno está validado por completo en calle. Un tramo de fachada puede cubrir solo parte de una casa. En zonas sin referencias se mantienen volúmenes provisionales. El mapa de avance ayuda a localizarlos.

El modelo incluye [397 cubiertas exteriores con faldones diferenciados](Arte/Villa/Faldones/Resumen.json) y [248 paños con la teja orientada en 35 modelos del centro](Arte/Villa/Canales/Estudio.json). La comparación entre vuelos y la prueba de caminar por cada nivel se detallan en [el informe](Docs/Villa.md).

[Registro de pruebas del hito 07](Docs/Villa.md) · [Contraste geométrico del centro](Docs/Geometria.md) · [Fuentes](Docs/Fuentes.md) · [Visor de la nube](Datos/Inspeccion.zip) · [Cuaderno de El Salvador](Arte/Subida/Campo.pdf)

## Abrir el proyecto

Descarga y extrae el repositorio completo. Conserva los nombres de las carpetas y todas las partes numeradas. En Windows es preferible una ruta corta. El [restaurador](Herramientas/restaurar.py) requiere Python 3.11 o posterior. Comprueba los archivos y conserva las copias locales que se hayan modificado.

| Objetivo | Procedimiento desde la raíz |
|---|---|
| [Blender 4.3](Blender/LEEME.md) | En Windows abre `Blender\Montar_Villa.cmd`. Abre `Blender/Sepulveda_Villa/Arte/Villa/Estudio_Villa.blend`. En otros sistemas usa `python Herramientas/restaurar.py --web --blender` y abre `Arte/Villa/Estudio_Villa.blend` |
| Three.js | `python Herramientas/restaurar.py --web`. Abre `PrototipoWeb/Visitar.html` o `PrototipoWeb/Jugar.html`. Ambos contienen la versión HD |
| [Unreal Engine 5.5](Docs/Unreal.md) | En Windows abre `Unreal\Reunir.cmd` y trabaja en `Unreal/Editor/Sepulveda`. También se puede restaurar con `python Herramientas/restaurar.py --unreal` |
| Todas las fuentes y evidencias | `python Herramientas/restaurar.py --todo` y después `python Herramientas/restaurar.py --todo --verificar`. Los visores de taller necesitan sus imágenes contiguas |
| Verificación | `python Pruebas/hito.py` tras restaurar el grupo web. Hay [opciones para repetir las pruebas](Docs/Villa.md) de movimiento, recompilación, Blender, navegador y C++ |

![Ortigales y la calle alta en el montaje de Blender](Docs/Capturas/Villa/V22.png)

La versión jugable de estas imágenes se ejecuta en Three.js. El proyecto de **Unreal Engine 5.5** incluye C++, datos, controles de entrada y scripts para preparar el editor. El lote incorpora la geometría de ambas aceras, La Peña, el Castrón y el Figón. Se comprobaron sus fuentes y se ejecutaron pruebas del núcleo portátil. La ampliación territorial y la vista libre están más avanzadas en el navegador y en Blender. Faltan la compilación con el editor, la creación de mapas y Blueprints, las pruebas de iluminación, colisiones y rendimiento en GPU y el empaquetado para Windows.

[Recursos](Datos/Recursos.json) · [Entorno](Docs/Entorno.md) · [Controles nativos](Pruebas/UE/resultados.txt) · [Licencias y atribución](LICENCIAS.md) · [Prioridades](SIGUIENTE.md) · [Hito 06](https://github.com/vdevazquez/sepul3d/tree/cdfcbd14d125938a50245ea5b9e246bd6ad7b2a7) · [Hito 05](https://github.com/vdevazquez/sepul3d/tree/74e47cbfce227f9ff6b97aae701e9efa92e003ba)

Obra derivada de productos del IGN y del SCNE, PNOA, LiDAR, MDT05 y MDT25 bajo CC BY 4.0. © Junta de Castilla y León / ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, datos transformados sin carácter oficial. © [Colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Fotografías, autores, fechas y condiciones individuales en el [registro](Arte/Referencias/Fotografias.csv).
