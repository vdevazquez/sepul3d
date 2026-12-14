# Sepúlveda en Unreal Engine 5

**Estado de entrega.** El proyecto está en [Sepulveda.uproject](../Sepulveda.uproject). Se ha compilado y probado localmente el núcleo C++ independiente del motor. El equipo disponible carece de Unreal Editor, UnrealBuildTool y los encabezados de Epic. El módulo de Unreal, sus pruebas de automatización, la creación de mapas y Blueprints y el empaquetado para Windows **siguen sin compilar ni ejecutar**. No hay un ejecutable de Unreal ni capturas suyas en esta entrega. Para jugar ahora, usa [la prueba web](../PrototipoWeb/Jugar.html).

## Primer arranque en Windows

Se ha elegido la API de UE 5.5 como objetivo de integración estable. No se encontró una instalación que permitiera recomendar una revisión concreta. Usa Unreal Engine 5.5 con sus complementos estándar Enhanced Input, Procedural Mesh Component, Python Editor Script Plugin y Editor Scripting Utilities. Para compilar el proyecto C++ hace falta un compilador compatible con ese motor, por ejemplo Visual Studio 2022 con Desarrollo de juegos con C++, MSVC y Windows SDK. No hay servicios de pago, claves ni descargas de modelos en ejecución.

Desde PowerShell, con el directorio de trabajo situado junto a `Sepulveda.uproject`, adapta solo la ruta del motor.

```powershell
$UE = 'C:\Program Files\Epic Games\UE_5.5'
$Proyecto = (Resolve-Path .\Sepulveda.uproject).Path
& .\Pruebas\UE\Preparar.ps1 -Motor $UE -Pruebas
& "$UE\Engine\Binaries\Win64\UnrealEditor.exe" $Proyecto /Game/Mapas/L_PasoLab -game -windowed -ResX=1920 -ResY=1080 -Perfil=2 -log
```

[Preparar.ps1](../Pruebas/UE/Preparar.ps1) invoca UnrealBuildTool, abre una instancia aislada del editor y ejecuta [crear_mapas.py](../Content/Python/crear_mapas.py). El script conserva los paquetes ya existentes. Genera dos materiales, una textura y material de ortofoto si encuentra el JPG de referencia, dos Blueprints y cinco mapas vacíos de geometría estática. Al pulsar **Play**, el módulo lee los datos locales y construye las mallas, actores, luz y colisiones. Las vistas de edición previas a Play estarán vacías. La clase nativa de Elvira ofrece eventos al cambiar de jornada, turno y decisión.

El arranque nativo de reserva utiliza `/Engine/Maps/Entry` y `/Script/Sepulveda.SepulvedaMode` desde [DefaultEngine.ini](../Config/DefaultEngine.ini). Si el editor ya contiene versiones propias de estos mapas o materiales, usa una copia nueva del proyecto para regenerarlos. Con `-OmitirEditor` solo se compila el módulo. En esa modalidad se pierden la ortofoto de control y los materiales por vértice, y se emplean tonos medios por sección.

```powershell
& .\Pruebas\UE\Preparar.ps1 -Motor $UE -OmitirEditor
& "$UE\Engine\Binaries\Win64\UnrealEditor.exe" $Proyecto -game -Laboratorio -Perfil=3 -log
```

Para intentar el empaquetado completo, usa el script con `-Empaquetar`. La salida prevista es `Entregas/Win64/`, en configuración de desarrollo. [DefaultGame.ini](../Config/DefaultGame.ini) incorpora `Content/Datos` al paquete como archivos UFS, e incluye los materiales y Blueprints creados por el editor. No se han generado paquetes binarios del motor aquí. El cliente consulta dieciocho archivos locales en UFS. También se incluyen los créditos y las fichas de procedencia. Los conversores de Blender y Python se usan para preparar el proyecto. El juego previsto no invoca esos conversores ni lee los archivos de Three.js. Los módulos de Python y de edición están limitados al destino Editor. La ruta de distribución debe incluir la [atribución](../Content/Datos/Creditos.txt) y el inventario de procedencias.

## Qué abre cada mapa

| Mapa | Alternativa de línea de órdenes | Uso |
|---|---|---|
| L_Referencia | Sin opción | Malla original. Parte_0591 es maciza y corta el eje del Azogue. Se conserva el problema a la vista. |
| L_PasoLab | `-Laboratorio` | Terreno de ensayo y estudios de arquitectura. Permite intentar el paso provisional del Azogue y las tres resoluciones. |
| L_Subida | `-Subida` | Inicio junto al pie de OSM 292662915. Sin misión ni guardado. Añadir `-Laboratorio` para probar el perfil LiDAR. |
| L_Recursos | `-Recursos` | Banco separado con suelo plano de 20 × 20 m en el que se colocan las figuras. No forma parte de la villa. |
| L_Vacio | `-Vacio` | Control con el mismo suelo de ensayo y luces, sin mallas de personajes. |

Una partida recuperada restaura su capa de trabajo. Si el arranque fuerza el laboratorio sobre una partida de referencia, se comprueba que las posiciones guardadas estén libres de los objetos de 2023 antes de conmutar. Para comprobar la referencia de cero sin escribir una partida, inicia `L_Referencia` con `-SinGuardar`. F6 conmuta el ensayo lejos del arco y del mobiliario de prueba para evitar empotrar a Elvira o a la mula. Los interiores del horno y el molino son **escenas del relato**. Se cambia la cámara a un decorado fuera del recorte urbano sin desplazar a la protagonista ni abrir puertas en un edificio real.

## Controles previstos del cliente nativo

| Acción | Teclado y ratón | Mando con disposición Xbox |
|---|---|---|
| Andar y mirar | WASD y ratón | Sticks izquierdo y derecho |
| Correr | Mantener Mayús | Mantener pulsado el stick izquierdo |
| Hablar o interactuar, aceptar | E | A |
| Volver o cancelar | Q | B |
| Elegir diálogo | Flechas verticales | Cruceta vertical |
| Cambiar de interlocutor cercano | Tab | RB |
| Tomar o soltar el ramal | F | X |
| Diario, descanso, plano, ayuda | J, R, M, H | Y, Menú, Vista, LB |
| Acercar y alejar | Rueda | Cruceta horizontal |
| Altura de observación de unos 1,65 m | C | Pulsar stick derecho |
| Cambiar tamaño de texto, reducir respuesta amortiguada | T, V | — |
| Guardar y recuperar el perfil activo | F5, F9 | Autoguardado |
| Ortofoto de control, guías, laboratorio | F2, F3, F6 | — |
| Alternar copas, copas y vehículos, u ocultar ambos en laboratorio | P | — |

Los atajos de teclado pueden cambiarse en la sección `[Sepulveda.Teclas]` de [DefaultGame.ini](../Config/DefaultGame.ini). Los rótulos del HUD indican las teclas predeterminadas. Las teclas de función pueden estar reservadas en el editor, de ahí la recomendación de arrancar con `-game`. F2 requiere generar el material de ortofoto en el editor. F3 dibuja ejes y cápsula en desarrollo. La consola `show collision` permite comprobar las otras colisiones.

Se han previsto perfiles del 1 al 99 con `-Perfil=2`, por ejemplo. El autoguardado se invoca tras las decisiones y cada 20 segundos de movimiento o permanencia sobre el suelo. La ranura es `Trigo_02` en ese ejemplo. `-PartidaNueva` omite la lectura inicial y el siguiente guardado reemplazará la ranura elegida. Para conservar una partida usa otro número de perfil. El archivo estará bajo `Saved/SaveGames` en el directorio de guardados correspondiente al equipo. La partida del navegador y la de Unreal son independientes.

## Integración territorial

El archivo de Blender se abrió en copia. [exportar.py](../Pruebas/UE/exportar.py) retiene cada objeto `Parte_XXXX` y triangula los polígonos sin alterar los vértices mundiales de la referencia. La sección adicional de Azogue contiene la envolvente de colisión provisional. El archivo SPL1 se ha examinado desde el mismo lector C++ que usa el módulo. Las primeras dos filas y columnas se usan para rechazar errores de orientación o de factor 100.

- En EPSG:25830 se restan 437250 m al este, 4572050 m al norte y 900 m a la cota. Blender conserva este, norte y altura en metros.
- En Unreal se escribe `X = 100 × norte local`, `Y = 100 × este local`, `Z = 100 × altura local`. En glTF se leen `[este, altura, −norte]`, se añade la traslación propia de cada nodo y se revierte a la base local antes del único cambio a centímetros. Los archivos de personaje tienen pivote propio y miran al frente +X en UE. No interviene el importador automático del editor.
- La primera muestra del MDT está en `[74750, −74750, 1100]` cm y el paso original es de 500 cm. El cambio de ejes invierte el orden espacial. Las caras se conservan con el orden que UE interpreta como frente horario y se verifica el signo de las normales en el terreno.
- El terreno original mide 300 × 300 vértices. El módulo separa un cuadrado de 305 m cuyo borde coincide con vértices de la malla de referencia. Se alternan el tramo original de 62 × 62 vértices y el [ensayo LiDAR de 2025](../Arte/Nube/suelo2025.json) de 611 × 611 a 0,5 m de paso. El exterior se comparte sin solapar caras. De los 744.200 triángulos de la rejilla se retiran 420 celdas y se añaden 358 caras en [el borde de Barbacana](../Arte/Nube/Borde.json). Quedan 743.718 triángulos en el área central. Se cotejaron 140 aristas del perímetro y los 105 m² en planta. El nuevo borde participa en la colisión. La ortofoto F2 usa las coordenadas del PNOA de 3.000 × 3.000 de la base original.
- La ausencia de ecos bajo el paso se trata mediante interpolación en la [preparación de la superficie](../Arte/Nube/superficie.py). La huella 0591 conserva su volumen macizo en referencia. El ensayo lo sustituye por una envolvente recta de prueba y la fachada estudiada. La luz del arco y la rasante carecen de aceptación de campo.
- El [inventario del paquete](../Pruebas/UE/Inventario.md) identifica fachadas, cubiertas, elementos superpuestos y obstáculos. [Sustituidas.json](../Content/Datos/Sustituidas.json) enumera las otras partes ocultas en el laboratorio. Se conserva su colisión catastral. En la cárcel se superpone el estudio a 0539, 0541 y 0542. En la Plaza de España se conserva la masa de 0834 bajo la piel del frente.
- Las [43 bases seleccionadas](../Arte/Geometria/apoyos_2025.json) llevan prolongaciones verticales de sus propios bordes inferiores cuando la masa sigue visible en la capa LiDAR. Al sustituir el volumen se omite su prolongación. Se mantienen la cubierta, la huella y la colisión catastral.
- [capas.py](../Pruebas/UE/capas.py) recorta las piezas de [las plazas y Barbacana](../Arte/Geometria/firmes.json) y el [empedrado de la Subida](../Arte/Subida/firme.json) en los triángulos de suelo. En la Subida se ensaya un patrón periódico de Voronói de 19 × 15 celdas con esquinas recortadas en 1,86 × 1,86 m. Las juntas están a 4 mm y las piezas a 10 mm sobre la superficie para evitar parpadeos. Son separaciones gráficas sin colisión. Los módulos, juntas y colores están pendientes de medición. F2 oculta estas piezas para comparar con la ortofoto.
- En laboratorio, P conmuta las [referencias del vuelo de julio de 2023](../Arte/Geometria/objetos_pnoa.json). Se han separado las mallas en 12 árboles y tres turismos sin matrículas. Las [alturas compartidas](../PrototipoWeb/cotasVuelo.json) tienen apoyo LiDAR en nueve copas y son estimadas en tres. Los troncos tienen un radio provisional de 0,195 m. Los coches usan cajas orientadas con alturas de trabajo de 1,44, 1,47 y 1,46 m. La especie de cada árbol, el modelo de coche y la presencia actual están por comprobar. Una comprobación impide activarlos sobre Elvira o la mula. La capa elegida se guarda por perfil.
- [Ensayos.json](../Content/Datos/Ensayos.json) contiene las huellas SHA-256, límites y recuentos de los GLB. Son estudios provisionales. Las masas sin evidencia de fachada conservan material neutro. No se han validado bordillos, escaleras, huecos, rótulos o interiores de la villa.

El trayecto blanco mide **187,021 m** en planta hasta el entorno del museo. El tramo de Barbacana mide **94,815 m** y el desnivel de su malla de ensayo es de **−3,117 m**. La Subida El Salvador mide **92,830 m** con **+20,885 m** al ascender en el terreno de ensayo y **+20,504 m** en la triangulación de Blender de la base. El dato de paso 0,5 m describe el muestreo. No acredita exactitud a medio metro ni número de peldaños. Consulta [rutas.json](../Pruebas/UE/rutas.json). El desfase de unos micrómetros entre el JSON y el binario refleja redondeo en coma flotante, sin valor como error de levantamiento.

La [prueba de holguras](../Pruebas/UE/pasos.json) muestrea los ejes cada 5 cm o menos. Incluye las huellas, la puerta de ensayo, el mobiliario y los obstáculos PNOA. Se midió un margen en planta de 0,427 m para Elvira entre Trigo y Museo y de 0,132 m para la mula en el tramo del corral. Los transeúntes y la respuesta a los desniveles requieren el ensayo dinámico.

El primer punto de OSM 292662915, [21,29, 2,07] m locales, entra 6,2 cm en el margen de la parte 0535 con radio de 27,5 cm. En el arranque aislado de Unreal solo se desplaza el apoyo unos 20 cm lateralmente a [21,21, 1,8867] m. Se conserva la longitud del eje y se obtiene una holgura mínima en planta de 13,8 cm. Los controles originales permanecen en la tabla. El ajuste no acredita la anchura del acceso.

## Repetición del recorrido con el cliente nativo

El parámetro `-EnsayoRuta` dirige a Elvira mediante entradas de movimiento. El guion conserva la colisión, el giro, la aceleración y la resolución de pendientes de CharacterMovement. El modo de prueba desactiva el guardado. WASD, Mayús o Q devuelven el control al jugador.

```powershell
$Editor = "$UE\Engine\Binaries\Win64\UnrealEditor.exe"
& $Editor $Proyecto /Game/Mapas/L_PasoLab -game -EnsayoRuta -Capturas -windowed -ResX=1920 -ResY=1080 -log
& $Editor $Proyecto /Game/Mapas/L_PasoLab -game -EnsayoRuta -Medir=125 -windowed -ResX=1920 -ResY=1080 -log
& $Editor $Proyecto /Game/Mapas/L_Subida -game -Laboratorio -EnsayoRuta -Capturas -windowed -ResX=1920 -ResY=1080 -log
& $Editor $Proyecto /Game/Mapas/L_Subida -game -Laboratorio -EnsayoRuta -Medir=170 -windowed -ResX=1920 -ResY=1080 -log
```

La ruta principal empieza en [19, −43] m locales. La mula está entrando por el eje del Trigo y comienza a 8,24 m de su inicio. Igual que en [el control web](../Pruebas/traza.mjs), se intenta tomar el ramal a los 55/60 s y soltarlo a los 47 s. Entre los segundos 48 y 50 se añade un barrido de cámara. Se pasa por el borde de la Plaza de España y Barbacana hasta el Azogue y se sigue hasta el entorno del Museo de los Fueros. Si la mula queda atrás, la prueba se detiene. Un bloqueo de más de 1,3 s o un desvío de más de 1,50 m también la interrumpe.

La Subida se recorre sin la misión. Elvira alcanza el extremo alto, gira y vuelve a pie al mismo apoyo. Se conserva la cota del terreno y el eje cartografiado, con el ajuste de posición inicial explicado en la sección territorial. El archivo `Saved/Ensayos/Recorrido_*.txt` recoge el resultado de cada intento, incluida la interrupción. En el mapa de referencia la puerta maciza impedirá llegar al museo. No hay un cambio automático a la geometría de laboratorio.

Para ensayar el regreso cargado usa `-EnsayoPorte` en el mapa principal. Se recupera el punto 5 sin tocar las partidas. Se bordea a la mula al arrancar, se recorre el eje de Barbacana en sentido inverso y se entra en el puesto de Inés. La guía se interrumpe con WASD o Q. Al llegar, pulsa E y elige descargar el segundo saco para observar el siguiente amanecer. La decisión final queda en tus manos.

Con `-Capturas` se solicitan imágenes a 0, 15, 30, 45, 60 y 75 s y al llegar a menos de 1,5 m del Azogue o de los extremos de la Subida. Se guardarán bajo `Saved/Screenshots`. La marcha guiada se activa mediante `-EnsayoRuta` o `-EnsayoPorte`. Para la pasada manual, usa `-SinGuardar -Capturas`. Para medir sin captura, añade `-Medir=125`. Esta última opción tiene prioridad si se piden ambas.

## Puntos de control de Los dos sacos

```powershell
& $Editor $Proyecto /Game/Mapas/L_Referencia -game -Punto=4 -log
```

`-Punto=1` a `-Punto=9` recuperan los nueve puntos de [la guía de la misión](Mision.md). El número identifica una historia de prueba ya empaquetada. No se toca ninguna ranura del jugador. La opción utiliza la capa geográfica del punto guardado y se ejecuta por separado del recorrido guiado, la Subida y el banco de figuras. El punto 4 deja un saco en el horno y el otro en el corral. El 6 permite entregar el segundo y los puntos 7, 8 y 9 permiten comparar las tres mañanas.

[puntos.py](../Pruebas/UE/puntos.py) transforma las fuentes de prueba en PUN1. En C++, [Puntos.h](../Source/Sepulveda/Nucleo/Puntos.h) reproduce el historial y contrasta el registro resultante antes de colocar al personaje. La comprobación de la historia presupone las interacciones espaciales ya registradas en el ensayo web. El recorrido físico sigue pendiente de prueba en Unreal. No hay un importador de partidas arbitrarias del navegador.

## Misión y comportamiento

[El núcleo](../Source/Sepulveda/Nucleo/Mision.h) comprueba las condiciones de cada acción. En la calle se vuelven a verificar la revisión del estado, el alcance y la línea de visión. Solo un testimonio o una confesión junto a las dos cuentas y la marca permiten atribuir el desvío. La inspección del molino es anterior a la partida. El aro permanece al margen de esa regla.

La mañana siguiente cambia el pan, la cola y el horario de Inés. Si hay queja, Martín pierde el porte y puede aceptarlo Elvira. Si Sancha declaró, pierde un cliente. En la vía privada el turno con Sol puede confirmarse una sola vez. Su viaje queda pendiente. Si Elvira calló, la reparación tardía no recupera el adelanto. El [adaptador de continuidad](../Source/Sepulveda/Nucleo/Continuidad.h) permite comprobar estos antecedentes sin cambiar la misión. Los capítulos posteriores siguen en [diseño](Campaña.md).

El reloj avanza 0,47 minutos de juego por segundo activo. El menú, el diario, los diálogos y las dos escenas del relato lo detienen. Se guarda la fracción de minuto junto al registro de la misión. Si se aplaza la decisión sin firmar nada, al amanecer quedan cuatro hogazas y cuatro clientes. Lope hace una ronda durante los minutos 24 a 36 de cada hora de su turno en el laboratorio. El ritmo de desplazamiento de prueba es 2,45 m/s. Los rumores requieren presencia simultánea, proximidad, línea visual y quince minutos desde que cada emisor se enteró. El registro conserva la identidad del testigo o del intermediario y el momento de la conversación.

Los eventos de Blueprint de `BP_Elvira` son `AlActuar`, `AlComenzarJornada` y `AlCambiarTurno`. Están disponibles `AccionesDelDialogo`, `ConsultarJornada`, `PuedeAtribuir` y `SacosEntregados`. El resumen de jornada incluye horarios, existencias, ambos sacos, deuda, compromiso de trabajo y efectos de la decisión sobre Martín y Sancha. Los eventos sirven para ampliar la puesta en escena. La lógica de validación pertenece al módulo nativo.

Al comenzar una partida normal, la mula sigue 20,5 m del eje 292739224 a 1,32 m/s. Hace una pausa y avanza a 1,27 m/s hasta el punto de ficción [31, −36,8] m. Prueba un desvío si Elvira permanece en el eje y espera si el paso está ocupado. La partida conserva el avance y el lado del desvío. Al tomar el ramal, la mula gira hacia Elvira y comprueba la trayectoria con barridos. Si encuentra una esquina, busca una dirección libre que la acerque a Elvira. Las escaleras, la obstrucción de la cuerda y el límite de 3,15 m retienen el avance. Se puede regresar hacia la mula o soltarla. El rescate de la mula cargada devuelve a Elvira junto a los sacos. Si va vacía, se busca un punto libre alrededor de Elvira. El mozo permite operar hasta 6 m con paso despejado. El jugador sigue a cargo del transporte.

La cámara en tercera persona usa un brazo de 3,65 m con colisión y un campo vertical de 56°. Al tomar el ramal, el brazo se alarga hasta 1,02 m adicionales y el desplazamiento lateral pasa de 0,26 a 1,44 m. Se comprueba el espacio lateral antes del retroceso. Al encarar el punto estrecho de la Subida se prueba también un desplazamiento al hombro izquierdo. En un paso muy estrecho se oculta la figura de Elvira por debajo de 0,48 m y se recupera por encima de 0,64 m. El comportamiento visual real aún requiere una pasada de motor.

La animación de Elvira, la mula, Lope y dos viandantes reutiliza cinco ciclos propios, remuestreados con la distancia recorrida. Cada grupo transforma los vértices en reposo y las normales. Los apoyos se ajustan verticalmente al terreno y se interpolan la mano y la cabezada. El ramal se representa en diez tramos con caída aproximada. Los dos viandantes prueban desvíos alrededor del jugador entre las estaciones 22 y 144 m. Los demás personajes tienen puestos y horarios. Faltan rutas completas entre oficios, carrera, inercia de la albarda, transiciones al manipular sacos y validación de apoyos en pendientes.

El [banco de audio](../Pruebas/UE/escucha.wav) dura 18 s, mono a 24 kHz. Combina viento, cinco timbres de pasos, tela, cascos, esquila y un motivo original de ocho notas. Es una síntesis realizada fuera del motor. El análisis del WAV da −25,7 LUFS integrados y −4,9 dBTP de pico real. Las opciones de inicio `-SinMusica` y `-NoSound` permiten aislar los efectos o desactivar el audio. Quedan pendientes el sonido espacial, la mezcla final y la escucha en Unreal.

## Qué se ha probado

Desde la raíz del proyecto, en Linux con Python 3 y un compilador C++20, ejecuta `bash Pruebas/UE/verificar.sh`. El script compila [nucleo.cpp](../Pruebas/UE/nucleo.cpp) con GCC y avisos como errores, comprueba los datos contra los GLB y vuelve a confrontar perfiles e implantaciones. El registro ejecutado está en [resultados.txt](../Pruebas/UE/resultados.txt). Con Node 22.12 o posterior, el ensayo [paridad.mjs](../Pruebas/UE/paridad.mjs) contrasta las reglas de la web con la muestra incluida. Sin Node, C++ compara las respuestas contra esa muestra ya generada. Estas herramientas son externas al cliente.

| Comprobación fuera del motor | Resultado |
|---|---|
| Corral antes de Inés, testigo sin confesión | Queja, restitución y cobro único |
| Pacto sin Sancha, guardar tras S1 y recargar | Entrega de S2, un solo viaje pendiente y rechazo de duplicados |
| Acusación por el aro, silencio y reparación | La investigación sigue abierta y la cola no se borra al reparar |
| Memoria local y noche | Contacto y demora por emisor, visita recordada en la zona |
| Persistencia | 16 registros inválidos rechazados, 80.000 transiciones con semilla 1300 y vuelta por el formato de estado |
| Regla de atribución | 128 combinaciones, invariancia ante el aro y la reparación |
| Reglas web y C++ | 7 guiones con 104 estados, 4.576 valores y 3.536 menús idénticos en el conjunto ensayado. Se probaron 17 sitios, 38 acciones y dos distancias de la mula |
| Puntos de control | 9 historias, 88 acciones y 43 campos por registro. Los [18 apoyos](../Pruebas/UE/puntos.csv) de Elvira y la mula tienen holgura en planta frente a las huellas estáticas ensayadas |
| Continuidad | Oferta y cobro único de Inés, turno de Sol, reparación sin restituir el anticipo, efectos conservados tras dos noches |
| Reloj | 47 minutos de juego por 100 segundos activos, a 30, 60 y 120 Hz con pausas |
| Guiado | Modelo en planta a 30, 60 y 120 Hz. Mantiene el rumbo hasta las metas y detecta un atasco introducido en la prueba. Sin motor ni respuesta de colisión |
| Implantación en planta | 28 posiciones de ensayo, holgura radial mínima de 0,710 m frente a las huellas y obstáculos de laboratorio en la [tabla](../Pruebas/UE/implantacion.csv) |
| Figuras y anclajes | 25 recursos y cinco ciclos. Error entre ancla calculada e importada menor de 0,001 mm en la simulación sobre suelo plano |
| Apoyo simulado | Se observa deslizamiento residual. En el umbral de apoyo de 7 mm, el desplazamiento longitudinal máximo entre muestras de 1/240 de ciclo es de 3,30 mm para Elvira y 5,24 mm para la mula |
| Firme | Más de 1,2 millones de comprobaciones de vértices y centros, diferencia numérica máxima inferior a 0,009 mm frente a las dos separaciones gráficas previstas |
| Objetos PNOA | Cajas en 360 orientaciones y radio de tronco frente a las dos cápsulas en planta |
| Llegada de la mula | Eje, giro lateral, pausa y destino a 30, 60 y 120 Hz. Al rodear a Elvira quieta se midieron 1,47 m mínimos entre centros en el modelo en planta |
| Ramal | Seguimiento con y sin carga, bloqueo de escaleras, aproximación y giro lateral. La separación en la guía del Trigo queda entre 2,26 y 2,56 m en el modelo sin colisiones |
| Audio PCM | 10 segundos a 24 kHz sin saturaciones en la señal sintética |
| Rendimiento | Probada la aritmética de los percentiles con cinco muestras artificiales. CPU, GPU, memoria y tiempos de ejecución reales de UE sin medir |

Se hizo una pasada adicional del núcleo con `-fsanitize=undefined,address -fno-omit-frame-pointer`, sin diagnósticos al finalizar. Estos resultados corresponden a módulos portables. No incluyen el serializador de `USaveGame`, Chaos, el render, el mando, el editor ni el módulo de Unreal. La inspección de la documentación de Epic cubrió [mallas procedurales](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ProceduralMeshComponent/UProceduralMeshComponent/CreateMeshSection?application_version=5.5), [Enhanced Input](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/EnhancedInput/UEnhancedInputComponent/BindAction?application_version=5.5), [audio procedural](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/Sound/USoundWaveProcedural?application_version=5.5) y [mapas de editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/LevelEditorSubsystem?application_version=5.5).

### Trayectorias y segundo saco

El [ensayo de marcha en planta](../Pruebas/UE/recorrido.cpp) lee las huellas, troncos, coches, cuerpos y escaleras mediante [contacto.py](../Pruebas/UE/contacto.py). Utiliza los mismos cálculos de guiado y ramal que el adaptador al motor. Conserva las personas en sus puestos y tres clientes en la cola. En la Subida aislada omite las figuras. La inclinación se calcula en la cara del terreno bajo el centro del apoyo. No predice cómo resolverá el motor los contactos de la cápsula con caras contiguas ni la transición entre pendientes.

Se completaron los tres itinerarios a 30, 60 y 120 Hz. En el porte cargado desde el punto 5 se recorrieron unos 139,3 m en 94,3 s. El margen mínimo en planta de la mula fue de 18,2 cm ante la parte 0817. Al llegar al Trigo, Elvira quedó a menos de 1,75 m de Inés y la mula a menos de 2,87 m. En el simulador se comprobó además la descarga y el desenlace privado. La mayor inclinación de cara muestreada en la Subida fue de 46,13°, próxima al límite de marcha de 46,5° previsto para esta prueba.

### Coste de lectura y animación en CPU

El [registro del ensayo](../Pruebas/UE/Coste.txt) conserva la identificación del procesador, el compilador, la huella de las mallas y el máximo de memoria del proceso. Ejecuta `bash Pruebas/UE/medir.sh` para repetirlo. Con los datos en memoria y un único hilo se mide la validación del archivo de geometría en 25 iteraciones y la transformación de vértices y normales de cinco ciclos en 900. Se excluye la primera vuelta de calentamiento.

El [programa](../Pruebas/UE/coste.cpp) también muestrea las dos rutas cada 0,5 m y cuenta los triángulos cuyas cajas tocan el campo visual con la cámara teórica. Esto permite comprobar cuánto se puede descartar al separar las mallas. No reproduce oclusión, cambios de brazo, movimiento de otros actores, creación de componentes, Chaos, transferencia a GPU ni renderizado. La prueba no acredita una tasa de fotogramas.

## Repetición y pruebas pendientes en motor

1. Ejecuta `Preparar.ps1 -Pruebas` con el motor indicado. Revisa `Saved/InformesUE/<fecha-hora>/index.json` y las pruebas de [automatización](../Source/Sepulveda/Tests/SepulvedaTests.cpp). Incluyen los tres desenlaces, la geometría, los ciclos, los puntos de prueba y una vuelta de USaveGame en memoria. El script comprueba que las cinco pruebas se hayan superado.
2. En `L_Vacio` y `L_Recursos`, mide con cámara, hora, resolución y calidad iguales. Comprueba en cada figura la escala humana, el pivote, la sombra, el sol, la cámara, la colisión, el movimiento y el coste incremental. Añade `-Recurso=7` para aislar la mula o emplea otro ID de 0 a 24 en [la tabla de recursos](../Pruebas/UE/recursos.csv). El banco individual conserva una caja de colisión aproximada. `-Patron` añade la referencia humana de Elvira y una regla de dos metros. `-HoraSolar=9` admite horas enteras de 0 a 23. La ejecución y sus capturas están pendientes.
3. En `L_PasoLab` prueba Plaza del Trigo, borde de Plaza de España, Barbacana y Azogue con `-SinGuardar -Capturas`. Recoge el ramal, crúzate con los vecinos, suelta la mula y gira la cámara en la curva. Continúa a velocidad natural hasta llegar. Contrasta los encuadres con los obtenidos al activar el recorrido guiado.
4. Repite sin captura con `-SinGuardar -Medir=120`. El intervalo se computa entre ticks del personaje con reloj monotónico, incluidas las pausas de interacción. El archivo en `Saved/Ensayos` incluye los pies y la cámara en UTM, la longitud real y prevista del brazo, el campo horizontal, mediana, p95, p99, máximo, porcentaje sobre 16,667 y 33,333 ms, resolución de ventana y memoria física del proceso al terminar. El valor de `-Medir` se expresa en segundos. Si se piden ambas opciones, prevalece la medición. Para separar CPU y GPU usa Unreal Insights y `-trace=cpu,gpu,frame`. Registra modelo de GPU, resolución interna, escalabilidad y versión del controlador. No hay una prueba de 60 fps aprobada.
5. En `L_Subida -Laboratorio` recorre ambos sentidos sin corte. Contrasta los apoyos y la cámara en los dos puntos de vista. Repite con la geometría del MDT05 original. Los escalones reales, descansillos y barandillas requieren registro sobre el terreno.
6. Juega los casos de la tabla en perfiles separados, cierra el proceso tras S1, vuelve con el mismo perfil y comprueba la cola, el pan, el horario y los trabajos. Rechaza una pasada si el avance exige atravesar una pared o mover un saco sin la mula.

## Regeneración de datos

Las copias de ejecución ya están en [Content/Datos](../Content/Datos/). Solo hace falta reconstruirlas cuando cambian los originales. Abre siempre una copia del archivo de Blender.

```bash
cp BaseOriginal/Base_Sepulveda/Sepulveda.blend /tmp/Sepulveda_exportacion.blend
blender -b /tmp/Sepulveda_exportacion.blend --python-exit-code 1 --python Pruebas/UE/exportar.py
bash Pruebas/UE/actualizar.sh
```

[actualizar.sh](../Pruebas/UE/actualizar.sh) reconstruye las copias de ejecución y las tablas, genera la muestra de paridad con Node cuando está disponible y ejecuta la batería completa. Para integrar cambios de los estudios basta esa última orden, sin volver a abrir Blender. Solo se necesita volver a exportar la maqueta si cambia la copia de referencia o la envolvente del Azogue.

Las carpetas bajo `Arte` salvo `Temporal` pueden aportar modelos adicionales mediante parejas `Nombre_ensayo.glb` y `Nombre_ensayo.json`. El conversor admite glTF binario 2.0, metros, origen local compartido, nodos con traslaciones y primitivas trianguladas con POSITION, NORMAL y COLOR_0. Se conserva el factor de color, la rugosidad y el metal del material. Los estudios se convierten en mallas procedurales. Las primitivas se registran como componentes independientes para permitir el descarte fuera de cámara. Las áreas de pavimento más densas se agrupan en celdas de 16 m conservando los atributos de sus vértices. La implementación actual no utiliza Nanite. El perfil predeterminado tiene iluminación dinámica directa y Lumen desactivado, a falta de una prueba de hardware.

La ficha de cada lote adicional identifica en `sustituye_visual` las partes a ocultar y en `sobre_parte` aquellas que conservan el soporte actual. Ambos son arrays de enteros. El campo opcional `mobiliario` apunta a otro JSON local con una lista de obstáculos. Cada obstáculo tiene un contorno convexo sin cierre, de 3 a 32 pares XY en `puntos`, y un `alto` en metros. Los prismas de colisión siguen la base del terreno de ensayo en cada esquina, incluidos los remates triangulares del murete de Santos. Se conservan las colisiones catastrales. Los contornos de mobiliario y los pretiles son aproximaciones provisionales.

Los archivos SPL son formatos de intercambio propios con identificador de versión y números en orden little-endian. [integrar.py](../Pruebas/UE/integrar.py) vuelve a leer las geometrías, los metadatos de estudio, las capas de superficie y vuelo, los rangos de animación y los datos compartidos. El lector portable rechaza cabeceras, límites e índices incompatibles. Tras modificar un modelo, repite el contraste con los metadatos y conserva el registro de su procedencia.

Se mantienen separados los productos de la Dirección General del Catastro, el MDT05, LiDAR y PNOA de IGN y los ejes © colaboradores de OpenStreetMap, ODbL 1.0. Las transformaciones, dudas y referencias de los estudios se documentan en [Fuentes](Fuentes.md), [Figuras](Figuras.md), el inventario general de licencias y el LEEME de la base. El código utiliza herramientas estándar del motor. No incluye una copia del motor ni recursos comerciales de Epic.
