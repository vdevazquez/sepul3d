# Cuaderno de campo y taller de contraste

Abrir **[Laminas.html](Laminas.html)** en un navegador local. Seleccionar una imagen abre el archivo completo. La vista de siluetas abre la comparación interactiva. El [catálogo](Fotografias.csv) da título, autor, fecha de ficha, licencia, enlace original, tamaño y SHA-256 de las 28 fotografías. Los modelos y las fotografías se comparan por rasgos. Faltan pares con posición e intrínsecos de cámara conocidos. Los planos de pueblos, ortofotos, nubes y fotos de calle se tomaron en años distintos.

### Piezas

* **Museo_ensayo**. Visual de la Parte_0586, frente de 13,260 m desde (−24,60, 111,32) hasta (−12,74, 105,39) en metros locales. Arinaga, serie de 25 de septiembre de 2024, CC0 1.0. Contraste con Borjaanimal, 2017, CC BY-SA 4.0. Se ensayan los huecos, el chaflán, las bajantes, la puerta y su cruz, el farol, el terminal, la banderola sin texto, la maceta, el murete, la torre y los dos ábsides. El acceso, la continuidad de las cubiertas, el reloj de sol y la cara norte requieren levantamiento. Mantener colisión de 0586 y de las tres plantas auxiliares en `mobiliario_museo.json`, murete, maceta y contrafuerte, en XY Blender.
* **Salvador_ensayo**. Visual de las partes 0394, 0395 y 0396. Nave de 18,178 m en el flanco sur y torre de 7,834 m en el flanco oriental según las huellas. Windwhistler, Borjaanimal y Marlene VD, años 2008–2017, licencias por imagen en el CSV. Las fotografías y la ficha municipal respaldan la composición de torre exenta, galería meridional de ocho arcos por parejas, espadaña, ábside con tres ventanas, cornisas y cubiertas. Simplificación en caras ocultas, campanas, volúmenes de enlace, cableado y rejas. Falta comprobar escalera, pasadizo, acceso, cornisas e impostas. Mantener colisión de las tres partes y las [cajas de la pilastra y su moldura](mobiliario_salvador.json) en la esquina sudoeste de 0396. Siguen el contorno del resalte ya modelado, con la [misma definición](../Subida/Pilar0396_estudio.json) usada en la prueba de cámara del descenso adyacente. La galería queda fuera de circulación.
* Las mallas son estudios de exteriores y de silueta. No se recrean los interiores. Los despieces de teja y piedra, las molduras y la policromía se han aproximado por zonas. Los materiales son colores de vértice, sin fotografía pegada ni iluminación incrustada. Cada pieza se comprueba como sólido cerrado. Pueden existir intersecciones entre piezas, paños sin detalle y discontinuidades en encuentros ocultos. La mesa de El Salvador utiliza el MDT05 original. En los renders del Museo y de las plazas se usa la malla de ensayo de 2025. El suelo de taller se excluye al exportar.
* Pivotes en (−12,74, 105,39, 80) y (−80, 53, 110) respectivamente, en el sistema local de la maqueta. El exportador glTF transforma (X,Y,Z) de Blender a (X,Z,−Y) en metros. Las transformaciones de los nodos ya contienen los pivotes. El JSON de cada modelo conserva recuento de triángulos, primitivas y bytes del GLB.

### Del alzado hipotético a las cotas LiDAR

El modelo se dibujó sobre la planta catastral y después se corrigió en altura con la tesela 437-4573 de la [nube de septiembre de 2025](../Precision/LEEME.md). El archivo [LiDAR.csv](LiDAR.csv) registra ventanas de muestreo en cada sistema de fachada. El índice de la primera columna define el origen en el vértice 1 del anillo exterior y el eje X apunta hacia el vértice 0. Y queda a la izquierda. Para obtener la cota absoluta de los cuantiles, sumar `base_z` y 900 m. Se incluyen retornos de todas las clases dentro del intervalo de alturas indicado. No confundir los decimales registrados con exactitud metrológica.

| Rasgo | Z local antes | Z local corregida | Criterio |
|---|---:|---:|---|
| Museo, alero del acceso | 85,33 | 86,36 | 8 retornos, mediana 86,366 |
| Museo, cumbrera de nave | 88,36 | 90,84 | 255 retornos, máximo 90,841 |
| Museo, cubrición de torre | 97,14 | 100,31 | 125 retornos, máximo 100,313 |
| El Salvador, alero de nave | 121,56 | 122,61 | 32 retornos, mediana 122,611 |
| El Salvador, cumbrera de nave | 123,47 | 124,81 | 58 retornos, percentil 95 de 124,801 |
| El Salvador, tejado de la torre | 132,105 | 133,14 | 132 retornos, máximo 133,140 |
| El Salvador, alero de la galería | 114,451 | 114,96 | 23 retornos, mediana 114,964 |

Estas cotas ajustan el modelo por bandas. Las alturas intermedias conservan la proporción estimada en la fotografía. El punto más alto de una muestra es sensible a valores atípicos y a la ocultación de cumbreras. La concordancia en los puntos usados para ajustar el modelo no constituye una verificación independiente.

**Hallazgo en el Museo.** Entre el murete y la puerta hay un acceso bajo. Las medianas de la calzada y del paso difieren unos 0,65 m en la nube. El MDT05 no resuelve este rebaje. Se desplazó el murete hacia la calle y se acortó según 23 retornos. Sigue faltando la sección real del acceso, incluidas las transiciones laterales. El descenso no debe habilitarse con una rampa inventada.

**Contraste de trece rasgos del Museo** en [Museo.csv](Museo.csv). Ajuste por mínimos cuadrados de posición y orientación, ojo a 1,65 m sobre MDT05, formato 960 × 720 y tres focales equivalentes hipotéticas. En la variante de 28 mm la mediana de la distancia de imagen pasó de 21,11 a 17,56 píxeles y el máximo de 57,15 a 49,93. El análisis compara las coordenadas del modelo con puntos seleccionados a mano en la foto de 2024. Las cámaras de presentación en Blender son independientes. Faltan la calibración de lente, una orientación exterior medida y validación de huecos a 0,15 m.

### Acceso al Museo y cambio de rasante

[Fotografía de 25 de septiembre de 2024](Fotografias/principal.jpg) de Arinaga bajo CC0 1.0 · [Proyección de comprobación](Capturas/Contexto_museo.png) · [Mediciones y reservas](Acceso_museo.json) · [Control del GLB y sus huellas](Control_acceso_museo.json).

El segundo ajuste usa 15 puntos de la fachada y del murete sobre la malla de 2025. En la variante central, ojo a 1,789 m y focal hipotética de 28 mm equivalentes sobre la diagonal, el error de imagen mediano es de 11,59 píxeles y el máximo de 26,62. Se reservan para contraste el registro cuadrado de la calzada y la maceta. Aunque la foto permite reconocer una placa junto a la jamba izquierda y una ranura oscura en el lado derecho, sus funciones, dimensiones y posición exactas no constan. Se ensayan los dos relieves sin texto.

* **Maceta móvil.** El emplazamiento inicial tenía dos ecos de suelo y ninguno elevado. A 1,278 m hay tres de vegetación baja del 13 de septiembre de 2025 a 0,325–0,499 m sobre la rasante. El contorno de 0,52 por 0,52 m se ha trasladado a ese grupo. La marca del pie en la foto de 2024 cae entre ambas proyecciones y difiere en 24,82 píxeles de la elegida. Podría haberse desplazado o corresponder a otra planta. La caja dista 2,231 m del eje OSM 31729919 y 24,740 m de la marca de misión más cercana. Las otras dos cajas permanecen en su sitio.
* **Tapa en el firme.** Al cambiar la focal un 5 % varía el centro deducido de la foto en hasta 0,171 m en dirección norte. Una intensidad de 5056 en un retorno próximo, frente a la mediana de 7120 en los quince vecinos, no confirma por sí sola el material ni la situación. La pieza de ensayo de 0,41 m de lado queda dentro del paño M01. Sus cuatro esquinas distan de las marcas entre 2,58 y 5,09 píxeles en la variante central. Al variar la focal el peor caso llega a 10,26 píxeles. En 2.601 rayos se comprueba que la tapa sobresale de la malla de terreno entre 13,0 y 16,42 mm para distinguirla del acabado visual. El espesor es gráfico. El registro no añade colisión.

### Control sobre la malla exportada

[Abrir el mapa de diferencias](Cubiertas.html) o [leer los datos por parte](Control_cubiertas.json). El ensayo recorre los triángulos del GLB con las transformaciones de nodo aplicadas. Se seleccionaron los retornos de clase 6 dentro de las huellas, separados al menos 40 cm del contorno y externos al rectángulo XY de cada banda del CSV. Cada retorno se contrasta de dos formas.

* El **error vertical** compara el retorno con la intersección más alta de la malla en esa misma XY. Un retorno de fachada bajo un alero produce una diferencia grande. El mapa incluye estos puntos y su signo.
* La **distancia espacial** mide la separación mínima hasta cualquier triángulo. Ayuda a detectar los puntos de los paramentos verticales. La proximidad a una pieza oculta también puede reducir este indicador.

| Malla | Retornos | Mediana absoluta vertical | p95 vertical | Máximo vertical | Por debajo de 0,50 m en vertical | Mediana espacial | p95 espacial | Máximo espacial |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Museo | 2.156 | 0,084 m | 3,451 m | 12,369 m | 84,28 % | 0,047 m | 0,356 m | 0,786 m |
| El Salvador | 2.078 | 0,140 m | 5,113 m | 19,158 m | 91,96 % | 0,031 m | 0,315 m | 1,068 m |

El primer contraste del Museo mostró que los faldones septentrionales y la cubierta oriental no seguían las pendientes observadas. Se corrigieron esas superficies y se abrieron los vanos de la torre. En la misma muestra la mediana vertical bajó de 0,742 a 0,084 m y la proporción con error inferior a 0,50 m pasó del 40,40 al 84,28 %. El p95 vertical subió de 3,368 a 3,451 m. Los extremos de ambas mallas se concentran en los encuentros con las torres y requieren inspección del tipo de retorno. Las superficies se corrigieron después de mirar estos datos. Es una comprobación interna, sin validación externa. Los resultados no acreditan las metas urbanas de 0,50 m ni las de huecos de 0,15 m.

### A pie por las plazas

[Comparar la terraza de septiembre](Estacional/Terraza.html) · [Alcance del estudio estacional](Estacional/LEEME.md). Las dos mallas opcionales se mantienen separadas del montaje jugable y del recuento de las 18 escenas.

[Abrir la comparación de calle y modelo](Plazas.html) · [Auditoría del espacio público](Espacio_publico.md) · [Ficha de 28 controles](Tomas_plazas.csv).

El módulo **Moviles_ensayo** incorpora siete bancos de piedra, un banco de madera y una papelera. Son 7.052 triángulos y tres primitivas con [nueve huellas](mobiliario_moviles.json). La [prueba de las cámaras](Rayos_moviles.json) localiza el efecto de los objetos en C01, C03, C04 y C21. Faltan observaciones recientes en la fachada de la Cárcel.

El contraste se hizo también sobre el firme. Las propuestas [España](Ajuste_P04.json) y [Trigo](Ajuste_Trigo.json) usan retornos de una pasada LiDAR para localizar cambios de material sin cambiar la cota. El segundo ajuste precisa P03 del primero. El [comparador](Plazas.html) muestra cuatro pares de fotografía y render, dos de ellos sobre la misma foto de 2012 para distinguir la influencia de los apoyos de cámara. El plano y el perfil enlazan las 261 muestras de los 65 primeros metros de ruta. [Prueba de navegador](prueba_plazas.json).

### Plaza y Azogue

[Castillo.csv](Castillo.csv) contiene una lectura de `regidor.jpg` de Jl FilpoC, 18 de febrero de 2025. Una homografía lleva las cuatro esquinas del plano frontal a un cuadrado unidad con origen inferior izquierdo. La anchura se estima sobre el lado candidato (47,35, −20,64) a (50,69, −11,28) de la parte 0540. La altura de 8,95 m del cuerpo inferior depende de que la esfera sea circular y coplanaria. Quedan fuera de esa hipótesis el balcón, los cuerpos retranqueados, las placas y la cornisa.

[Silueta.csv](Silueta.csv) añade dos comprobaciones de puntos de imagen a la foto de conjunto de 2025. Se consultaron, sin redistribuirlas, la [vista de 2016](https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonzalez,_Sep%C3%BAlveda,_2016_02.jpg) de Benjamín Núñez González, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), y la [vista de 2018](https://commons.wikimedia.org/wiki/File:5810-Sepulveda_(Segovia).jpg) de Jose Luis Cernadas Iglesias, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). Al variar la focal un 5 % se mueven las cotas aparentes. En las focales centrales queda un error lateral de la cruz de +0,4, −20,8 y +55,8 píxeles respectivamente. La altura es relativa a la base del alzado y requiere contraste LiDAR y terrestre.

El [estudio del frente norte](../Geometria/Norte_ensayo.json) combina la [toma de 2012](Fotografias/norte.jpg) de Rowanwindwhistler, CC BY-SA 3.0, y la vista de 2016 arriba indicada. El paño claro junto al castillo conserva los tres ejes de balconeras visibles en esas fechas. [Atribución y usos](../../Docs/Fuentes.md).

La imagen de Azogue de Borjaanimal, 8 de octubre de 2017, CC BY-SA 4.0, se contrasta con [una cara](https://www.turismosepulveda.es/images/phocagallery/sepulveda/monumentos/castilloymurallas/castilloymuralla07.jpg) y [la otra](https://www.turismosepulveda.es/images/phocagallery/sepulveda/monumentos/castilloymurallas/castilloymuralla08.jpg) de la galería municipal. Las imágenes municipales se usaron solo para consulta. Verificar el intradós, las dos alturas de arco, la barandilla, la posición de las placas, la vegetación y el quiebro.

### Del Azogue al Museo

[Recorrer las 52 estaciones](Paso_azogue.html) · [Comparar la foto de 2025 con la cámara C48](../Geometria/Restitucion.html) · [Ver las láminas del cruce](Laminas.html#cruce).

El [estudio del cruce](Cruce_ensayo.json) sustituye las partes 0566 y 0570. El [archivo de Blender](Cruce_ensayo.blend) conserva tres cámaras y la rasante bajo los pies. El [GLB](Cruce_ensayo.glb) contiene 33.296 triángulos en cinco primitivas. No se modifican las colisiones ni el recorrido. Los muretes y las bolas de piedra junto al acceso forman parte del [modelo del Museo](Museo_ensayo.json).

| Frente | Lectura provisional | Qué falta |
|---|---|---|
| Santos Justo y Pastor 1, F0566-00-002, 15,965 m | Portada, balcón sobre el acceso, frontón, reja baja y otro balcón. Cuatro ventanas altas estimadas. | Medir los vuelos, comprobar los huecos del fondo y observar el relieve de los escudos. |
| F0566-00-003, 10,223 m | Paño de mampostería, balconera y hueco alto tras el quiebro del frente. | Despiece y profundidad de jambas. |
| F0566-00-004, 3,405 m | Sillar de esquina y parte de un hueco alto en el retorno. | Ancho del hueco y resto del testero. |
| Travesía de Caballeros Pardos 2, F0570-00-004, 8,192 m | Dos rejas y puerta bajo el vuelo. Dos balconeras al ras, una ventana y otras dos altas. | Posición de la puerta, saliente de madera y encuentros de esquina. |

Las tomas de comprobación de la DGC de ambas direcciones tienen fecha de cámara de 13 de abril de 2015. Se comprobaron en privado el 14 de diciembre de 2026. No se distribuyen archivos de consulta ni enlaces directos. El retorno del lado del jardín en 0582 sigue sin vista suficiente. Las tomas desde la calle de Fernán González de los números 10 y 12, también de abril de 2015, muestran otros frentes. En la foto de 2017 y en la galería municipal solo se ve parte de la alineación con el arco. Por ello se conserva la intervención de Santos en F0582-00-002 y se dejan F0582-00-001 y F0582-00-000 pendientes. El cruce del eje sin nombre 292739247 con la dirección de Caballeros Pardos 2 se limita al frente indicado. No se renombra el eje.

**Posición de la entrada de Santos 1.** Nueve ecos de un saliente se concentran entre las cotas locales 87,73 y 87,82 m en F0566-00-002. El eje provisional de la portada se colocó a 5,393 m del quiebro con la arista 3. Queda a 2,612 m del punto de acceso en Direcciones.csv. La discrepancia proyectada a lo largo de la fachada es de 2,563 m. El zócalo y la piedra del portón requieren una visita antes de permitir la entrada.

**Control de cubiertas y terreno.** En el vuelo del 13 de septiembre de 2025 parte del tejado de 0566 se clasificó como suelo. Para esta cubierta se conservaron los retornos altos en la banda local de 89,54 a 94,08 m, incluidos 436 de clase 2. Para 0570 se usó la banda de 91,10 a 95,27 m. [Techo_cruce.json](Techo_cruce.json) conserva las superficies ajustadas por regresión local sobre doce vecinos, con el perímetro y el patio interior de 0566. En 0566 la malla de terreno rebasa el techo en más de 2 cm en 28 de 1.312 nodos interiores de la cuadrícula de 50 cm. Dos superan 20 cm. El máximo de 28,7 cm cae en la trasera, en (−51,5, 114,0) local. Se conserva la discrepancia para corregir la clasificación en origen.

| Parte | Clase 6 interior | Mediana vertical | p95 vertical | Máximo vertical | Mediana espacial | p95 espacial | Reajuste de reserva, p95 vertical |
|---|---|---|---|---|---|---|---|
| 0566 | 851 | 0,019 m | 0,106 m | 0,781 m | 0,018 m | 0,099 m | 0,167 m en 332 ecos |
| 0570 | 149 | 0,019 m | 0,089 m | 2,645 m | 0,017 m | 0,084 m | 0,094 m en 29 ecos |

En el [control del GLB](Control_cruce.json) se retiran 40 cm del contorno, incluido el patio, y se prueban los puntos de clase 6 de ese mismo vuelo, sin filtrar por cota. Para la última columna se recalcula la superficie sin una quinta parte aproximada de los ecos, elegida por posición XY. Se miden los ecos retenidos de todas las clases dentro de la banda alta. La prueba estima la sensibilidad del ajuste a la retirada de observaciones cercanas. No mide la exactitud de los huecos ni los cambios ocurridos desde el vuelo.

La unión de triángulos proyectados sobre la planta en una cuadrícula de 3 mm no ofrece área común con los GLB de Santos, Azogue, Museo, Teatro o Casco. Las distancias mínimas en planta son 13,629 m a Santos, 27,134 m a la puerta, 2,755 m al Museo y 86,940 m al Teatro. El modelo toca el límite de Casco. Las partes no se duplican entre los contratos de sustitución. La prueba no detecta automáticamente los detalles que queden ocultos en una medianera.

**Visibilidad a pie.** La [criba en planta](Visibilidad_azogue.csv) cuenta rayos que alcanzan primero cada arista. Se proyectan 160 rayos por sentido en un sector horizontal de 80° y un radio de 38 m. Las columnas libres descuentan los casos en que la rasante del terreno rebasa la altura del ojo antes del choque. El eje se apoya en la vía OSM 31729919. El paso usa los centros de ambas bocas del arco de laboratorio. Las 28 primeras estaciones cubren 26,36 m del último tramo blanco y 24 más recorren 23,04 m por la misma calle hasta el Museo solo para comprobar visibilidad.

En la [prueba tridimensional](prueba_paso.json) Blender importa los GLB y lanza 1.213.056 rayos por montaje. Un observador a 1,65 m mira según la tangente local sin cabeceo. Campo vertical de 56° y formato 16:9. Se calculan el terreno, los seis modelos de entorno y masas restantes. Se omiten el arbolado, los vehículos, los personajes y los detalles de pavimento. De ida, 0566 aparece en 22 de las 28 estaciones del tramo blanco y 0570 en 26. La segunda asoma por encima de la cuesta. Al volver, el testero F0582-00-001 aparece en 12 de las 28 estaciones. Suma 7.336 muestras visibles y otras 10.626 tapadas por la zona del jardín y el muro, calculadas repitiendo el cruce sin esos triángulos. La exposición máxima de ese testero se obtiene en la estación 22, con coordenadas locales (−9,881, 84,258) y la vista hacia el arco. La [captura del comparador](Capturas/Paso_azogue.png) muestra la estación 18 en dirección al Museo.

### Los frentes de las dos plazas

[Comparar el giro del Trigo](Trigo7/Contraste.html) · [Mediciones, alcance y fotografías pendientes](Trigo7/LEEME.md) · [Estudio de la obra anunciada junto al quiosco](F01.md)

[Direcciones.csv](Direcciones.csv) aporta 63 portales públicos de las cuatro vías del encargo, de Santos Justo y Pastor, de Fernán González, de la travesía de Caballeros Pardos y de Alfonso VI. Se procesan los registros hasta 130 m del origen y se incluye España 13 por continuidad. Los perímetros exteriores de las partes de 62 registros se cotejaron por número y cercanía de vértices, con tolerancia de 9 mm entre las dos ediciones digitales que se comparan. Esta tolerancia solo identifica contornos. Queda sin cruce Subida Salvador 11. Revisar sobre el terreno los puntos que caen fuera de la fachada. En particular, la dirección oficial Santos Justo y Pastor 8 concuerda con la parte 0586. La 0590 del marcador inicial pertenece al inmueble del número 2. Algunas entradas se refieren a varios cuerpos edificados. Alfonso VI 1 agrupa las partes 0554, 0555 y 0556. La placa visible en 0556 queda lejos del punto de dirección, que dista 5,603 m incluso del borde más próximo. Fernán González 12 corresponde a la parte 0571.

Las capas de detalle hacia la calle del [taller](taller_plaza.py) comparten el sistema de la escena. El campo `sustituye_visual` de cada JSON identifica las partes de la maqueta cuya apariencia reemplaza el modelo. `sobre_parte` conserva la geometría y cubierta de [Casco_2025](../Geometria/Techos/Casco_2025.glb). Las colisiones originales de los edificios se conservan salvo prueba específica de paso. Los pilares, bancos y jardineras se registran por polígonos en planta y altura aproximada en metros. Las capturas individuales pueden mostrar testeros sin el resto de la manzana. Para ver el contexto, consultar el montaje urbano.

| Módulo de esta carpeta | Partes | Datos observados y alcance del ensayo |
|---|---|---|
| [Fondo](Fondo_ensayo.json) | 0280, 0442, 0444, 0479, 0480, 0487, 0726, 0727, 0732, 0744, 0779, 0781 | [Once comparaciones](Lucernarios/Fondo/Comparar.html) y [control de altura y visibilidad](Lucernarios/Fondo/LEEME.md). Ajuste de doce cubiertas y paños de apoyo. Huecos pendientes. |
| [Trigo](Trigo_ensayo.json) | 0551 | Ayuntamiento. Frente de 14,614 m con [diez vanos](Trigo.csv), balconeras, faroles, enseñas, dos bancos y dos jardineras. [Contraste de 2025 y revisión](Optica551/Contraste.html). [Cinco paños del tejado y su visibilidad](Lucernarios/LEEME.md). La heráldica y el despiece se simplifican. |
| [Plaza821](Plaza821_ensayo.json) | 0821 | España 3. Frente de 7,600 m con tres ejes y [tres alturas sobre los accesos](Plaza821.csv). |
| [Plaza834](Plaza834_ensayo.json) | 0834 | España 4. Frente de 5,904 m con [dos ejes](Plaza834.csv). El acceso bajo se leyó en 2015 porque en 2012 quedaba parcialmente oculto. |
| [Soportales](Soportales_ensayo.json) | 0829–0832 | España 5, 6 y 7. Siete arcos, nueve apoyos visibles y quiosco. Mantener el límite de colisión de 0829 hasta medir el paso. |
| [Este9](Este9_ensayo.json) | 0797, 0798 | España 8 y 9. Dos ejes desiguales en el cuerpo de esquina. Tres en el contiguo. Revisión lateral del farol para evitar una duplicación. |
| [Este11](Este11_ensayo.json) | 0799–0801 | España 10 y 11. Dos balcones corridos, un balcón alto y el descenso de la cornisa en el cuerpo blanco. |
| [Sur13](Sur13_ensayo.json) | 0706–0713 | España 13. Dos frentes de distinta altura. Confirmar los huecos al fondo, el banco y la papelera. |
| [Sur15](Sur15_ensayo.json) | 0807, 0808 | España 14 y 15. Los balcones corridos cambian de cota en la medianera. |
| [Sur16](Sur16_ensayo.json) | 0806 | España 16. Nueve balconeras en un paño y dos miradores acristalados en el otro. Se omiten los identificadores comerciales. |
| [Sur17](Sur17_ensayo.json) | 0802–0805 | España 17. Dos alzados, cuatro cuerpos y un hastial que cruza sus encuentros. |
| [Sur18](Sur18_ensayo.json) | 0761, 0762 | España 18. Dos balconeras por piso, esgrafiado de interpretación propia, dos soportes y [escaparate hacia el 19](Sur18/LEEME.md). [Comparar el cierre](Sur18/Comparar.html) · [Pruebas de cámara y mapa](Sur18/Recorridos/LEEME.md). Resto de huecos inferiores pendiente. |
| [Sur19](Sur19_ensayo.json) | 0758, 0759 | España 19. Entramado alto y tres soportes bajo el vuelo. Los [diez contornos del fondo](../Geometria/Portales/Soportales/Medida19.json) se añaden después de los tres soportes en [la colisión](mobiliario_sur19.json) para que la cámara respete los cercos, la reja y los vidrios. Revisar umbrales y luz de paso en campo. |
| [Esquina25](Esquina25_ensayo.json) | 0747–0750 | España 25 y Trigo 8 pertenecen al mismo inmueble. Frentes de 4,981 y 11,635 m. Revisar escalones privados y posición de banco y jardineras. |
| [Encuentro](Encuentro_ensayo.json) | 0542, 0747 y 0748 | [Reloj, alero y cubierta del 7](EsquinaCarcel/Contraste.html) y testero del 8. Tres paños sobre edificios ya presentes, sin colisiones nuevas. El [portal del 7 y pretil hacia el 9](Trigo7/Contraste.html) se conservan solo como estudios. |
| [Sur24](Sur24_ensayo.json) | 0751–0753, 0756, 0757 | España 20 a 24. Siete paños de estudio en la acera, incluidos el quiebro del portal 24 y dos soportes en el 20. |

En España la serie de direcciones AD de esta edición contiene 24 números, del 1 al 11 y del 13 al 25. En el [taller de Geometría](../Geometria) se estudian el Castillo y el primer frente de la derecha, en el entorno del 1 y el 2. A cada dirección restante le corresponde al menos un alzado de ensayo en la tabla. La correspondencia administrativa no verifica la existencia actual de cada detalle ni implica cobertura de fachadas interiores, medianeras, patios o traseras. El entorno del número 13 queda parcialmente fuera del radio inicial de 130 m.

La [lectura de alzados](lectura_alzados.py) rectifica el plano de pared sobre fotografías abiertas con cuatro anclas por toma. Los CSV conservan las dimensiones de referencia y los cuadriláteros leídos en la imagen. Se aproximan las jambas, retranqueos, corrimientos por lente y bases ocultas. Los datos de imagen y los ajustes artísticos no acreditan precisión de 0,15 m. La comprobación de uso privado de las vistas institucionales se explica en [Fuentes](../../Docs/Fuentes.md).

El [control de las plazas](Control_plaza.json) evalúa los GLB ya exportados. Repite el método de intersección vertical y mínima distancia espacial con los retornos de clase 6 separados al menos 40 cm del contorno, en las teselas 437-4573 y 437-4572. Ejemplos de lectura en la 0551, 790 retornos, mediana vertical absoluta de 0,024 m y p95 de 0,091 m, con un máximo de 7,183 m. En la 0750 el p95 vertical llega a 5,820 m y el espacial a 0,662 m. Una fachada bajo un vuelo y los cambios de superficie producen errores altos que no se deben descartar. La 0747 solo conserva seis observaciones. Es el mismo vuelo que se usó para ajustar las cubiertas. La comprobación tampoco valida las ventanas ni las cotas del firme interior. El control calcula además la sensibilidad al cambio de diagonal entre triángulos del suelo. Con la diagonal alternativa, los cuatro apoyos de Trigo y los tres pilares de Sur19 se mantienen por debajo de 4 mm de diferencia en el centro. Los diez prismas restantes del 19 fijan sus propias cotas de muro y herrajes. La superficie bajo ellos llega a variar 34,4 mm.

El [resumen de las plazas](Resumen_plaza.json) suma las 40 partes de los 14 módulos con control de cubierta, con 27 volúmenes de sustitución y 13 partes conservadas de Casco. La franja 0762 es demasiado estrecha para conservar retornos después del margen de 40 cm. La 0800 conserva uno solo. Se contaron 7.821 puntos diferentes, de los que 7.574 quedan a menos de 0,50 m en vertical y 7.675 en distancia espacial. [Control adicional del Ayuntamiento y del portal 3](Control_trigo.json) con ajuste de dos faldones por inmueble. Las diferencias respecto a las superficies digitalizadas no son errores de posición certificados.

El módulo quince, [Encuentro](EsquinaCarcel/LEEME.md), conserva la cubierta del 8 y añade cinco faldones sobre 0542. Se examina por separado para evitar duplicar retornos. El [control de cubierta](EsquinaCarcel/Control_F.json) deja 610 de 613 diferencias verticales bajo 25 cm. El [ensayo a pie de calle](EsquinaCarcel/Visibilidad.json) contrasta las tres piezas del giro en 62 puestos de cámara. En el [control de apoyos del Ayuntamiento](Trigo7/Apoyos_551.json) se comparan las dos diagonales del terreno en todos los puntos que determinan la cota de asientos y jardineras. La mayor variación en un punto de anclaje es de 9,34 mm. En un punto de la base de un pie de banco llega a 20 mm. La profundidad mínima de apoyo en la rasante del juego es de 59 mm.

**Quiosco de la plaza.** [Ajuste de cubierta](Quiosco.json) a partir de 84 retornos de clase 4, vegetación media según la clasificación automática. La silueta de cuatro faldones y la fotografía de 2015 respaldan la interpretación del quiosco. Se separó una franja baja de 12 retornos compatible con un toldo. En los 72 restantes se ajustaron cuatro planos con centro común por mínimos cuadrados robustos. El punto central quedó en E 437334,012 m, N 4572031,160 m y Z 982,122 m. La mediana del error vertical absoluto es 0,0195 m y el p95, 0,0554 m en la misma muestra. La forma de la base, la altura de mostrador, la fecha de la rotulación y el estado del cierre requieren inspección. Las manchas de color de los laterales son de elaboración propia.

**Escalera junto al portal 5.** [Comparar 51 secciones y cuatro vistas de Blender](Quiosco/Comparar.html) · [Método y ficha de campo](Quiosco/LEEME.md). En la vista publicada el 13 de febrero de 2026 se distinguen cuatro contrahuellas. El desnivel estimado de 68,4 cm contrasta con los 1,8–6,8 cm del suelo de juego en la misma franja de cinco metros. Se completaron 126 pruebas de marcha sobre la malla vigente. El estudio queda fuera del catálogo mientras no se confirme la rasante final de la obra.

**Falta de observaciones bajo la galería.** [Polígonos, cotas y distancias](Soportales_sin_suelo_observado.json). En los portales 5 y 6 se estudiaron bandas de 2,38 m entre la huella y el borde de cubierta inferido del vuelo. Para el 7 se tomó la parte completa 0829. Son 64,042 m² con 257 nodos de terreno y ningún retorno clasificado como suelo en su interior. En el portal 6 la malla va de 76,40 a 78,43 m, mientras la franja exterior presenta mediana 78,826 m. La separación máxima a un retorno de suelo llega a 5,099 m en el 7. El descenso inmediato junto a los muros podría proceder de la interpolación. Se mantienen las cotas de ensayo. No se da por verificado el paso peatonal bajo la galería. Medir antes la rasante, bordillos, escalones y luz de paso.

### Reproducción

Los pasos para los bancos, el firme, las comparaciones de cámara y el perfil de las plazas se explican en la [auditoría específica](Espacio_publico.md).

Para comparar los dos estados del número 1, seguir el [control de proyección y alturas de la Casa Consistorial](Optica551/LEEME.md). Para generar Encuentro y sus pruebas independientes, seguir las [instrucciones del giro del Trigo](Trigo7/LEEME.md) y después las del [alero de la Cárcel](EsquinaCarcel/LEEME.md) antes de ejecutar el control de Blender de este directorio.

Ejecutar desde esta carpeta. Blender 4.3.2 importa `../Geometria/taller.py`. Cada script escribe sus propios archivos de salida. Para generar las capturas con Cycles en POSIX, anteponer `RENDER=1 MUESTRAS=18 PORCENTAJE=75` a cada orden de Blender. El GLB contiene solo el modelo. Los CSV requieren NumPy y SciPy. Para LAZ se comprobaron laspy 2.7.0 y lazrs 0.9.0. El cruce requiere también Shapely 2.2.0. La ruta final señala la carpeta que contiene Base_Sepulveda.

```sh
python acceso_museo.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz ../../BaseOriginal
blender -b --factory-startup --python-exit-code 1 --python modelo_museo.py -- ../../BaseOriginal
python control_acceso.py ../../BaseOriginal
MUESTRAS=9 HILOS=2 blender -t 2 -b ../Geometria/Estudio_Sepulveda.blend --python-exit-code 1 --python render_moviles.py -- museo
blender -b --factory-startup --python-exit-code 1 --python modelo_salvador.py -- ../../BaseOriginal
python ajuste_quiosco.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz
for nombre in trigo plaza821 plaza834 soportales este9 este11 sur13 sur15 sur16 sur17 sur18 sur19 sur24 esquina25
do
    blender -b --factory-startup --python-exit-code 1 --python "modelo_${nombre}.py" -- ../../BaseOriginal
done
python techo_cruce.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz ../../BaseOriginal
blender -b --factory-startup --python-exit-code 1 --python modelo_cruce.py -- ../../BaseOriginal
blender -b --factory-startup --python-exit-code 1 --python comprobar_blender.py
python direcciones.py /ruta/A.ES.SDGC.AD.40227.zip /ruta/A.ES.SDGC.BU.40227.zip ../../BaseOriginal
python lectura_alzados.py
python control_soportales.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz ../../BaseOriginal
python control_trigo.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4572_NPC01.laz ../../BaseOriginal
python control_plaza.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4572_NPC01.laz ../../BaseOriginal
python fachada.py
python silueta.py
python contraste_museo.py ../../BaseOriginal
python contraste_lidar.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz ../../BaseOriginal
python control_cubiertas.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz ../../BaseOriginal
python ver_azogue.py ../../BaseOriginal
python control_cruce.py /ruta/PNOA-LIDAR-2025-CyL_H05-0431_3-2_437-4573_NPC01.laz ../../BaseOriginal
blender -b --factory-startup --python-exit-code 1 --python rayos_azogue.py -- ../../BaseOriginal
python prueba_paso.py
python prueba_laminas.py
```

El [control de Blender 4.3.2](control_blender.json) reabre los 24 modelos de ensayo de la raíz de esta carpeta, con 544.766 triángulos y 115 primitivas en total. Los 15 módulos arquitectónicos de las dos plazas suman 395.514 triángulos y 80 primitivas, sin contar Casco. Se registran 37 prismas de colisión para esos 15 módulos. Comprobó la escala de un metro, las capas de color, las UV, los bordes de dos caras por pieza, el número de cámaras previsto para cada escena y el recuento frente al GLB. Museo tiene 26.932 triángulos en 7 primitivas y El Salvador, 50.192 en 4. Queda por resolver el riesgo de solapes entre elementos ensamblados y la unión de zócalos con el firme real.

La última prueba usa Playwright y Chromium. Lee cada imagen local en memoria, comprueba los enlaces internos y el ancho a 1440 × 1080 y 390 × 844. [Resultados de navegador](prueba_laminas.json). El entorno de trabajo impide navegar directamente a URL de archivo. Playwright intercepta todas las solicitudes y sirve cada archivo desde disco, sin servidor ni red. Se verificaron 28 sumas SHA-256, 70 imágenes, 14 enlaces internos de navegación y 4.234 observaciones del mapa de cubiertas.

[Créditos y metadatos completos](../../Docs/Fuentes.md). Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Obra derivada de PNOA MA 2023 CC BY 4.0 scne.es. Obra derivada de MDT05 CC BY 4.0 ign.es. Dirección General del Catastro, 40227, producto derivado sin carácter oficial.

## Entrada por Los Fueros

[Comparador de fachadas y suelo](Entrada/Comparar.html) · [Modelo de las partes 0488, 0489 y 0490](Entrada/LEEME.md) · [Calzada de estudio y pruebas de ida y vuelta](Entrada/Segunda/LEEME.md) · [Auditoría de imágenes de Blender](Inventario_Imagenes.json).

El lote Ladera añade detalle al frente sur y a la silueta. El contraste de las cotas de 2018 y 2025 se conserva como prueba separada. La galería de El Salvador contiene un segundo control de las pasadas antiguas. Los recuentos del control general ya incluyen este lote.

## La bifurcación de Fernán González

[Comparar la doble rasante](Fernan/Comparar.html) y consultar [las medidas, los controles de paso y los límites de interpretación](Fernan/LEEME.md). La pieza Fernan12 conserva la huella 0571 y se apoya en el cuerpo de Cubierta571 de Geometría.

## El hastial y el pretil de Alfonso VI

[Comparar el lateral del número 1 en Blender](Alfonso/Comparar.html) · [Inventario, límites de la restitución y pruebas del plano 10](Alfonso/LEEME.md) · [Observaciones del pavimento de Barbacana](Alfonso/Indice.csv).

El hastial forma parte del modelo de Alfonso VI en Geometría. Curva y Peana son lotes de mobiliario de esta carpeta. No se incorporan ni una colisión aérea en el rellano ni una réplica del bronce de 2024. Las fotos externas de consulta quedan fuera de los archivos.

En la [prueba del comparador](Alfonso/Navegador.json) se recorren las dos vistas en pantalla de escritorio y móvil. El [inventario de imágenes](Inventario_Imagenes.json) identifica por SHA-256 las 14 imágenes empaquetadas en los 39 archivos de Blender de la carpeta y sus subcarpetas.

## Pavimentos de las dos plazas

[Piedra de la Cárcel, T02](Pavimentos/LEEME.md#la-explanada-de-la-cárcel-en-el-trigo) · [Comparador en navegador](Pavimentos/Comparar.html) · [Captura del Trigo](Pavimentos/Vistas/Plaza_B.jpg). Dos vistas en direcciones opuestas sirven para estimar la cenefa de la calzada y las fajas que enmarcan los paños de piedra menuda. El estudio conserva íntegra la superficie navegable de 138,616 m².

[Obras y contraste de fechas](Pavimentos/LEEME.md) · [Cronología de observaciones](Pavimentos/Cronologia.csv). El anuncio de licitación de diciembre de 2025 y la noticia del inicio de trabajos de febrero de 2026 muestran la misma imagen de la escalera del quiosco. No documentan el resultado final.
