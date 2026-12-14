# Bajo los soportales de la Plaza de España

[Abrir el comparador sin conexión](Comparar.html) · [Examinar la salida del 19](Comparar.html#19-2) · [Comprobar la parte 0829](Comparar.html#7-1) · [Inventario de portales](../LEEME.md)

En la simulación, Elvira cruza por diez de los doce huecos entre pilares. En el número 7, la huella catastral de la parte 0829 sigue cerrada. El hueco de su arco es visible desde la plaza, pero faltan cotas bajo él para abrir una ruta. En el 19 se ha corregido una obstrucción de cámara por la pared posterior.

Todos los anchos, alturas y recorridos citados se refieren a modelos de ensayo. Las dimensiones de la carpintería, los apoyos y los arcos requieren medición en campo. Estos controles no evalúan la accesibilidad peatonal de la villa.

## Qué se midió

Se inspeccionaron cuatro archivos GLB de [Referencias](../../../Referencias/LEEME.md), Soportales, Sur18, Sur19 y Sur24. En cada uno se separaron las bases visibles, las columnas y las piezas próximas a la rasante mediante conectividad de sus triángulos. Los contornos físicos se contrastaron con sus prismas de colisión y con las partes del Catastro, con origen local ETRS89, UTM 30N, Este 437 250, Norte 4 572 050 y Z 900 m.

| Galería | Huecos | Ecos de suelo bajo la zona de estudio | Resultado |
|---|---:|---:|---|
| España 5 | 3 | 0 | Se cruzan. Pendiente de medir el desnivel hacia el fondo |
| España 6 | 2 | 0 | Se cruzan. Comparte el primer apoyo con el 5 |
| España 7 | 2 | 0 | Colisión cerrada en los dos arcos de 0829 |
| España 18 | 2 | 18 | Se cruzan. Los ecos están a 1,45 m o más del fondo |
| España 19 | 2 | 6 | Se cruzan. El primer apoyo cierra también la galería anterior. Los ecos están a 2,10 m o más del fondo |
| España 20 | 1 | 0 | Se cruza. Suelo pendiente de confirmación |

Los [16 apoyos](Pilares.csv) incluyen tramos casi contiguos de inmuebles distintos. Entre los números 6 y 7 hay unos 16 cm de separación entre basas. Entre 19 y 20 son apenas 5 mm y los prismas se solapan en unos 21,5 cm². Esos dos intersticios no ofrecen otro paso. En el norte sobresalen esquinas del pie entre 47 y 65 mm respecto a la colisión simplificada. La punta de varios arranques situados bajo la línea de basa alcanza entre 44 y 58 mm sobre el terreno interpolado. Se mantienen los prismas, incluidos los de las esquinas tocadas por las huellas 0834 y 0756. [Control geométrico de piezas](Pilares.json)

Las [luces y gálibos](Luces.csv) se calcularon moviendo un disco de radio 0,275 m bajo los intradoses, entre 0,75 m antes y 0,80 m después de la línea de centros. El muestreo tiene un paso de 12,5 mm. Se exige una altura de 1,84 m en el área ocupada por el cuerpo. El intervalo útil recogido corresponde a la mayor banda continua de posiciones admisibles del centro. Se ensayaron además movimientos reales del controlador.

## Suelo no observado y visibilidad

Los [64,042 m² bajo los vuelos del 5 al 7](../../../Referencias/Soportales_sin_suelo_observado.json) incluyen 257 nodos interpolados y ningún retorno de clase 2. Los 22,026 m² de la 0829 contienen 87 de esos nodos. El [ensayo de sensibilidad](Sensibilidad.csv) sustituye solo en cálculo la rasante por los percentiles 5, 50 y 95 de 47 puntos de suelo exterior, con cotas locales de 77,715, 78,546 y 79,146 m. En el primer arco se obtienen gálibos de 3,563, 2,732 y 2,132 m. Aun quedando espacio vertical, los escalones, encuentros y accesos al fondo podrían impedir el paso. Se conserva la colisión de la parte completa.

La [lectura del quiosco y las gradas](../../../Referencias/Quiosco/LEEME.md) recoge cuatro contrahuellas probables cerca del 5. Hay obras documentadas en 2026. No se trasladan sus cotas al número 7. La fuente periodística previa al vallado se cita con el crédito «Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda».

El [ensayo visual](Visibilidad.json) midió las intersecciones de cada boca con las vistas del recorrido y con giros hacia los soportales a 960 × 540. El 5-1 ocupa hasta 577 píxeles en I25. El 6-2 apenas aparece desde Banco_norte. El 7 queda fuera de las muestras útiles de esta ruta. Los números 18 y 19 se aprecian mejor al girarse hacia el sur. El comparador permite elegir cada hueco y leer la mejor vista de cada familia. Los valores están ligados a las poses muestreadas.

La [vista C114](../../Capturas/Piloto_C114.png) se toma desde el soportal del 18. El [apoyo junto al fondo](../../../Referencias/Sur18/Pie0762.json) es una hipótesis sobre una franja sin ecos de suelo cercanos al umbral. El control de [interpolación en las 528 caras](Umbral18.json) compara 2.112 puntos interiores. La discrepancia máxima entre el cálculo a partir de las caras y la consulta desde el guion de gálibos es menor de una millonésima de metro. Para el ojo de Blender y el cálculo de terreno la diferencia es de 0,003 mm. Se mide la coincidencia entre implementaciones. La pendiente real hacia el umbral necesita comprobación independiente.

## Cruce, salida y reapertura de partidas

[Pasos19.json](Pasos19.json) registra 96 intentos previstos. Ocho se omiten por arrancar dentro del recinto cerrado. De los 88 ejecutados, 80 llegan al otro lado y ocho se detienen en el 7. Las 4 696 actualizaciones usan el movimiento y cámara de Three.js a paso fijo de 60 Hz. Una comprobación geométrica independiente en [Marcha.json](Marcha.json) solicita el tramo entero de una vez. En el 6-1 subdividirlo en avances de 9 cm produce rechazo por la pendiente puntual, del orden del 116 %. En marcha y carrera a 60 Hz el salto vertical por cuadro queda en 7,4 cm o menos en los cruces válidos. Es un indicio de interpolación dudosa.

En España 19, la geometría de madera y rejería sobresale hasta 31,8 cm del fondo de Catastro. [Diez prismas](Cierre19.json) incorporados al [mobiliario de Sur19](../../../Referencias/mobiliario_sur19.json) cubren 1,990 m², con separación de al menos 1,576 m a los tres soportes. Se comprobaron [3 606 vértices](Medida19.json). Se mantienen las tres colisiones anteriores y la huella de edificio. Los 2 348 segmentos desde los ojos hasta la cámara de tercera persona se cotejaron con los triángulos de los cuatro GLB. Había [145 obstrucciones](Pasos.json) antes de la corrección. Después no quedó ninguna en la muestra. Los [120 recorridos longitudinales](Largos19.json) a 0,65, 1 y 1,25 m del fondo sumaron 22 248 cuadros y 11 124 rayos sin obstrucción.

El [par de vistas de cada salida](Encuadres.json) mantiene mallas y luz. En el cuadro 29 del paso 19-2, la intersección axial pasó de 1,857 cm a 4,12 m. La malla a menos de 5,2 cm del objetivo puede no dibujarse por el recorte de cámara. La comprobación de intersecciones incluye ese intervalo.

Al añadir las diez colisiones se clasificaron [1 188 posiciones de muestra](Guardados_10.json) que requerían corrección. La prueba inicial de [425 parejas en los límites](Extremos_anterior.json) encontró 130 solapes y 47 excesos de longitud de ramal. El [rescate localizado](../../../../PrototipoWeb/recuperarSoportal.js) ajusta Elvira, la mula o la orientación de la testera al migrar partidas anteriores. Se mantienen la versión de referencia, el inventario y el estado de la misión.

Se probaron [4 923 parejas con ramal](Extremos_10.json), [4 923 sin atar](Sueltos_10.json) y [3 612 con el hocico a un milímetro del límite de contacto](Testera_10.json). Cada caso prepara un estado válido en el plano anterior, lo migra, crea el mundo, vuelve a guardar y recarga. Ningún cuerpo quedó solapado, se mantuvieron estado de misión y distancias válidas, y la siguiente apertura devolvió la misma posición. La corrección máxima observada es de 35 cm por personaje en las dos primeras series y 46,10 cm en la tercera. La validación corresponde a estas muestras.

El último control parte de guardados del plano 6, anteriores al cierre del fondo, y los abre directamente en el plano 10. Se conservan los ensayos de los planos 7, 8 y 9. Ninguna de las 13 458 parejas en las tres series de borde del plano 10 presenta incidencias de reapertura, pérdida de misión o solape final. La tercera serie fuerza el hocico al límite de contacto y requiere la mayor corrección.

## Reproducción

Ejecutar desde Arte/Geometria después de construir el estudio y su inventario. Se necesitan Python con NumPy, Shapely y SciPy, el NPZ del recorte central del vuelo con x, y, z, c en el sistema local, Node.js, Blender 4.3.2 y, para la comprobación final, Chromium con Playwright.

```sh
python3 Portales/Soportales/pies.py
python3 Portales/Soportales/fondo.py
python3 Portales/Soportales/luces.py RUTA_NUBE.npz
python3 Portales/Soportales/sensibilidad.py
node Portales/Soportales/marcha.mjs
python3 Portales/Soportales/pasos.py
python3 Portales/Soportales/pasos.py --fondo
python3 Portales/Soportales/pasos.py --larga
python3 Portales/Soportales/pasos.py --larga --fondo
python3 Portales/Soportales/vistas.py
python3 Portales/Soportales/umbral18.py
node Portales/Soportales/guardados.mjs --amplia
node Portales/Soportales/bordes.mjs --amplia
node Portales/Soportales/bordes.mjs --amplia --testera
node Portales/Soportales/bordes.mjs --amplia --sueltos
blender -b Estudio_Sepulveda.blend -t 2 --python-exit-code 1 -P Portales/Soportales/encuadre.py
python3 Portales/Soportales/panel.py RUTA_NUBE.npz
python3 Portales/Soportales/prueba_panel.py
```

[Control del comparador](Control_panel.json) en 1280 × 900 y 390 × 850. Anterior_7.json, Guardados_6.json y Extremos_anterior.json documentan revisiones conservadas del motor y no se sobrescriben con estas órdenes.

Fuentes de geometría y restricciones en [Geometría](../../../../Docs/Geometria.md). Datos derivados de Catastro INSPIRE 40227, sin carácter oficial. Obra derivada del LiDAR PNOA de 13/09/2025, IGN, Junta de Castilla y León e ITACyL, CC BY 4.0 scne.es. Ejes © colaboradores de OpenStreetMap, ODbL. En los alzados se usan observaciones exteriores y, para contraste de la Plaza, material de Luis Rogelio HM bajo CC BY-SA 4.0 documentado en [Referencias](../../../Referencias/LEEME.md). No se incluyen reproducciones de consultas catastrales.
