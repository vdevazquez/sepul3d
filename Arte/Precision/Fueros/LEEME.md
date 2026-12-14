# La curva de Los Fueros

Control de 14 de diciembre de 2026. La primera vista jugable mira hacia la mula que regresa por la curva. El pretil ocupa el borde de la caída. La franja clara de la calzada se aparta de él al enlazar con el Trigo. [Lectura de la ortofoto y del vuelo](Lateral.png) · [extensión a poniente, en estudio](Oeste/LEEME.md).

## Cómo leer el modelo

Las coordenadas locales son metros en ETRS89, UTM 30 N, EPSG 25830. A X se suman 437 250 m, a Y 4 572 050 m y a Z 900 m para obtener Este, Norte y altura ortométrica. Las mediciones de 2023 y 2025 pueden registrar situaciones distintas. El vuelo permite resolver la posición y el desnivel con más confianza que el material, el remate de las juntas o la cara inferior.

| Elemento | Soporte | Alcance de la interpretación |
|---|---|---|
| Alineación y coronación | 138 ecos altos del 13/09/2025, 127 dentro de la banda. 1 de clase 3, 133 de clase 4 y 4 de clase 5 | Los ecos forman una banda continua. La clase por sí sola no identifica fábrica. Residuo vertical absoluto P95 de 7,79 cm frente al perfil ajustado. Los extremos menos seguros conservan su incertidumbre. |
| Pie del lado de la calle | 478 apoyos próximos, 321 de clase 2, 136 de clase 3 y 21 de clase 4 | Se estimó la rasante en 150 secciones. Al repetir el ajuste con clase 2 únicamente, la separación absoluta P95 fue 7,32 cm. |
| Espesor | Dispersión transversal de la banda y 19 retornos intermedios | Estimado, varía entre 0,454 y 0,658 m. Mediana de 0,572 m. Se preservan los 3 555 puntos de clase 2 de la muestra, sin incluir ninguno en planta dentro del pretil. |
| Extensión | Punto de corte de la referencia OSM 958658351, X −21,332, hasta el contacto con los cuerpos 0548–0549 | Longitud de eje 46,217 m. El trazado OSM sirve para el contraste y el extremo inicial. La mediana de separación horizontal al eje ajustado es 18,4 cm. La delimitación catastral aporta el otro extremo. |
| Acabado y parte baja | Perfil alto reconstruido, caída del terreno | Altura sobre la calle estimada entre 0,747 y 0,908 m. Quedan por levantar espesor de las tapas, aparejo, color, envés y posibles reparaciones. |

[Perfil.json](Perfil.json) conserva las secciones. [Contraste.json](Contraste.json) reúne fuentes, residuos, gradientes e intersecciones. La malla editable [Fueros_ensayo.blend](Fueros_ensayo.blend) lleva UV métricas continuas sobre las caras y en planta sobre las tapas. El GLB de 5 284 triángulos y las 22 piezas de colisión se replican una sola vez en el directorio de carga mediante [integrar.py](../integrar.py). El montaje usa el original editable de esta carpeta. [PieFueros.json](PieFueros.json) es una sustitución local del terreno en los motores.

## Qué cambia en la rasante

La triangulación anterior interpolaba en diagonal entre el borde superior y la ladera inferior. La mayor diferencia de cota entre el perfil de la calle junto al pretil y el terreno era 2,324 m en X 5,428, Y −49,209. En la superficie corregida, las 150 secciones quedan a menos de 2 cm del perfil. Se conservan 238 vértices del perímetro y se incorporan como apoyos los 146 retornos de clase 2 del recorte, 119 del lado alto y 27 del inferior. El recorte abarca 403 celdas, 100,75 m², 666 vértices y 1 092 caras. La comprobación de 7 654 intersecciones registra una inserción mínima del sólido de 10,2 cm.

| Control | Malla previa | Con recorte |
|---|---:|---:|
| Residuo absoluto P95 de los 255 apoyos del firme en el recorte | 37,75 cm | 5,67 cm |
| Residuo absoluto P95 de los 136 ecos de clases 3 y 4 en el recorte alto | 59,85 cm | 6,98 cm |
| Área de la franja de paso con pendiente superior al 33 %, radio de 27,5 cm | 4,404 m² | 0,000 m² |
| Recorridos paralelos con interrupción, solape o desvío superior a 1 mm, sobre 40 | 16 | 0 |

Estos residuos miden el ajuste a los mismos datos empleados para modelar. Hace falta levantamiento independiente para acreditar la exactitud absoluta. En [Motor.json](Motor.json) hay 1 766 aproximaciones transversales en ambos sentidos. Las 886 desde la calle alcanzaron el sólido sin atravesarlo. Por el lado de la caída, las pendientes impiden llegar al borde en algunas aproximaciones. Las tres comparaciones de entrada con Elvira quieta, acercándose y con ramal conservaron la trayectoria del inicio y la cámara.

## Dos tonos de firme y un encuentro

* [LF01](LF01.json) sigue la banda clara durante 54,351 m². Contraste de intensidad bruta mediana de 9 280 dentro, en 304 retornos, frente a 4 768 fuera, en 330. La franja toca el pretil hasta X 1,346. Desde allí curva hacia el encuentro escuadrado con T01, con una arista compartida de 1,714 m. El redondeo numérico produce una intersección de 2,78 × 10⁻¹⁵ m² y perímetro 3,428 m, que el informe redondea a área nula. La proyección métrica de [banda.js](banda.js) sigue 98 estaciones cada vez que se evalúa el eje, con período 3,25 m. En la revisión AO3, el pavimento visual recortaba 5 971 triángulos. [El ajuste de AO4](Eficiencia/LEEME.md) conserva la cota de cada punto en el margen de redondeo y lo resuelve con 975 triángulos. El despiece de las losas es orientativo.
* [LF02](LF02.json) registra un tercer tono bajo la curva. [Lateral.json](Lateral.json) separa en X 6…20 las muestras del tono intermedio, la banda clara y la calzada. Medianas de intensidad 5 248, 8 576 y 4 288. Medianas en ortofoto 171, 206 y 152. En siete secciones, las diferencias de cota van de −2,3 a +4,0 cm, sin un escalón sistemático que permita levantar un bordillo. La máscara de 29,597 m², con 749 triángulos en AO4, se difumina sobre la calzada en 55 cm y acaba en X 19,75. Se aplica solo apariencia con [tono y rugosidad de ensayo](Tono/Texturas.json). Las posiciones de la superficie y la colisión continúan intactas.
* Las medianas de intensidad dependen de la pasada, la distancia, el ángulo y el material. Sirven para contrastar una discontinuidad que conserva posición y signo en la ortofoto. Sigue abierta la identificación del pavimento y de elementos móviles junto al muro. Las fotos sin licencia para derivar geometría quedan fuera de la medición y de la distribución.

## Repetición

Desde este directorio en una copia de trabajo, con Python 3, NumPy, SciPy, Shapely 2, Matplotlib, Pillow, laspy, lazrs y la instalación de Blender y Node del proyecto. Los CSV ya contienen el recorte de las dos hojas identificadas por nombre y SHA en [Teselas_2025.json](../Teselas_2025.json). Para reextraerlo se ejecuta `python recortar.py CARPETA_LAZ`. La lectura contextual de límites se puede repetir con `python limites.py RUTA_CP_ZIP`.

```sh
python vista.py
python emitir.py
blender -b --factory-startup --threads 1 --python-exit-code 1 --python modelo_fueros.py
python -c 'from paño import radiometria,plano,corte; radiometria(); plano(); corte()'
python medir_cinta.py
python cinta.py
python paño_final.py
python contraste_lateral.py
python mascara.py
python plano_lateral.py
node motor.mjs --guardar
node comprobar_banda.mjs --guardar
node comprobar_mascara.mjs --guardar
python ../integrar.py --comprobar
```

Los scripts de emisión regeneran los productos locales. Los controles de Node emplean las dependencias de Three.js y requieren una versión de Node compatible con `registerHooks`. Se pueden ejecutar sin `--guardar` para comprobar la geometría sin sustituir la evidencia. El verificador de integración compara las copias aprobadas y ajusta la referencia relativa esperada de los dos JSON originales.

## Fuentes y permisos

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Adaptación por recorte, traslado de coordenadas, ajuste y triangulación. Obra derivada de PNOA MA 2023 CC BY 4.0 scne.es y MDT05 CC BY 4.0 ign.es. Huellas y linderos derivados de la Dirección General del Catastro, INSPIRE Buildings y CP de 40227, sin carácter oficial. Ejes © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. [Licencia CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es).
