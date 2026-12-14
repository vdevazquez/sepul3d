# Subida El Salvador. Los dos bordes visibles al caminar

**14 de diciembre de 2026.** El cierre del jardín junto a 0506 y 0507 está incorporado. El [estudio de 0514 y 0515](Patio_estudio.json) sigue fuera de la ciudad jugable. Los resultados de ambas pruebas se conservan para poder distinguir las hipótesis de lo activado. La [vegetación del recinto](Copas/LEEME.md) es una capa visual independiente. El estudio del [pavimento y la plataforma del templo](Pavimento/) conserva los cambios de material y terreno por separado.

[Lectura de la nube y perímetros](Lectura.png) · [Malla activa](../../Cierre_ensayo.glb) · [Escena de Blender](../../Cierre_ensayo.blend) · [Manifiesto](../../Cierre_ensayo.json) · [Cámara en el giro](Copas/Curva/Capturas/PI22_clara.png) · [Descenso desde el templo](Copas/Curva/Capturas/PV37_clara.png)

![Posición del cerramiento y comparación con el patio pendiente](Lectura.png)

## Las dos cuñas junto a la fachada norte

En la vista de descenso [PV37 anterior](../../Frentes/Capturas/Marcha_PV37.png) se analizaron los triángulos vistos a través de los píxeles de la captura propia. A y B están a 1,3 y 5,5 cm del paño de 0506. La cápsula de radio 27,5 cm impide situarse en esas coordenadas. Los puntos de suelo más próximos están a 67,7 y 64,3 cm. En la franja de 8,08 m² se encontraron 74 retornos de 46 pulsos sin suelo de clase 2. Las dos cuñas coinciden con la superficie interpolada mediante el terreno disponible bajo la copa. Siguen faltando apoyos para restituir la cara interior del jardín.

El [diagnóstico](Contraste.json) conserva los perfiles. Antes del cierre, [56 intentos de aproximación](Marcha.json) alcanzaron 47 objetivos. Seis de los nueve restantes apuntaban demasiado cerca del edificio. En tres carreras cuesta abajo, la interpolación de un avance de 7 cm producía descensos de 9,66, 12,30 y 10,65 cm. Ocurrió en el espacio interior que ahora queda segregado. De 140 controles de velocidad, llegaron los 80 de hasta 2,90 m/s y 18 de 60 entre 3,30 y 4,20 m/s.

La [lectura de INSPIRE CP](Limites.json) y los grupos de coronación del vuelo sitúan una tapia en el borde norte del recinto. El eje del modelo une el entorno de F0506-00-012 y el vértice 4 de 0507, junto a la reja de F0507-00-004. El [trazado de ensayo](Formas.json) reserva un núcleo de 45,5 cm, anchura pendiente de comprobación. Los grupos O1, O2 y L1 tienen respectivamente 9, 10 y 16 apoyos. En esos mismos apoyos, el percentil 95 del residuo de cota es de 7,7, 23,8 y 9,8 cm. La forma tiene menos respaldo en O3 con 2 ecos, L2 con 4 y G con 8. En el giro G el percentil 95 supera 36 cm. Los enlaces, el despiece y los espesores son aproximados. En el extremo occidental se conservó una cara mineral sin hiladas sobre la mediana de cuatro ecos a cota 1001,827 m. No hay observación suficiente para afirmar su fábrica. La verja se mantiene fuera del recinto. La galería municipal muestra una fuente en el recorrido y falta identificar su posición actual.

## Control de la pieza activa

- [49 vértices en el borde exterior](Recinto.json), 29,451 m de recorrido y 48 [prismas](prismas_cierre.json). El espacio nuevo exterior a las antiguas huellas suma 77,278 m². Corresponden 63,647 m² al recinto y 13,631 m² al muro. El barrido de un personaje de radio 27,5 cm afecta a 79,687 m², contando el espesor y el espacio atrapado.
- [Topología](Topologia.json). Los 48 tramos son convexos y sus áreas no se solapan. En 7.293 secciones de contacto hubo al menos 28,70 cm de prolongación bajo el suelo y 36,53 cm de remate sobre él. La separación al eje OSM es de 1,883 m en el punto más próximo.
- [World en Node](Cierre/Vistas_nativo.json). Ascenso y descenso en primera y tercera persona, cámara normal y suave, 35.696 pasos a 60 Hz y ocho firmas de poses coincidentes con [el ensayo previo](Cierre/Vistas_estudio.json). Sin penetraciones ni cámara bajo el margen de suelo. La distancia mínima libre al cierre fue de 1,608 m para el personaje y 1,503 m para el ojo. La comprobación con el disco de la cámara es independiente de la de las copas.
- [Prueba exterior](Paso_exterior.json). Los acercamientos controlados a la tapia se detienen en su cara pública. Los 32 trayectos paralelos con posición inicial válida terminan a pie o corriendo. Dieciséis trayectos adicionales se dirigieron a la verja o nacían demasiado cerca de la esquina de 0507. No acreditan un itinerario.
- [Reimportación de Blender](Reimportacion.json). La malla de Cierre tiene 18.924 triángulos y 49.143 vértices en una primitiva. La posición reimportada coincide en los vértices con la del GLB. Las UV son métricas, con error de longitud inferior a 0,3 mm. Estas cifras miden el intercambio digital. El vuelo y la anchura estimada del muro limitan la precisión física.

La carpeta [Capturas](Capturas/) documenta la prueba combinada del cierre y el patio. La comprobación de las [ocho vistas en Chromium](Prueba_Three.json) mide tiempos de carga y lectura de imagen en SwiftShader. Para ver el cierre con los edificios conservados y el seto, usar las [vistas de Curva](Copas/Curva/Capturas/).

## Patio de las partes 0514 y 0515

La respuesta de [INSPIRE BU](Huella_BU.json) identifica en ambas partes una planta sobre rasante y cero plantas por debajo en la ficha. La fecha de comienzo de versión es 15/02/2023 y la precisión horizontal declarada es 0,1 m. El perímetro total de edificio contiene seis partes, con 157,126 m². Las áreas de BU 0514 y 0515 son 13,891 y 12,559 m². El cierre en U propuesto ocupa solo un 13,75 y un 14,62 % de cada una. Incluso con 10 cm de tolerancia, queda por debajo del 20 % de cada superficie. El muro visible por sí solo no explica los dos volúmenes administrativos. Una terraza, un sótano o un acceso necesitan evidencia directa.

Se encontraron 49 y 46 ecos de suelo respectivamente dentro de los dos contornos. La [escena de prueba](Patio_estudio.blend) propone tres planos de remate con 11, 24 y 18 apoyos. El percentil 95 del residuo al reservar segmentos de 65 cm dio 7,39, 10,58 y 6,58 cm. Una sustitución solo visual dejaría 10,99 m² de colisión invisible. El [ensayo de cámara aislado](Patio_camara.json) retira las dos huellas únicamente durante una comparación local. En 864 poses estacionarias, las retracciones extremas pasan de 25 a 0 y los brazos menores de 2,80 m pasan de 149 a 54. Hay 134 posiciones con ganancia de al menos 10 cm y 21 con pérdida de al menos 10 cm. La prueba también permitiría avanzar detrás del límite hoy vigente. Queda pendiente comprobar el uso y el acceso de ese lugar antes de proponer un cambio.

## Fuentes y reproducción

Metros en ETRS89 / UTM 30N, EPSG 25830. Sumar 437250 y 4572050 a X e Y para recuperar este y norte. La cota absoluta es Z + 900 m. Las distancias S se miden en planta desde el Teatro siguiendo la [vía 292662915](https://www.openstreetmap.org/way/292662915). © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0.

Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Vuelo del 13/09/2025, pasada 7531 y [tesela CNIG 437-4573](https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462). La [lectura de referencia](../LEEME.md) detalla las ortoimágenes PNOA. Dirección General del Catastro, [portal INSPIRE](https://www.catastro.hacienda.gob.es/webinspire/index.html), municipio 40227, edición de 21/08/2026, [edificios](https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/40/40227-SEPULVEDA/A.ES.SDGC.BU.40227.zip), [guía](https://www.catastro.hacienda.gob.es/webinspire/documentos/Conjuntos%20de%20datos.pdf), pp. 18–19 y 26, [licencia](https://www.catastro.hacienda.gob.es/webinspire/documentos/Licencia.pdf). Producto derivado sin carácter oficial. Sin identificadores de parcela.

Solo se observaron hechos del exterior en las fotografías de Subida 3 y 8 de 13/04/2015 bajo el [aviso legal de la Sede](https://www.catastro.hacienda.gob.es/ayuda/avisolegal.htm), el [catálogo municipal](https://servicios.jcyl.es/PlanPublica/openFichero.do?cFicheroId=83416), p. 194, y la galería «Sepulveda 020» recogida en [Fuentes públicas](../../Planeamiento/Fuentes_publicas.md). No se incorporan fotografías, texturas, mediciones de sus píxeles, planos ni datos de la cartografía urbana de uso condicionado.

Para repetir los controles, trabajar sobre una copia para conservar las medidas existentes. Se necesitan las dependencias de [Frentes](../LEEME.md) y los ZIP locales de parcelas y edificios. El formato de la orden de generación de los modelos es el de Blender 4.3.2. Los resultados de cámara son específicos del motor y del catálogo indicados por las firmas.

~~~sh
python -B ../extraer.py /ruta/PNOA_2025_437_4573.laz /tmp/subida.npy
python -B limites.py /ruta/cp.zip --guardar
python -B rayos.py --verificar
node paso.mjs --verificar
python -B contraste.py /tmp/subida.npy --guardar
python -B forma.py --guardar
python -B huella.py /ruta/bu.zip --guardar
python -B topologia.py /tmp/subida.npy --guardar
python -B recinto.py
python -B lamina.py /tmp/subida.npy --guardar
blender -b --factory-startup --python-exit-code 1 --python modelo.py
blender -b --factory-startup --python-exit-code 1 --python control_blender.py
node guiadas.mjs --nativo --comprobar
node borde_marcha.mjs
node patio_camara.mjs
~~~

La promoción ya realizada del cierre conserva el GLB de estudio por suma SHA-256. Los generadores de estudio y el comprobador de navegación no publican modelos ni editan las partidas.
