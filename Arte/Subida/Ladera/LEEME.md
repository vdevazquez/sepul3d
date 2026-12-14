# Subida El Salvador · el paso bajo las copas

[Comparar dos capturas de la subida](Comparar.html) · [Plano con trayectorias y resultados](Plano_camara.pdf) · [Blender del murete](../Margen_ensayo.blend) · [Blender de las copas](Ramaje.blend) · [Repetir los cálculos](REPRODUCIR.md)

El lote **Margen** representa un tramo de la obra baja entre la rampa y el jardín derecho al subir. El estudio sitúa un borde elevado de 14,53 m en planta que salva 3,22 m de desnivel. Se conserva la rasante del juego, el itinerario y el apoyo de los cinco fragmentos de peldaño de [Tabicas](../Tabicas/LEEME.md). El brazo de cámara ajusta su longitud y su inclinación al pasar junto al muro y por debajo de las ramas.

## Qué se ha podido situar

El proyecto usa ETRS89 / UTM 30N, EPSG 25830, en metros. Se suma (437250, 4572050, 900) a las coordenadas locales. Los cortes de la pieza proceden de la estación 70,44 a la 85,14 en el marco de las secciones de ES01. Las dos progresivas equivalentes en la recta del eje OSM son 70,60 y 85,00 m. **Los cortes delimitan la parte con apoyo observado. La longitud física del murete sigue abierta.**

| Corte del ensayo | Este | Norte | Cota de la línea de remate |
|---|---:|---:|---:|
| Bajo | 437211,146 | 4572082,817 | 1002,284 m |
| Alto | 437197,783 | 4572088,219 | 1005,503 m |

La [foto de Pelayo2 del 21 de agosto de 2002](https://commons.wikimedia.org/wiki/File:SepIglSalvador_21.8.2002.jpg) muestra una rampa estrecha junto a mampostería con coronación curva. La fecha es anterior a los dos vuelos. Sirve de contraste de aspecto sin trasladar el despiece de la imagen al modelo.

Los ecos del margen en ambos vuelos llevan la etiqueta automática **clase 3, vegetación baja**. Para buscar la alineación se retienen últimos retornos y retornos únicos entre 1,78 y 3,49 m a la derecha de la canaleta, entre 0,32 y 1,14 m sobre la rasante tomada a 1,75 m de ella. El ajuste robusto conjunto horizontal y vertical conserva 33 de 51 candidatos de 2025 en las 16 ventanas de un metro, con un hueco máximo de 1,25 m. Coinciden 14 de 21 candidatos de 2018 en nueve ventanas después de corregir solo la altura de cada pasada por el registro externo de [Tabicas](../Tabicas/Fechas_2018.json).

Las tolerancias de selección son 31 cm en planta y 9,4 cm en altura. La [ficha de alineación](Alineacion.json) registra el ajuste, los residuos, el resultado al omitir cada metro, las variaciones de ventana y el contraste de la clase 2 bajo el remate. El intervalo central del 90 % de los residuos verticales de los puntos elegidos va de −4,6 a +5,6 cm en 2025 y de −4,8 a +5,5 cm en 2018. La concordancia sustenta la forma general. Por sí sola no distingue mampostería de vegetación baja ni certifica una sección de 48 cm de ancho. Faltan una toma contemporánea a pie y medidas del remate.

## Construcción

La sección del [modelo de Blender](../Margen_ensayo.blend) sigue 44 estaciones. El ancho de 48 cm, las juntas, el perfil superior y los tonos son hipótesis. Los remates se modelan por tramos con sus cotas originales y la fábrica penetra la rasante. En 2155 sondas de altura sobre las mallas del terreno y las tabicas, la coronación de referencia queda de 52 a 75 cm por encima. Se reservan [43 prismas convexos](prismas_ladera.json) con altura propia. Sus huellas dejan al menos 1,01 m hasta el eje de recorrido. El ensayo conserva el extremo abierto en ambas direcciones.

El [GLB del muro](../Margen_ensayo.glb) contiene 13.844 triángulos. La [reapertura en Blender 4.3.2](Reapertura.json) comprueba 23.532 vértices, colores, normales, coordenadas UV, caras y coincidencia con los prismas. El excedente horizontal máximo por redondeo es 0,0021 mm. Las cámaras C105, C106 y C107 están a 1,65 m de la superficie, con 56° de campo vertical en formato 16/9.

La [máscara ES01](ES01_ladera.json) prolonga el material de la rampa hasta la línea de apoyo. Pasa de 331,74 a 341,08 m², con 5,85 m² nuevos fuera de la huella del muro. La extensión representa la continuidad del paso lateral de la foto. Está pendiente el encuentro con el tramo superior y la terraza. No se asigna un nuevo itinerario al jardín.

## Vegetación y límites

Las copas se apoyan en 1294 retornos de 2025 en siete sectores, con comprobación del entorno espectral, la vecindad de primeros retornos múltiples y la altura del terreno. Se ensayan las zonas de sombra y verdor de cinco ortofotos y la presencia de vegetación en 2018. Las [fichas por sector](Evidencia.json) separan estas observaciones. Hay 784 agrupaciones espaciales de hoja y 1071 segmentos leñosos. Se omiten 14 agrupaciones por interferencia con el paso o la arquitectura. Los ejes de soporte se infieren del reparto de alturas. **Los siete sectores no constituyen un censo.** Faltan los pies reales, las especies, la estacionalidad y la poda. No se añade colisión con los troncos deducidos.

Three.js usa tres niveles de 59.764, 36.364 y 27.228 triángulos, con cambios de detalle a 26 y 53 m. En el primer nivel, [1269 rayos de contraste](Rayos.json) dan un 21,3 % de claros frente al 16,6 % de las observaciones y un 87,9 % de intersección sobre la unión de zonas ocupadas. Esta prueba contrasta el mismo vuelo que apoya el volumen. Las hojas se mantienen por encima de 2,31 m sobre la calzada en las muestras controladas. La posición exacta de cada rama queda sin verificar.

El [GLB de intercambio para Unreal](RamajeMargen_UE.glb) reemplaza el recorte por transparencia por pequeñas formas de doble cara. Tiene 174.564 triángulos y tres primitivas con color por vértice. El [control de reapertura](Intercambio.json) comprueba la malla de Blender y el GLB, incluida la máscara de 256 × 256 sin diferencias de umbral. Esta comprobación de intercambio no mide rendimiento dentro de Unreal.


## Qué cambia en la cámara

En el ascenso normal la persona permanece visible durante las 4148 muestras de la marcha guiada en ambos sentidos, incluidas las repeticiones con cámara suave. La mediana de la distancia de la lente a la referencia de torso pasa de 3,66 a 3,65 m. La vista se recoge antes de entrar bajo una rama baja. Se emplea una [cuadrícula de cotas inferiores](Techo.json) de 20 cm, con 5684 celdas ocupadas. Los triángulos de las hojas participan completos en la precaución, incluidos los vacíos de la máscara. Para el murete se calcula una envolvente acotada para cada sección. El movimiento de la zona de hombro se interpola al acortar el brazo. El límite de inclinación solo interviene con vegetación activada.

[Mapa de control](Plano_camara.png) · [Mediciones completas](Validacion.json) · [Cruces de rayos contra las mallas](Rayos.json)

| Prueba | Cámara anterior con el nuevo muro | Cámara ajustada |
|---|---:|---:|
| Trayectorias guiadas o de extremo, 16 | 16 completas | 16 completas |
| Giros en el sitio, 84 | 84 completos | 84 completos |
| Giros andando, 28 | 28 completos | 28 completos |
| Fotogramas con vegetación entre lente y torso | 1865 | 0 |
| Contactos al sondear 10 cm en seis direcciones desde la lente | 688 | 0 |
| Cruces de vegetación entre dos posiciones consecutivas | 158 | 0 |
| Transiciones de más de 50 cm durante los giros | 117 | 0 |
| Desplazamiento máximo al girar en el sitio | 3,17 m | 0,35 m |
| Desplazamiento máximo al girar andando | 3,26 m | 0,23 m |

Las tres versiones del banco acumulan **56.242 fotogramas por versión** a 60 actualizaciones de simulación por segundo. El resumen anterior mide la segunda y la tercera sobre las mismas mallas y con las mismas entradas. La primera retira el obstáculo y permite 84 de 84 intentos de atravesar lateralmente su línea de apoyo. Con la huella activa ninguno la traspasa. La traza de posiciones de Elvira se conserva exactamente durante las 128 pruebas de cámara. Los rayos se comprueban en el nivel de detalle próximo con la máscara de hoja al texel más cercano.

Hay un coste visual. En giros extremos en parado la distancia mediana baja de 3,65 a 2,45 m y la persona se muestra en 14.844 de 18.900 instantes frente a 15.405 en la variante anterior. En diez transiciones el desplazamiento supera 25 cm. El recorte de hombro evita atravesar la esquina o las ramas, pero no garantiza ver siempre el cuerpo en ese régimen. La prueba no equivale a certificar toda la calle, todas las posturas de la mula o todos los cambios de capa.

La [repetición después de activar el catálogo](Integrada.json) registra los dos archivos de trazas de las 128 pruebas de cámara. Las sumas SHA-256 coinciden con las de la comparación previa. La prueba de visibilidad de las [tres ópticas de Blender](Eje_copas.json) considera la transparencia de las frondas en el nivel próximo. Solo el rayo central de C107 corta una cara de hoja. A 21,99136 m, la cara 722 del cierre tiene alfa cero en el punto de intersección, por debajo del umbral de 0,34. El [control independiente de Blender](../../Geometria/Portales/Revision/Frondas.json) sitúa la primera pieza opaca a 32,92826 m.

### Control de marcha con los cinco fragmentos

En las [620 comparaciones de marcha](Marcha.json), las dos superficies de dibujo dan las mismas posiciones, incrementos verticales y lecturas de cámara. Son 260 trayectorias por vista y 100 pruebas de velocidad. Las ocho subidas y bajadas completas y las 100 pruebas de ritmo concluyen sin contacto. Hay dos excepciones en los ensayos auxiliares.

* En cada vista, dos pruebas de la vía lateral se detienen en X −86,64 e Y 37,86 m. Ya se detenían en la [medición anterior](../Tabicas/Marcha.json). Sigue sin resolver ese itinerario auxiliar.
* En cada vista, cuatro trayectorias de prueba arrancan por construcción en S 77,25 y E −1 m, dentro de la separación mínima del nuevo murete. Con esa colocación directa se contabilizan 21 contactos sin avance por caso. Se repitieron las ocho pruebas [cargando la posición del plano 9](Paralela.json). El motor desplaza a Elvira 24,32 cm hacia el firme hasta S 77,20 y E −0,76 m. Los ocho recorridos alcanzan S 88,10 en 575 actualizaciones, sin contacto ni cámara baja.

### Tiempo de cálculo

Comprobación de `World.camera` en Node 24.22.3, Linux x86_64, AMD EPYC 9V74, cuota compartida de cuatro procesadores y 16 GiB. Las cifras son medianas en microsegundos por llamada sin dibujar ni medir una GPU. El reloj de pared incluye interrupciones de otros procesos. El índice evita comprobar aristas cuya caja no alcanza el radio actual y reutiliza la primera consulta de rasante de cada llamada. La traza completa comprimida coincide byte a byte antes y después del descarte.

| Actividad | Sin murete, con índice | Murete sin ajuste, con índice | Ajuste antes de optimizar | Ajuste e índice |
|---|---:|---:|---:|---:|
| Marcha | 38,0 | 99,3 | 484,3 | 118,3 |
| Giro en parado | 33,8 | 92,7 | 384,5 | 105,4 |
| Giro andando | 49,4 | 101,1 | 457,8 | 115,0 |

## Guardados del plano 10

Los tres lotes añadidos son Margen en la Subida y Curva y Peana junto al corral. Al cargar un guardado del plano 9 en ensayo se comprueba la huella de Elvira, los tres volúmenes de la mula y la cuerda. El ajuste se inicia únicamente si la nueva obra los toca. Para la carga con ramal se intenta mantener los apoyos que siguen libres. Si no queda una solución o se llega a más de 2,66 m de desplazamiento, se exploran también ajustes de los dos extremos. La orientación de la mula puede cambiar. Se mantienen los datos de misión, los sacos, el rastro de grano de llegada y las decisiones. Solo una recolocación invalida el impulso anterior.

En la maqueta se conserva la posición y se actualiza el plano. Al pasar manualmente de la maqueta al ensayo, si la obra interfiere se pide apartarse. La prueba incluye un contacto exclusivo de la cuerda en el extremo alto de Margen con ambos centros libres.

| Prueba reproducible | Resultado |
|---|---|
| [Partidas del plano 9](Migracion.json) | 9420 casos admisibles, 7051 afectados, 2369 sin cambios y cero correcciones en segunda apertura |
| [Dos incidencias en planos anteriores](Compuestas.json) | 2784 reanudaciones en combinación con Levante o Fernán González, sin pérdida del rastro |
| [Paso de salida con el motor](Reanudacion.json) | 532 de 532 apoyos recorribles al menos 20 cm durante 20 actualizaciones. 611 entradas y cero contactos de obra detectados |
| [Prueba del navegador en el estudio](Partidas_web.json) | 10 cambios de capa, carga, guardado manual y automático y segunda apertura. Se impiden siete activaciones con interferencia y se admiten las tres libres |

Se repitieron las diez cargas en el [HTML de integración](Produccion.json), sin instrumentar el archivo, con Chromium 156 y SwiftShader. Se usó el botón del mapa para cambiar de capa. Se verificaron los tres GLB por suma SHA-256, la presencia de las dos masas de copa y los 8924 triángulos del firme. En el décimo caso se recargó además la página completa. Al reabrir el guardado manual y el automático, ambos conservaron exactamente el estado, sin una segunda corrección. La prueba usó un origen HTTP local simulado, sin solicitudes externas, errores ni avisos. El informe identifica los 14.874.104 bytes probados. Otras revisiones del HTML necesitarán su propia comprobación.

Los casos de estrés usan ubicaciones sintéticas sobre coordenadas de la obra y estados reales de la misión. El banco verifica además los nueve guardados del guion, con sus posiciones intactas. En [Partidas.json](Partidas.json) quedan entradas y resultados para repetir el contraste en C++ sin emplear una GPU.


## Procedencia y trabajo pendiente

* [LiDAR PNOA, bloque 437-4573](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462). Vuelo del 13/9/2025. Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es.
* [LiDAR PNOA, bloque 436-4574](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10302473). Campaña 2017, vuelos de agosto y septiembre de 2018. Obra derivada de LiDAR-PNOA-cob2 2017 CC BY 4.0 scne.es.
* © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Ortofotos históricas PNOA 2014, 2017 y 2020, PNOA MA julio de 2023 y expedita 2025, CC BY 4.0 scne.es, IGN y Sistema Cartográfico Nacional de España.
* Dirección General del Catastro, municipio 40227, geometría derivada sin carácter oficial. [Vía 292662915](https://www.openstreetmap.org/way/292662915), © colaboradores de OpenStreetMap, ODbL 1.0.
* [SepIglSalvador 21.8.2002](https://commons.wikimedia.org/wiki/File:SepIglSalvador_21.8.2002.jpg), Pelayo2, CC BY-SA 3.0. Contraste visual de aspecto, sin reproducción de la fotografía ni textura extraída de ella.

Para completar la comprobación faltan imágenes actuales de ambos extremos de la tapia, detalle normal al remate, ancho libre de la rampa y la ubicación del encuentro superior con la escalera. En una toma de perfil conviene medir el desnivel de cada sección y la altura hasta la piedra superior. El [cuaderno de campo](../Campo.html) permite relacionar estas tomas con el recorrido y mantener separado el recuento de peldaños de las dos escaleras.

