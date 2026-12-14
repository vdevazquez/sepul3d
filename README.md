# SEPÚLVEDA — EL PESO DEL AGUA

**Sepúlveda de hoy. Una historia de 1300.**

En la curva de Los Fueros aparece una mula sin arriero. De la grupa cae trigo. En el puesto de la plaza, Inés cuenta ocho sacos. En la tablilla del molino hay seis cortes. Elvira tiene hasta mañana para decidir qué hacer con la diferencia.

**[Descargar Los dos sacos para PC · ZIP de 9,78 MB](Jugar/Sepulveda.zip)** · [Controles](PrototipoWeb/JUGAR.txt) · [Guía de la misión](Docs/Mision.md) · [Resultados de las pruebas](Docs/Pruebas.md)

![Elvira y la mula en la entrada a la Plaza de España, durante el recorrido de control](Docs/Capturas/Espana.jpg)

## Jugar al quinto hito

En GitHub pulsa **Download raw file** en la página del ZIP. Extrae la carpeta y abre **Jugar.html** en Chrome o Edge de escritorio con WebGL 2. El prototipo de Three.js lleva dentro la escena, la historia, la música y los efectos. Puedes jugar sin conexión. La primera tecla activa el audio. Si el navegador limita los archivos locales, sirve la carpeta descomprimida con `python -m http.server 8240 --bind 127.0.0.1` y abre [la copia local](http://127.0.0.1:8240/Jugar.html).

| Acción | Teclado y ratón | Mando estándar |
|---|---|---|
| Andar y correr | WASD y Mayús | Palanca izquierda y gatillo derecho |
| Mirar | Arrastrar el ratón | Palanca derecha |
| Hablar, elegir, examinar | E, números o clic | A y cruceta |
| Tomar o soltar la mula | R cerca de la cabeza | X |
| Mapa y comparaciones | M | Y |
| Volver o cancelar la carga | Esc | B |
| Ojos a 1,65 m o tercera persona | V | RB |
| Cambiar la distancia | Rueda | Consulta los controles en H |

**J** abre el cuaderno de Elvira y los folios del Fuero. **T** permite esperar, descansar o pedir ayuda con la mula. **H** reúne ajustes, reasignación, copias y ensayos. **U** oculta la interfaz. Si la cámara tarda en responder, activa **H → Ahorro gráfico**. Se conserva la geometría, con luz simplificada y menor resolución interna. El mando se probó por simulación.

### Tres pruebas con las manos en los controles

1. **Seguir la pista.** Empieza una partida nueva. Sigue a la mula sin sujetarla o toma el ramal con R. Puedes hablar con Inés, buscar a Martín o ir por tu cuenta al Azogue. El diario distingue las cosas vistas de las oídas. Al hablar con Lope, prueba a acusar solo por el aro.
2. **Cancelar una entrega.** Guarda una copia manual o exporta tu partida. En **H → Importar JSON**, elige **06_Ultima_entrega.json** en `Partidas`. Usa E junto a Inés y entrega el saco derecho. Pulsa Esc a mitad de camino y comprueba que sigue en la mula. Vuelve a entregarlo y deja que termine. Al recargar se conservan la mañana siguiente y el porte que debes. Cada importación cambia el autoguardado.
3. **Comparar mañanas.** Carga las partidas 07, 08 y 09. Cuenta las hogazas y la cola, habla con Inés y mira el horario. La 10 enseña las consecuencias de reparar tarde. Las escenas opcionales del horno y del molino son decorados del relato. Los habitantes y el pleito son ficticios.

| Al descargar el segundo saco | Si se deja pasar la noche |
|---|---|
| ![Elvira sostiene el saco](Docs/Capturas/Descarga.jpg) | ![Tres hogazas y siete personas](Docs/Capturas/09_Alba_silencio.jpg) |

## La villa y sus límites

El [contraste de la copia en Blender con el visor](Arte/Geometria/control_blender.json) cubre **1.123 partes catastrales**, 7.809 vértices en planta, 90.000 nodos de relieve y 186 ejes dibujados. Un edificio puede ocupar varias partes. Se trabaja a escala 1:1 sobre ETRS89 / UTM 30N, EPSG 25830, con origen E 437250, N 4572050, cota 900 m. Blender usa este, norte y altura en metros. Unreal usa norte, este y altura en centímetros. Las comprobaciones de transferencia entre formatos se distinguen del error respecto a la calle.

| Recorrido | Qué se puede revisar | Qué queda en estudio |
|---|---|---|
| [Trigo](Docs/Capturas/Trigo.jpg) y [España](Docs/Capturas/Espana.jpg) | Ayuntamiento, antigua cárcel, soportales, castillo, balcones, puestos y pavimentos | Color y detalle de frentes, alcance de terrazas, cambios recientes de obra, rasantes ocultas |
| [Barbacana](Docs/Capturas/Barbacana.jpg) y [Azogue](Docs/Capturas/Azogue.jpg) | Eje de Barbacana de 94,81 m. Continuidad hasta el Museo por el paso de ensayo | El volumen inicial 0591 cierra el paso. La posición de las jambas, luz de paso y encuentro con la pendiente necesitan levantamiento |
| [Subida El Salvador](Docs/Capturas/Subida.jpg) y [explanada](Docs/Capturas/Salvador.jpg) | Prueba independiente de ida y vuelta a pie en **H → Ensayos de movimiento**. Eje de 92,83 m y subida estimada de 20,89 m | Los 46 peldaños anotados en OpenStreetMap requieren recuento. El perfil de marcha aún suaviza cantos. Las seis caras del acceso oriental corresponden a otro tramo |

**La reproducción edificio a edificio sigue abierta.** En el [registro de 2.901 tramos candidatos](Arte/Geometria/Frentes.csv) hay 130 aproximados, 2.771 pendientes y **0 con comprobación completa en calle**. En [Tomas.csv](Arte/Geometria/Tomas.csv) se priorizan 265. Se mantienen paños neutros donde faltan pruebas. El modelo no permite decidir por sí solo si un acceso real es transitable.

- **M → Buscar una fachada** abre el registro, las coordenadas y los apuntes de campo. Exporta los apuntes antes de cerrar. Se guardan aparte de la historia.
- **M → Fotos reales y modelo 3D** permite deslizar la separación entre cinco fotografías y la escena. **M → Comparar fachadas a pie de calle** compara dos modelos desde 90 puntos. Pulsa F para cambiar de colección y C para ver ambos lados por separado. Las dos mitades de C90 y C93 proceden del juego.
- El mapa permite recuperar la maqueta y el relieve originales por separado. También conmuta los vehículos aparcados interpretados sobre julio de 2023.
- [Visor de la nube de 2025 y controles de campo](Datos/Inspeccion.zip) · [Cuaderno imprimible de El Salvador](Arte/Subida/Campo.pdf) · [Análisis de la geometría, los errores y las fechas](Docs/Geometria.md).

| C90 · Los Fueros | C93 · Levante |
|---|---|
| ![Catastro y alzado de ensayo de Los Fueros](Docs/Capturas/C90.jpg) | ![Catastro y estudio de la iglesia](Docs/Capturas/C93.jpg) |

## Abrir los proyectos

[Descargar el repositorio completo](https://github.com/vdevazquez/sepul3d/archive/refs/heads/main.zip) para editar, reconstruir o investigar. Para jugar basta el [ZIP pequeño](Jugar/Sepulveda.zip). Conserva juntos los archivos numerados de cada carpeta. Extrae en una ruta corta como `C:\Sepulveda`. Es recomendable reservar 5 GB antes de reconstruir todos los recursos, además del espacio de los programas.

| Objetivo | Procedimiento en la raíz del repositorio extraído |
|---|---|
| Blender 4.3 | En Windows abre `Blender\Reunir.cmd`. Abre `Blender/Villa/Arte/Geometria/Estudio_Sepulveda.blend`. Para disponer también de la maqueta original y las escenas editables usa `python Herramientas/restaurar.py --web --blender`. |
| Unreal Engine 5.5 | En Windows abre `Unreal\Reunir.cmd` y trabaja en `Unreal/Editor/Sepulveda`. Otra opción es `python Herramientas/restaurar.py --unreal` y trabajar en la raíz. Sigue la [preparación del editor y los mapas](Docs/Unreal.md). |
| Juego y visores | `python Herramientas/restaurar.py --web` recupera los recursos del prototipo, el visor de fachadas y el cuaderno de Coloma. Abre `PrototipoWeb/Jugar.html`. |
| Vídeos de prueba | `python Herramientas/restaurar.py --videos` deja los MP4 en `Pruebas/Tomas/Distribucion`. Corresponden a versiones de trabajo anteriores. [Reloj y método](Pruebas/Tomas/LEEME.md). |
| Todo | `python Herramientas/restaurar.py --todo` y después `python Herramientas/restaurar.py --todo --verificar`. Los visores con imágenes contiguas requieren conservar las carpetas. Usa Python 3.11 o posterior. |

El repositorio almacena los lotes pesados en ZIP con índices SHA-256. El restaurador verifica los archivos, conserva los cambios locales y se detiene ante una copia diferente. Los enlaces a archivos de taller, imágenes de prueba y visores incrustados dentro de los lotes funcionan tras la restauración. [Índice de lotes](Datos/Recursos.json) · [Entorno y herramientas](Docs/Entorno.md).

**Estado del motor definitivo.** La entrega nativa incluye el proyecto C++, datos de ejecución, controles de entrada, cinco mapas configurables por script y pruebas. Los 275 archivos de la distribución del editor se comprobaron tras reunirla en limpio. Se ejecutaron las pruebas del núcleo portátil. Falta compilar el módulo en UE5, crear los mapas y Blueprints en el editor, validar colisión, iluminación y rendimiento y empaquetar Windows. Aquí no hay Unreal Editor ni una GPU física visible. Las capturas de partida corresponden a Three.js.

## Producción y verificación

- [Cómo se jugó y cómo repetir las pruebas](Docs/Pruebas.md) · [Prueba del ZIP](Pruebas/Web/Hito05/prueba.json) · [Rendimiento](Docs/Rendimiento.md) · [Controles de C++](Pruebas/UE/resultados.txt).
- [Historia y manuscrito](Docs/Historia.md) · [Personajes y animación](Docs/Figuras.md) · [Sonido](Pruebas/Sonido/LEEME.md) · [Luz y materiales](Arte/Luz/LEEME.md).
- [El vuelo de Coloma](Arte/Coloma/LEEME.md) es un ensayo de investigación separado. El [diseño de campaña](Docs/Campaña.md) conserva los capítulos posteriores. La montura se ensaya aparte de la misión principal.
- [Licencias y atribución](LICENCIAS.md) · [Procedencia y fechas](Docs/Fuentes.md) · [Próximo control](SIGUIENTE.md).

Obra derivada de productos del IGN y del SCNE, PNOA, LiDAR, MDT05 y MDT25 bajo CC BY 4.0. © Junta de Castilla y León / ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, datos transformados sin carácter oficial. © [Colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Fotografías, autores, fechas y condiciones individuales en el [registro](Arte/Referencias/Fotografias.csv).
