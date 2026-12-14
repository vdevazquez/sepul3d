# Entorno de trabajo y alcance comprobado

Se inspeccionó el paquete original los días 13 y 14 de diciembre de 2026. La carpeta de entrada contenía la orden, la guía y la maqueta con sus datos. No contenía un proyecto de Unreal preexistente. Se conservó la entrada, se trabajó en una copia y se inicializó un repositorio independiente para los hitos de desarrollo.

| Recurso | Resultado observado | Qué permite afirmar |
|---|---|---|
| Sistema | Debian 13.7 x86-64, Linux 6.18.64, KVM, CPU AMD EPYC 9V74, cuota de 4 núcleos lógicos, 16 GiB de RAM. Disco virtual de 32 GiB con 28 GiB disponibles durante las pruebas. | Servidor de trabajo compartido. La cuota y la carga simultánea afectan los tiempos. |
| Aceleración gráfica | Sin dispositivo visible en `/dev/dri`. Chromium devuelve ANGLE con SwiftShader o Mesa llvmpipe según los parámetros. | Se utilizó WebGL 2 por software. GPU física, VRAM y tiempos de GPU de destino sin medir. |
| Blender | 4.3.2 en modo de fondo. Importación y exportación glTF 2.0, mallas con BMesh, rayos de control y render de prueba por CPU. | Apertura de una copia de la maqueta, creación de estudios en metros y comprobación de exportaciones. No se exige un complemento de pago. |
| Unreal | No se encontró UnrealEditor, UnrealBuildTool, UnrealEditor-Cmd, instalación de motor ni plantilla local. No hay .NET ni Clang en el entorno de trabajo. | Proyecto C++ orientado a 5.5. No se verificaron UHT, Blueprints compilados, Chaos, Lumen, cocinado, ejecutable ni FPS en UE. [Pasos de integración](Unreal.md). |
| C++ | GCC y G++ 14.2.0 | Pruebas portátiles independientes del editor. No sustituyen la compilación del módulo de Unreal. |
| Prototipo de control | Node 24.22.3, npm 11.19.1, Three.js r170, esbuild 0.28.2, fzstd 0.1.1 | Código empaquetado para uso local. No se solicita acceso externo desde el juego. |
| Navegador | Chromium 156.0.8078.79, Playwright 1.62.0 | Interacción por teclado y ratón. La página de prueba se sirve en memoria con la red interceptada. La configuración de prueba local de Chromium no es un requisito para jugar. |
| Procesado de datos | Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Shapely 2.2.0, laspy 2.7.0, lazrs 0.9.0, Pillow 13.0.0, ReportLab 4.4.9. Para SIG, Python 3.13.5 con GDAL 3.10.3 | Nube, perfiles, triangulación, tablas, cuadernos y pruebas. Los scripts de Blender usan el Python incluido en Blender. |
| Vídeo y sonido | FFmpeg / ffprobe 7.1.5, Web Audio | Captura continua de pantalla y audio del navegador. Las secuencias a paso fijo se identifican aparte. |
| Repositorio | Git 2.56.1, Git LFS 3.6.1. Repositorio privado del autor. | Entregas por hitos. Los archivos grandes se reúnen localmente con comprobación SHA-256 cuando hay que dividirlos. |

## Reunión de los archivos

Para la visita basta con descomprimir `Jugar/Visitar.zip`. Las instrucciones de la [visita libre](Villa.md) describen el montaje opcional en alta resolución y las mediciones sobre CPU. Para trabajar con todas las fuentes, en la prueba del hito 07 el árbol descargado ocupó 1,90 GB y el árbol con los recursos reunidos ocupó 4,10 GB antes de instalar dependencias, sin incluir la carpeta de Git. Conviene reservar espacio adicional para el archivo descargado y los temporales de extracción. `Herramientas/restaurar.py` libera cada ZIP temporal en cuanto termina de leerlo.

En Linux se instaló temporalmente PowerShell 7.4.19 y se ejecutó el código de ambos Reunir.cmd y de Montar_Villa.cmd desde carpetas de prueba con espacios y acentos. Se rechazaron una parte dañada y un ZIP modificado. También se ensayó la sustitución de una ortofoto del montaje territorial. La segunda ejecución en un proyecto abierto conservó los cambios locales. Quedan por probar el doble clic en Windows y el intérprete cmd.exe. [Registro de la prueba](../Pruebas/Ensamblaje.json).

Las pruebas de juego se realizaron con el contenido descomprimido en memoria en el origen de bucle local de Chromium. No se pudo evaluar el origen file en este navegador administrado. Los navegadores de otros equipos pueden separar los guardados por origen. El menú H permite transferir una partida mediante JSON.

## Acceso a fuentes

Se accedió a los servicios públicos de IGN, OSM, Catastro y Junta de Castilla y León / ITACyL, a fondos públicos de historia y a fotografías autorizadas. El portal del CNIG solicitó una verificación humana. Se obtuvieron los ficheros de altimetría por las vías públicas de Castilla y León. No se usaron credenciales del autor para estas consultas. Las fotos externas catastrales consultadas quedan fuera de las entregas. Los resultados y los intervalos observados de vídeo externo se documentan en [Fuentes](Fuentes.md).

El juego y sus elementos de ensayo se hicieron con código, datos permitidos y modelos propios. No se usaron servicios de generación de pago ni claves de terceros. Gasto contratado en esta sesión de producción de recursos, 0 €. La ausencia del editor impide comprobar una licencia de instalación de Unreal o dar por probados sus complementos. No se distribuye ningún componente del motor de Epic.

## Reparto y criterio de revisión

Se dividió el trabajo en geometría y Blender, fotointerpretación y fuentes, Subida y medición, misión y pruebas, figuras y apoyos, Unreal e integración. La dirección reunió la georreferenciación, los ensayos de cámara y movimiento, presentación, iluminación, sonido y guardado. Revisores independientes recibieron comparaciones anónimas. Las revisiones automáticas internas, las revisiones visuales y las pruebas con personas de Sepúlveda se consignan por separado. Estas últimas siguen pendientes.
