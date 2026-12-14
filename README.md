# SEPÚLVEDA — EL PESO DEL AGUA

**Sepúlveda de hoy. Una historia de 1300.**

Elvira, arriera, llega al Trigo. Ocho sacos salieron del horno y solo seis llegaron al molino. El alcalde ya encontró el molino sin aro. Para saber qué ocurrió con el porte habrá que seguir otra pista.

## Hito 02 · Jugar en el navegador

**[Descargar Sepulveda.zip](Jugar/Sepulveda.zip)** · [Controles y ayuda](PrototipoWeb/JUGAR.txt) · [Prueba del ZIP](Pruebas/Web/Hito02/prueba.json) · [Fuentes y licencias](Docs/Fuentes.md)

1. Pulsa **Download raw file** en GitHub. Extrae el ZIP y abre **Jugar.html** en Chrome o Edge de escritorio con WebGL 2. El juego incluye los recursos y trabaja sin conexión.
2. Usa **WASD** para andar, **Mayús** para correr y arrastra el ratón para mirar. **E** sirve para hablar y examinar, **R** para el ramal, **J** para el cuaderno y **M** para el mapa. **V** cambia la vista y **U** oculta la interfaz.
3. En **H → Importar JSON**, elige la partida **06** para probar la última entrega sin recorrer la misión entera. Acércate a Inés y pulsa **E**. Mientras sostienes el saco puedes cancelar con **Esc**. La importación sustituye el autoguardado. Guarda una copia manual antes de cambiar de partida.
4. En **H → Ensayos de movimiento**, prueba la Subida El Salvador a pie. El ensayo conserva tu partida en pausa. En **M** puedes comparar las capas de terreno y edificación.

![Elvira y su mula por Barbacana](Docs/Capturas/Barbacana.jpg)

[Ver la Puerta del Azogue](Docs/Capturas/Azogue.jpg) · [Ver la Subida El Salvador](Docs/Capturas/Subida.jpg) · [Ver la descarga en el Trigo](Docs/Capturas/Descarga.jpg)

### Alcance de la prueba

La versión jugable utiliza Three.js. El relieve central parte del LiDAR de 2025 y conserva lagunas interpoladas. Las fachadas modeladas son estudios de alzado. La abertura bajo el Azogue sigue pendiente de medición. La subida tiene pendiente y firme provisionales, con los peldaños por levantar. La opción de volúmenes iniciales permite reproducir el corte de la ruta a la altura de la parte 0591.

Se ejecutaron dos recorridos con simulación a 60 Hz en Chromium. También se ensayaron la cancelación, la entrega del segundo saco, el paso al segundo día y la recarga. Los 60 Hz indican el ritmo del cálculo del movimiento. El rendimiento de dibujo se mide aparte. El proyecto de Unreal Engine 5 está en desarrollo y queda pendiente su compilación en el motor.

## Hito 03 · Ver el terreno y contrastar las fechas

**[Descargar los tres visores](Datos/Inspeccion.zip)** · [Ficha imprimible para El Salvador](Arte/Subida/Campo.pdf) · [Prueba del cuaderno](Arte/Subida/prueba_campo.json)

Abre **Nube2025.html** para recorrer la nube de puntos del centro, **Barbacana.html** para inspeccionar el desnivel o **Subida.html** para anotar los peldaños por tramos. La ficha admite dos recuentos independientes y señala discrepancias. Funciona localmente y no envía las fotos.

![Puntos LiDAR de la Plaza del Trigo y su entorno](Docs/Capturas/Puntos_Trigo.jpg)

- [Contraste del visor con la copia en Blender](Arte/Geometria/control_blender.json). Se comprobaron 1.123 partes, 7.809 vértices en planta, 90.000 nodos del terreno y 186 ejes representados. Esta comprobación mide la transferencia entre formatos.
- [Procedencia de la nube y perfiles de calle](Arte/Precision/LEEME.md). Las dos superficies difieren en más de dos metros en un tramo de Barbacana. Hay zonas sin suelo visible desde el aire.
- [Cambio detectado en Trigo 5](Arte/Geometria/Techos/control_543.json). En septiembre de 2025 no se observa una cubierta continua en la parte 0543. Al retirar un metro de los bordes, 16 de 58 retornos son de suelo y ninguno es de edificio. El estado actual de la parcela necesita confirmación.
- [Secciones de Barbacana](Arte/Precision/Barbacana/LEEME.md) y [análisis de las interferencias en El Salvador](Arte/Precision/Interferencias/LEEME.md). Los 46 escalones anotados en OpenStreetMap requieren un recuento actual.

## Hito 04 · Proyecto nativo para Unreal Engine 5.5

**[Descargar el repositorio completo](https://github.com/vdevazquez/sepul3d/archive/refs/heads/main.zip)** · [Arranque en el editor](Docs/Unreal.md) · [Pruebas del núcleo](Pruebas/UE/resultados.txt) · [Prueba del paquete reunido](Unreal/Prueba_extraida.txt)

1. Extrae el repositorio. En Windows ejecuta **Unreal/Reunir.cmd**. El programa reúne las cinco partes, comprueba los SHA-256 y extrae el proyecto completo en **Unreal/Editor/Sepulveda**. También puedes abrir la primera parte con 7-Zip, o ejecutar `python Herramientas/reunir.py` y extraer el ZIP resultante.
2. En la copia extraída, consulta **Docs/Unreal.md** y ejecuta el paso de preparación de mapas y materiales para tu instalación de UE 5.5. El conjunto nativo incluye los archivos de ejecución en **Content/Datos**. La raíz de Git conserva el código para revisión. Los archivos binarios se distribuyen en las partes del paquete.
3. En Linux, dentro del proyecto extraído, `bash Herramientas/portatil.sh` verifica las huellas y compila el núcleo con C++20. Los ensayos de planta, las comprobaciones de archivos y el dibujo del navegador se evalúan por separado.

Se comprobaron los 102 archivos de origen del paquete y se ejecutaron 13 pruebas del núcleo al extraerlo en limpio. El entorno de trabajo carece de Unreal Editor. El módulo del motor, la generación de mapas, la física, el rendimiento del juego nativo y el empaquetado para Windows siguen sin comprobar.

## Hito 01 · Los dos sacos

La primera entrega contiene las reglas del caso, sus diálogos, pruebas reproducibles y nueve partidas de control. El prototipo se ejecuta en Three.js. El proyecto de destino es Unreal Engine 5. Los resultados del navegador y del núcleo portátil se documentan por separado de las pruebas que requieren el editor.

- [Historia y fuentes del Fuero](Docs/Historia.md)
- [Guía de la misión con desenlaces](Docs/Mision.md)
- [Pruebas de decisiones](Pruebas/Mision/resultado.json)
- [Partidas para comparar las tres mañanas](Pruebas/Mision/Partidas/)

### Confirmar las reglas

Desde la raíz, con Node.js 24, ejecuta las dos pruebas sin dependencias externas.

```sh
node Pruebas/Mision/comprobar.mjs
node Pruebas/Mision/secuencias.mjs
```

Se probaron 16 casos, las 38 acciones del catálogo y 80 secuencias de 90 acciones. La ubicación de cada saco, los testimonios y las deudas se conservan por separado. La inspección del molino queda fuera de la regla de atribución.

### Tres mañanas en el mismo puesto

| Resolución | Hogazas | Fila | Trabajo |
|---|---:|---:|---|
| Queja pública | 14 | 1 | Inés ofrece un porte |
| Pacto privado cumplido | 12 | 2 | Elvira debe un viaje a Sol |
| Silencio | 3 | 7 | Martín propone reparar más adelante |

![El puesto de Inés al alba tras el pacto privado](Docs/Capturas/08_Alba_privada.jpg)

[Ver la queja pública](Docs/Capturas/07_Alba_publica.jpg) · [Ver el silencio](Docs/Capturas/09_Alba_silencio.jpg)

El trazado utiliza ETRS89 / UTM 30N, EPSG:25830. El origen local es E 437250, N 4572050 y cota 900 m. La escala de trabajo es métrica. Quedan por verificar en campo los alzados, peldaños, descansillos, pasos y elementos urbanos. Las escenas del horno y del molino son decorados de ficción.

Material para pruebas internas. Mantener separados los datos originales, las fuentes con restricciones de uso y las obras derivadas.
