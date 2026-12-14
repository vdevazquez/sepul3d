# Alfonso VI 1 · El hastial, la curva y el rellano

[Comparar las dos vistas de Blender](Comparar.html) · [Mediciones de la fachada](Ajuste.json) · [Pretil](Curva.json) · [Huella del rellano](LecturaPeana.json) · [Fuentes](../../../Docs/Fuentes.md)

Camina desde la Barbacana hasta la curva de Alfonso VI. El número 1 queda al norte de la calle. Desde la calzada se distinguen los dos balcones altos, el inferior compartido y el hueco enrejado. Al volver hacia la Puerta del Azogue, el suelo se eleva junto al patio y al carro del corral. El juego conserva este desnivel.

Todas las posiciones están en metros. Se parte de E 437250, N 4572050 y H 900 en ETRS89 / UTM 30N. Blender emplea este, norte y cota. El GLB y Three.js emplean este, cota y norte con el signo cambiado. La rejilla es la de medio metro que se deriva de la campaña de 2025.

## Inventario del tramo

| Pieza | Comprobación | Pendiente |
|---|---|---|
| F0556-00-005 y 004 | Encuentro de dos paños con el lateral visto en la ficha 572. Conserva los vuelos, el hierro y las cadenas de las esquinas como interpretación | Anchura y profundidad de vanos, remates, persianas, acabado, cableado y placa comercial actual |
| F0554-00-005 | La nube registra cubierta y suelo en un mismo pulso. Ninguna de seis parejas permite justificar otra puerta en el cuerpo de fondo | Levantar patio y acceso desde espacio público |
| Curva | Pretil de 11,91 m. Catorce tramos. La coronación pierde 82 cm entre sus extremos. Las dos caras quedan separadas por unos 65 cm | Confirmar la planta, el encuentro con el pavimento, la anchura, los extremos y cualquier cierre superior |
| Peana | Base en el rellano, 2,64 m² y cota local superior de 76,391 m. Entre 36 y 59 cm visibles junto al borde de la huella | Comprobar la planta, el perfil, la posible inscripción y el material |
| Escultura de bronce | Instalada en agosto de 2024. Cinco retornos elevados localizan su zona aproximada | **Pendiente**. Sin reproducción, silueta, personaje ni colisión elevada. Revisar 17 visuales de aproximación al carro si se completa el entorno |

El mobiliario medieval de la misión pertenece al juego. La documentación de la instalación contemporánea sirve para localizar el volumen ocupado. Los vecinos históricos o actuales no participan en el relato ficticio por esa razón.

## La vista lateral y su control

El [Catálogo de protección, ficha 572](https://servicios.jcyl.es/PlanPublica/openFichero.do?cFicheroId=83416), pp. 414 y 415, permite leer seis huecos en la fachada lateral. La foto del número 1 de la Dirección General del Catastro del 14 de abril de 2015 confirma la puerta en el frente, pero la pared lateral se lee mejor en la ficha. Las fotografías de consulta quedan fuera de este directorio.

En el [comparador](Comparar.html), «Fachada» reproduce el encuadre de trabajo sobre la foto histórica, de 390 × 519 píxeles. Al activar «Ver 12 marcas», el aro ocre señala una lectura en la ficha y el punto verde la proyección del vértice más próximo del vano en la primitiva Madera. La mediana es 3,98 px y el máximo 6,47 px. Un detalle aparte, el centro del farol, queda a 5,07 px. Las marcas intervienen parcialmente en el ajuste. Con la profundidad asumida, el percentil 95 de los doce residuos equivale a 15,85 cm. Se desconoce la cámara real y la incertidumbre de la pared. **La tolerancia de 15 cm de los huecos queda por verificar.**

«Desde la calle» reconstruye la cámara del segundo 85 de la marcha por medio de siete rayos virtuales. La coincidencia sirve para volver al encuadre del juego. En ambas vistas se aísla el cambio del hastial con el montaje previo a incorporar Curva y Peana.

El estudio actualizado incorpora el [pretil visto desde la curva](../../Geometria/Capturas/Piloto_C103.png) y la [base en el rellano con la Puerta del Azogue al fondo](../../Geometria/Capturas/Piloto_C104.png). Las dos cámaras sitúan el objetivo a 1,65 m sobre la rasante. Las traseras pendientes de contraste conservan el volumen de referencia.

El [contraste de los vuelos](Contraste.json) distingue agosto y septiembre de 2018. En septiembre hay dos agrupaciones de cinco y cuatro devoluciones compatibles con los salientes. La cobertura de 2025 y la pasada de agosto de 2018 no ofrecen el mismo respaldo. La distancia mínima en planta entre el canto de balcón y la huella de la parte vecina se estima en 11,62 cm. El vuelo inferior queda al menos 2,90 m sobre la rejilla.

La [prueba de integración](Integracion.json) conserva bit a bit las posiciones, normales, coordenadas de textura y colores en los tres vértices de cada uno de los 39.808 triángulos de control. El lote [Alfonso de Geometría](../../Geometria/Alfonso_ensayo.blend) pasa a 42.580 triángulos y seis primitivas. El ensayo lateral aislado de 2.772 triángulos se puede volver a construir con `hastial.py`.

## El pretil de la curva

[Escena de Blender](../Curva_ensayo.blend) · [GLB](../Curva_ensayo.glb) · [Secciones de contacto](Prismas.json) · [Control de malla](Solidos.json)

La ventana de estudio abarca X entre 20,70 y 32,72 m e Y entre 71,545 y 75,51 m. Se toman retornos de clase 3 del vuelo de septiembre de 2025 cuyo desnivel sobre la rejilla sea de 0,50 a 1,20 m. En 2018 se amplía la lectura a las clases 1, 3, 4 y 6. En los tres vuelos se reservan como suelo las clases 2 y 11.

El eje en planta se ajusta con una cúbica, la cota con una cuadrática. El perfil se controla por estaciones y los cambios de dirección se resuelven con aristas compartidas. El sólido incluye diez vértices por sección y un pequeño redondeo de coronación.

| Campaña | Altos en huella / leídos | Suelo dentro / leído | Desvío vertical absoluto mediano / P95 sobre todos los altos |
|---|---:|---:|---:|
| 15/08/2018 | 8 / 14 | 0 / 22 | 5,6 / 11,8 cm |
| 13/09/2018 | 6 / 11 | 0 / 19 | 9,7 / 21,6 cm |
| 13/09/2025 | 32 / 39 | 0 / 190 | 2,8 / 10,4 cm |

En el cálculo de sensibilidad de 2025 se aparta sucesivamente una franja de 2 m en X para repetir el ajuste. El error absoluto combinado sube a 3,0 cm de mediana, 12,0 cm de P95 y 30,3 cm de máximo. Los siete retornos que quedan fuera de la planta ensayada distan de ella entre 1 y 15 cm. No se convierte la clase de los retornos en un diagnóstico de material. Tampoco se incorporan los ecos débiles de mayor altura como si fueran una barandilla.

La comparación independiente con la parte inferior de la ficha 572 **muestra una discrepancia**. El pie del arranque queda unos 32 px a la derecha y 25 px más abajo. En los puntos de solape, la arista alta queda unos 11 a 19 px más baja. Puede haber diferencias de cámara, fecha de obra o geometría. No se cambia la pendiente del suelo para hacer coincidir la foto.

En el motor se emplean catorce prismas que comparten lados. Cada uno toma la mayor cota de sus extremos. Respecto de la interpolación del eje, la sobreestimación vertical de la colisión llega a 8 cm. El bisel afecta a la lectura visual de la coronación. La textura de [Caliza](../../Luz/Caliza/) emplea UV métricas y color de vértice, sin imágenes de fachada.

## La base situada junto al corral

[Escena de Blender](../Peana_ensayo.blend) · [GLB](../Peana_ensayo.glb) · [Envolventes iniciales](Ocupacion.json) · [Prisma elegido](PrismasPeana.json)

Dentro del entorno de la base se registran ocho pulsos de 2018 y ninguno supera en 18 cm la rejilla de 2025. En 2025 se distinguen quince retornos bajos de clase 3 y cinco más altos de clase 4. En los 11 píxeles de la reserva superior el brillo mediano de la ortofoto pasa de 195,3 en 2023 a 58,7 en 2025. Son indicios compatibles con el cambio de uso. La sombra y el paralaje impiden deducir el contorno físico a partir de esos píxeles.

Se ensayaron tres contornos convexos en [Ocupación](Ocupacion.json). El que sirve al juego parte de los quince puntos bajos y avanza la mitad de los 15,05 cm que lo separan del eco de suelo más próximo. Quedan dentro los quince apoyos y las cinco devoluciones altas. Quedan fuera los 29 de suelo. En el recorte redondeado a centímetros, un punto coincide con el borde de la ventana abierta y el recuento de suelo baja a 28.

Las tres señales C3 con menor intensidad son también las tres de mayor altura. Se dejan fuera del ajuste de la cara superior. Se utiliza la cota máxima de las doce restantes. El desvío absoluto mediano es de 5,2 cm y el máximo de 16 cm. Son resultados de ajuste, sujetos a la interpretación de retornos. En el [control de sólidos](Solidos.json) se comprueban aristas compartidas, área en planta, UV, normales, anchura, pie enterrado y cámaras. La desviación de un GLB respecto a su propio prisma mide la precisión de exportación, no el error respecto de la villa.

## Ensayos de juego

- [Marcha](Marcha.json). Treinta combinaciones de dirección, frecuencia, radio y velocidad por recorrido. Completadas 90 de 90 entre eje y dos paralelas de control. El pretil bloquea los 684 cruces oblicuos o perpendiculares. Se interceptan 140 de 140 rayos bajo coronación y ninguno de los 140 sobre ella ni de los 140 de altura de ojo.
- [Reanudación](Continuidad.json). Se cargan a través de World posiciones libres en el plano 9 que entran en conflicto en el 10. Se comprueba que al menos un rumbo entre ocho permite avanzar 32 cm en medio segundo. La prueba incluye ramal, grupa, cuello, cámara y carro.
- [Antes](Paso.json) y [con las huellas](Paso10.json). Dos reproducciones del recorrido y 18 pasadas con la mula a 30, 60 y 120 Hz, en ambos sentidos y con 0, 1 o 2 sacos. Alrededor del carro quedan 973 de 1.080 puntos de aproximación en doce sectores. El menos holgado ofrece 25. Ningún ojo ni brazo de cámara toca la base.
- [Botas, cascos y postes](Nudos10.json). Se repiten las partidas 01, 02, 03 y 05, las dos posiciones de carga y 3.294 cuadros de ida y vuelta a 60 Hz. Se cotejan las trayectorias con [el control del plano 9](Nudos9.json). En la ida y vuelta se evalúan 10.663 contactos de pies y cascos sobre la rasante y 18.878 rayos en cuadro hacia la arriera, la mula, el carro y los cuatro postes. Las comprobaciones de oclusión prueban exclusivamente las dos mallas nuevas.
- [Maniobras](Carga.json). El simulador vuelve a cargar y descargar ambos sacos con cámara normal y con movimiento reducido. Se comprueban los márgenes de los puntos de apoyo, el volumen de control del saco y la posición del ojo. No se mide la tasa de fotogramas de GPU en estos ensayos sin WebGL.

## Reproducción

Trabajar en `Arte/Referencias/Alfonso` con los datos del proyecto restaurados. Los controles de lectura usan Python, NumPy, Shapely 2, SciPy y Pillow. La lectura completa requiere también laspy y un lector LAZ, la tesela 437–4573 de 2025 y la 436–4574 de la serie de 2017 volada en 2018. La variante sin teselas compara con el recorte centimétrico del proyecto.

```sh
python base.py
python curva.py
python lecturapeana.py
python contraste.py contraste_cm.json
python union.py Integracion.json
python camara.py
python indice.py Indice.csv
python base.py "$LAZ25" "$LAZ18" Ocupacion.json
python contraste.py "$LAZ25" "$LAZ18" Contraste.json
python curva.py "$LAZ25" "$LAZ18" .
python lecturapeana.py "$LAZ25" "$LAZ18" LecturaPeana.json
python tramos.py "$LAZ25" "$LAZ18" Senales.json
```

Blender 4.3.2, metro como unidad. Las escenas aisladas se guardan en la carpeta indicada y las vistas comparadas se generan en memoria. Para producir el archivo completo, utilizar el procedimiento del modelo Alfonso en Geometría.

```sh
SALIDA_HASTIAL=Control blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P hastial.py
python solidez.py Control/Hastial.glb Geometria.json
SALIDA_CURVA=Control blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P pretil.py
SALIDA_PEANA=Control blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P peana.py
python validarcurva.py Solidos.json Control
blender -b ../../Geometria/Estudio_Sepulveda.blend --disable-autoexec -t 1 --python-exit-code 1 -P vistas.py
python comparar.py
```

En el plano 10 usar Node 24 con las dependencias de Three.js del prototipo disponibles. El comparador funciona sin servidor. Al indicar un nombre de salida adicional a `comparar.py`, las imágenes se incrustan en una copia autónoma. La prueba de escritorio y móvil emplea Playwright y Chromium sin GPU.

```sh
node marcha.mjs Marcha.json
node continuidad.mjs Continuidad.json
node paso.mjs Paso10.json
node nudos.mjs Nudos10.json
node carga.mjs Carga.json
python comparar.py /tmp/Alfonso.html
python probar_vistas.py /tmp/Alfonso.html
```

## Procedencia

[Fuentes y condiciones de uso](../../../Docs/Fuentes.md). Obra derivada de LiDAR-PNOA-cob2 2017 CC-BY 4.0 scne.es y de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. Obra derivada de PNOA MA 2023 CC BY 4.0 scne.es y de PNOA LiDAR, ortoimágenes expeditas, tercera cobertura 2025, CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, 40227, producto derivado sin carácter oficial. © colaboradores de OpenStreetMap, ODbL 1.0. Información obtenida de la web de la Asociación Cultural «Arco de la Villa» de Sepúlveda.
