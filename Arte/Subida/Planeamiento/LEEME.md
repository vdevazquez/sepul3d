# Subida El Salvador · perfil alto y giro bajo el pórtico

**14 de diciembre de 2026.** El motor web incorpora [Perfil_2.json](Perfil_2.json). En una franja de la Subida hay respaldo para cinco cambios de pendiente. Siguen sin medirse las aristas de cada escalón, el inicio y fin de las rampas y el enlace de los dos niveles junto al pórtico. La escalinata recta superior y el giro de la calle inferior conservan su tratamiento anterior.

[Abrir la lámina de Blender](Perfil_2.png) · [Escena de trabajo](Perfil_2.blend) · [Superficie GLB](Perfil_2.glb) · [Ficha A4 para el teléfono o para imprimir](Ficha_perfil.pdf) · [Fuentes públicas y licencias](Fuentes_publicas.md)

![Perfil del terreno con los cinco indicios, diferencias de cota respecto de la malla de partida y muestras de suelo](Perfil_2.png)

En la imagen, el borde dentado corresponde al recorte técnico de la cuadrícula. Los materiales de color indican diferencias de cota. El juego conserva el material de firme de la Subida. Las pequeñas marcas tridimensionales se centran en los retornos, por lo que algunas quedan ocultas bajo la superficie. El modelo GLB de contraste tiene colores y carece de marcas. El archivo utilizado por el motor es el JSON.

## Qué se ha podido resolver

| Elemento | Evidencia y confianza | Decisión |
|---|---|---|
| Cinco cambios en la franja alta | Alta para las variaciones locales en el vuelo de septiembre de 2025. Media para su correspondencia con los bordes de piedra visibles en la serie de 2003. | Modelar un perfil continuo acotado y conservar las otras superficies. Pedir la posición y altura de los cantos en el levantamiento. |
| Canaleta, empedrado, remates laterales y pretiles | Alta en la fotografía F-54 de 2003 y la galería municipal consultada. Pendiente de confirmar continuidad y estado actual. | Conservar el firme de ensayo existente. La documentación apoya el [pretil meridional de la iglesia](../Pretil.md). Los límites laterales de la escalera curva y el murete del templo requieren mediciones por separado. |
| Escalinata recta antes de la galería | Presencia documentada en el catálogo, con unos nueve frentes visibles en 2003. En el vuelo actual hay variaciones sin una separación única identificable. | Conservar el [desembarco resuelto por la nube](../Desembarco.md) y registrar en campo primer y último canto, descansillo y umbral del acceso. |
| Giro lateral de Victoriano de la Serna | Alta para la separación de alturas, documentada por la ficha arqueológica 2 y los retornos aéreos. Baja para la conexión física entre ellas. | Mantener el diagnóstico y los dos niveles. Se descarta crear una diagonal interpolada. |
| Recuento total | La [vía OSM 292662915](https://www.openstreetmap.org/way/292662915) recoge 46 peldaños tras una visita de agosto de 2021. La foto F-54 muestra unos 13–14 bordes del tramo curvo y una escalera recta parcialmente oculta. | Cada fuente cubre una extensión y una fecha diferentes. El total actual y la distribución de los tramos permanecen abiertos. |

[Fuentes públicas](Fuentes_publicas.md) distingue lo que muestran los originales, el acuerdo entre dos revisores y las restricciones de uso. La documentación histórica se consultó para verificar hechos. Los únicos datos con que se calcularon las alturas son los retornos PNOA y la cuadrícula de 2025 del proyecto.

## Cómo localizar el perfil

Origen local en ETRS89 / UTM 30N, EPSG 25830. Sumar **437250, 4572050 y 900 m** a X, Y y Z para obtener este, norte y cota. La longitud S en planta sigue el eje en sentido ascendente desde el Teatro Bretón. La coordenada transversal E mide la distancia positiva hacia la izquierda. En el último segmento ascendente este lado da al suroeste. El eje llega al encuentro superior a S = 92,830 m.

En la [ficha de campo](Ficha_perfil.pdf) se puede contar primero sin ver las hipótesis. La segunda hoja localiza cinco zonas para contrastar, con referencias WGS84 sobre E = 1,15 m. La precisión de un teléfono sirve para localizar el entorno. Para fijar el canto, anotar distancias y altura con una referencia estable. Se pueden usar los nombres de foto de [Campo.html](../Campo.html). La [verificación de la ficha](Verificacion_ficha.json) comprobó 76 campos únicos en dos páginas, sin solapes, con lectura cruzada de los datos sintéticos. Falta probar cada visor de teléfono.

| S desde el Teatro | Variación local estimada | S del 5.º al 95.º percentil en las submuestras | Vuelos con contraste de brillo positivo |
|---|---|---|---|
| 78,55 m | 14,4 cm | 78,55–78,60 m | 5 de 5 |
| 80,55 m | 9,5 cm | 80,50–80,60 m | 4 de 5 |
| 82,55 m | 12,2 cm | 82,50–82,60 m | 3 de 5 |
| 84,50 m | 12,7 cm | 84,50–84,75 m | 3 de 5 |
| 86,60 m | 12,1 cm | 86,45–86,65 m | 5 de 5 |

Las variaciones son incrementos del ajuste antes de mezclarlo con la superficie de partida. No constituyen mediciones de contrahuellas. Los percentiles cuantifican sensibilidad al muestreo local, sin cubrir errores absolutos del vuelo, del eje o del modelo.

## Evidencia estadística

[Tramo_alto.json](Tramo_alto.json) registra la ventana elegida al explorar la nube, de S = 77,50 a 88,25 m y E = 0,10 a 2,20 m. Se usan **112 retornos simples de clase 2** de la pasada 7531. Otros cinco retornos de suelo pertenecientes a pulsos múltiples quedan fuera de la regresión. Una tendencia cuadrática en planta admite incrementos positivos distribuidos en la subida, modelados con funciones de distribución normal acumulada. En cada iteración se busca una posición de ganancia positiva, con paso de 5 cm y separación mínima de 42 cm. El criterio comparativo n·ln(SSE/n) + (6+2k)·ln(n) penaliza posición e incremento. Se ensayan de cero a nueve cambios sin imponer separación regular ni el recuento de OSM.

El ajuste escogió cinco cambios con regularización de 11 cm. El error cuadrático medio en altura, expresado como raíz de la media de errores al cuadrado, baja de 3,43 a 1,89 cm frente a la tendencia cuadrática. En 296 de 300 extracciones de 89 retornos al azar sin reemplazo se seleccionan cinco cambios. En las otras cuatro se seleccionan seis. Los cinco centros reaparecen a menos de 50 cm en las 300 extracciones. Al ocultar metros completos, **la regresión sola pierde capacidad predictiva**, con 4,85 cm frente a 4,50 cm de la tendencia simple. Por ello se controló después la superficie realmente triangulada y se mantuvo parte de la malla original.

Para el contraste con ortofotos se resta una tendencia cuadrática a la media de los tres canales, se asigna cada píxel a la posición candidata más próxima y se compara la banda de ±16 cm con los flancos entre 34 y 68 cm. Se usa el centro georreferenciado de cada píxel, sin búsqueda del mejor desplazamiento. Hay 5, 4, 5, 3 y 3 contrastes positivos en los vuelos de 2014, 2017, 2020, 2023 y 2025 respectivamente. Las sombras, la resolución y la posición del mosaico influyen. Los canales se usaron como contraste, sin desplazar ni añadir geometría.

**Comprobación de la parte central de la calle.** El [cribado](Cribado.json) ensaya 16 ventanas solapadas en tres franjas cada una. Comienza en S = 4,50 m y termina a 88,25 m, antes de la escalinata más pronunciada. Se descartan siete ensayos por falta de apoyo o dispersión. Los 158 indicios locales restantes se agrupan por posición. Para orientar la próxima visita se destacan los que se repiten en dos ventanas y dos franjas, con al menos tres detecciones y tres vuelos de contraste positivo. Aparecen [27 zonas de inspección](Prioridades.csv) al tolerar 80 cm en el agrupamiento y entre 26 y 28 con tolerancias de 50 cm a 1 m. Una junta, un cambio de textura o una combinación de varios bordes pueden cumplir el criterio. El número de agrupaciones varía al cambiar las ventanas. Cerca del extremo superior, las posiciones que solo entran en una ventana disponen de la prueba específica anterior.

## Malla activa y controles independientes

El [perfil seleccionado](Perfil_2.json) conserva cada diagonal original y subdivide localmente a 25 cm sin añadir vértices en el perímetro. Se utiliza el 80 % de la diferencia respecto al ajuste de la nube en el interior. La corrección se desvanece hacia los bordes y fuera del soporte de los retornos. La zona de influencia real de los triángulos modificados queda entre **S 77,528 y 87,831 m**, y entre **E 0,105 y 2,197 m**. La línea nominal de paso guiado queda fuera. La separación máxima a un eco simple de un vértice corregido es de 44,74 cm.

| Control geométrico | Resultado |
|---|---|
| Celdas reemplazadas | 121 sobre 30,25 m². Sin solape con piezas de terreno próximas. |
| Vértices | 485. Se reutilizan 157 posiciones originales y se añaden 328. De los nodos originales cambian 57 interiores, entre −3,95 y +3,51 cm. |
| Caras | 898 triángulos orientados hacia arriba. 572 intersectan la corrección. La pendiente longitudinal mínima de estas caras es positiva. |
| Empalmes | 70 aristas del perímetro y 6 nodos compartidos con Desembarco. Cotas exteriores idénticas en 32 bits. Las diferencias totales en nodos van de −4,27 a +3,65 cm. |
| Blender 4.3.2 | [Comprobación de rayos](Blender_2.json) contra las muestras y [reimportación](Reimportacion_Perfil_2.json) de 898 caras. Desviación máxima de vértices de 0,0039 mm frente al JSON. |
| [Control de variantes](Control_perfiles.json) | En los 112 simples, RMS de 2,76 a 2,30 cm. En los cinco múltiples, de 2,55 a 1,77 cm. En el recorte de 152 ecos, de 2,74 a 2,39 cm. |

**Límite observado.** De los 152 retornos, 70 mejoran más de 1 mm y 15 empeoran más de 1 mm. El peor aumento del error absoluto es de 3,40 cm. La [variante de 2.038 triángulos](Perfil_3.json) reduce menos de un milímetro adicional el error del conjunto de 112 y aumenta la variación máxima entre pasos a velocidad libre. La [prueba de suavidad](Suavidad.json) compara cuatro regularizaciones. Solo se usa Perfil_2 en el juego.

**Prueba de retirada de observaciones.** En cada partición se reconstruyen tanto la cuadrícula de partida como los cambios del perfil y su contorno de soporte. Se comparan las caras definitivas en precisión de 32 bits. [Resultados completos](Validacion_perfil.json) y [control de empalmes](Empalmes.json).

| Grupo retirado | Cuadrícula de 50 cm | Perfil de 25 cm con mezcla al 80 % |
|---|---|---|
| Franjas laterales de 42 cm | 3,29 cm RMS | 2,80 cm RMS |
| Franjas longitudinales de 50 cm | 3,68 cm RMS | 2,96 cm RMS |
| Franjas longitudinales de 1 m | 4,42 cm RMS | 3,75 cm RMS |
| Un eco cada vez | 3,19 cm RMS | 2,76 cm RMS |

Todos los controles comparten una nube aérea. La selección exploratoria de la ventana y de la regularización limita la generalización. Falta una campaña independiente de tierra.

## Marcha y cámara en el motor

[Prueba nativa](Prueba_nativa.json) del motor web con el perfil ya incorporado y [detalle de las 620 marchas](Detalle_nativo.json.gz). Son simulaciones de la lógica real con partidas de prueba en Node 24.22.3 a 60 Hz. Se comprobaron la cámara en primera y tercera persona, el modo suave, el cruce transversal y la marcha paralela. Se mantuvieron los árboles y se desactivaron los coches.

| Prueba | Completadas | Observaciones |
|---|---|---|
| Ascenso y descenso guiados de la Subida | 8 de 8 | Dos sentidos, dos perspectivas y dos ajustes de cámara. |
| Paralelas al eje en la franja alta | 256 de 256 | Dieciséis separaciones, ambos sentidos, a pie y solicitando carrera. |
| Cruces de los cambios de pendiente | 240 de 240 | Tres secciones por cambio. Ambas direcciones, controles de carrera y cámara. |
| Entradas adicionales desde fuera de la franja | 100 de 100 | Reproducen los cien resultados del ensayo previo con velocidad moderada. |
| Control del pórtico | 8 de 8 | Se conserva el comportamiento anterior. |
| Control de la calle lateral | 4 de 8 | Se mantienen cuatro detenciones al bajar, dos configuraciones de cámara por perspectiva, en la misma ubicación. |

Se registraron **219.090 pasos de simulación** entre las tres series, sin contactos detectados con paredes, pérdidas del margen de cámara al suelo ni inversiones nuevas en las marchas longitudinales de control. Cada serie principal consultó también 75.625 alturas sobre las 121 celdas y el centro de las 898 caras. El error máximo de los centroides fue inferior a 0,000001 m.

La mediana del tiempo transcurrido por paso de los recorridos manuales fue de 0,153 ms en tercera persona y 0,241 ms en primera, con percentiles 95 de 0,636 y 1,001 ms. Incluye lógica, consultas de colisión, cámara y mediciones. La máquina compartida, la carga variable y la ausencia de renderizado impiden convertir estos resultados en una tasa de fotogramas del cliente o de Unreal.

**Decisión de marcha.** En el tramo de mayor cambio, pedir carrera a E = 1,15 m dejaba al personaje fuera de la franja habitual de escalera de 1,12 m. Con la nueva superficie llegaba a cambiar 37,74 mm de cota en una actualización a 4,2 m/s. La función de velocidad del [motor](../../../PrototipoWeb/motor.js) modera la carrera manual en la dirección longitudinal entre S = 77,50 y 87,85 m, desde E = 1,12 hasta 2,20 m. Reduce progresivamente el máximo hacia la velocidad de marcha de 1,65 m/s. El cruce transversal, las reglas de la mula, el ramal, la clasificación de escaleras y las marchas guiadas conservan su lógica. El cambio supone unos 5,83 s frente a 2,47 s al pedir carrera en la banda central del ajuste durante 10,35 m.

En la [prueba de entrada en carrera](Prueba_carrera.json), el máximo de cota por paso baja de 37,74 a 24,14 mm con esta moderación. La prueba nativa de 100 entradas reproduce ese resultado. En las 260 pruebas por perspectiva, los 20 cambios en cada perspectiva respecto al perfil sin moderación se limitan a marchas longitudinales con carrera solicitada. El [control del modo MDT05](Control_MDT05.json) comprobó que la opción de comparación restaura las 485 alturas de la referencia antigua y deja seis carreras de 4,2 m/s sin moderación local.

## Qué queda por medir

**Llegada y acceso a la galería.** En la [ventana pronunciada](Escalinata.json), 45 retornos simples entre S = 88,30 y 91,10 m dan dos máximos próximos en calidad para periodos de 19,1 y 22,9 cm. Al mover los límites o cambiar la tendencia aparecen otros máximos. La permutación de residuos señala una estructura espacial, con cero de 500 permutaciones de puntuación igual o mayor para la tendencia plana y dos de 500 para la cuadrática en esa ventana. La secuencia de barrido, la pendiente y las oclusiones impiden identificar aristas individuales. No se convirtieron estos periodos en huellas ni en un recuento.

El [vano oriental del modelo actual](../../Referencias/modelo_salvador.py) se centra a unos 16,37 m en planta del punto F de la Subida. En una banda de 3,60 m de anchura frente al vano, el [control de cobertura](Portal_este.json) encuentra cero ecos de suelo hasta 1,80 m de la fachada y solo uno de 1,80 a 2,40 m. La foto frontal de Segovia Turismo permite reconocer otra escalera próxima a la verja. Hay que documentar por separado el final curvo, la escalera hacia la plataforma y el acceso a la verja. Mantener fuera del recuento de calle los desniveles interiores del templo.

**Giro lateral.** La [vía 292739246](../Escalera_lateral.md) continúa investigándose aparte. La medición del giro M y del paso de control R sigue en la [ficha de la calle inferior](../Lateral_campo.pdf). El punto de dirección de Victoriano de la Serna 22 se proyecta 6,83 m después del giro hacia el sur. La franja de 3 × 0,95 m próxima a la fachada registra 14 muestras de clase 4 y ninguna de clase 2. La foto del catálogo en esa dirección no muestra el giro.

La [prueba de cobertura de ambos niveles](Giro_lateral.json) usa puntos de clase 2 para comprobar si existe una cadena de muestras entre ambos lados. Se probaron tres radios alrededor de la traza, 1,50, 2,50 y 3,50 m, con y sin margen de 27,5 cm a fachadas. En los seis ensayos hay continuidad interna de cada nivel. Las dos zonas siguen desconectadas al imponer enlaces de hasta 1,10 m y pendiente máxima de 0,95 m/m. En la banda más ancha, para conectarlas haría falta admitir una separación de 1,689 m en planta con 1,477 m de diferencia vertical o admitir una pendiente de 1,646 m/m manteniendo el límite de 1,10 m. Son límites de la cobertura observada. No acreditan la forma del muro ni la inexistencia de un paso real.

Las detenciones del juego se mantienen en X −86,638733 e Y 37,8588433, a unos 2,03 m del giro M. Priorizar una foto desde cada nivel que muestre el final del pretil, la esquina y los cantos visibles, siempre desde un punto público seguro. Es necesario medir las dos orillas y los extremos de la escalera antes de abrir o cambiar este enlace.

## Repetir las pruebas

Trabajar desde esta carpeta. Python 3 con NumPy, SciPy, Shapely y Matplotlib permite repetir el diagnóstico con el material procesado. Pillow y laspy con lazrs solo son necesarios para reconstruir las entradas. El formulario utiliza pyproj y ReportLab, con pypdf y PyMuPDF para su comprobación. La escena se generó en Blender 4.3.2 y las pruebas de movimiento en Node 24.22.3.

```sh
python -B contrastar_subida.py
python -B explorar_calle.py
python -B contraste_escalinata.py
python -B contraste_lateral.py
python -B portal_este.py
python -B validar_perfil.py
python -B contraste_suavidad.py
python -B generar_perfiles.py
python -B verificar_empalmes.py
blender -b --factory-startup --python-exit-code 1 --python perfil_blender.py
blender -b --factory-startup --python-exit-code 1 --python reimportar_blender.py
node verificar_nativo.mjs
node verificar_mdt.mjs
/usr/bin/python3 -B ficha_perfil.py
python -B verificar_ficha.py
```

[El generador](generar_perfiles.py) comprueba la coincidencia del perfil existente antes de reutilizarlo. Si se desea actualizar los informes de Node, añadir la opción `--guardar` a cada verificador. Los ensayos anteriores a la integración permanecen en [tercera persona](Prueba_marcha.json), [primera persona](Prueba_primera.json) y [entrada en carrera](Prueba_carrera.json), con hashes del motor de aquel momento. Los scripts de ensayo detectan la integración para evitar insertar dos veces el mismo terreno. El verificador nativo lee directamente el motor publicado en el proyecto.

Las entradas se pueden reconstruir opcionalmente desde la tesela 437-4573 y los tres PNG de consulta WMS de [Procedencia.json](Procedencia.json), guardados con los nombres indicados. Las ortofotos de 2023 y 2025 y los ejes se leen de sus ubicaciones en el proyecto. El archivo municipal de direcciones es opcional para comprobar la situación del portal. Los programas no descargan material.

```sh
python -B datos_subida.py /ruta/437_4573.laz /ruta/ortofotos
python -B portal_este.py /ruta/437_4573.laz
python -B contraste_lateral.py /ruta/A.ES.SDGC.AD.40227.zip
```

**Producción web.** El terreno activo depende de `Perfil_2.json` y de los vectores de referencia de [medicion_desembarco.json](../medicion_desembarco.json). El [catálogo de superficies](../../../PrototipoWeb/borde.js) lo carga una sola vez. La huella SHA-256 del perfil utilizado es `567e74d713e916ee645775e0206f2b08818eaf2b73ae28ecc2cf3a914f381d1a`. Los JSON de otras variantes, la función experimental y los archivos diagnósticos de Blender se conservan para inspección. No se ha ejecutado Unreal Engine con este cambio desde este estudio.
