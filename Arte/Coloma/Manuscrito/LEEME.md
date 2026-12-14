# El Fuero visto en la copia de Valladolid

[Consultar el pasaje del aro](Lector.html#98) · [Palomas](Lector.html#49) · [Medianedo](Lector.html#35) · [Medidas](Lector.html#99)

El lector contiene tres caras completas de la copia **U/Bc Ms 158**, con cuatro lugares de lectura. Abre `Lector.html` en un navegador moderno. El botón **Folio entero** permite comprobar la posición del pasaje. La guía y el zoom se aplican sobre la imagen. Se puede arrastrar, ampliar con + y − y utilizar las flechas y la tecla Inicio tras enfocar la imagen. La descarga de cada folio devuelve su JPEG íntegro.

## Procedencia y derechos

* *[Fuero de Sepúlveda y otros papeles] [Manuscrito]*. Universidad de Valladolid, Biblioteca Histórica de Santa Cruz, U/Bc Ms 158. La biblioteca data la letra a principios del siglo XVI. La primera obra ocupa los folios 1–41 del volumen compuesto. La ficha consultada no identifica un autor individual. Signatura anterior 242, referencias Alonso-Cortés 158 y Rivera 127, 128.
* [Catálogo de la UVa](https://uvadoc.uva.es/handle/10324/316) · [Ficha de datos UVa](https://uvadoc.uva.es/server/api/core/items/28ef86ea-5ed6-45c3-81dc-d736743a20e9) · [Registro en la Biblioteca Virtual Miguel de Cervantes](https://www.cervantesvirtual.com/obra/fuero-de-sepulveda-y-otros-papeles-manuscrito/) · [PDF original de la UVa](https://uvadoc.uva.es/server/api/core/bitstreams/5adce5b7-170e-4cf2-b1ca-85e52450cd9c/content). Consulta del 14 de diciembre de 2026.
* El repositorio identifica el material como de dominio público con [Public Domain Mark 1.0](https://creativecommons.org/publicdomain/mark/1.0/). La marca concierne al material identificado por el repositorio. Los títulos de ayuda, la interfaz y los comentarios son elaboraciones de este proyecto.
* La recopilación romanceada se sitúa en 1300. La copia conservada se realizó unos dos siglos después. La caracterización lingüística general de un volumen misceláneo exige comprobar cada sección. Las rúbricas de estas tres caras se leen en romance. No se ha cotejado un autógrafo de 1300.
* [Procedencia.json](Procedencia.json) conserva la ficha, los enlaces, la signatura, las referencias previas, dimensiones, objetos PDF y sumas de comprobación. La descarga de referencia fue `Rms158.pdf`, de 228 páginas y 35 683 131 bytes, MD5 publicado `77a511d68f1d96be40ae83c7c3724f48`, SHA-256 `20676ffa435c583832479ba87c5d181298ea4c9f5705c815c334a655bfa1505f`. Se incluyen únicamente las tres caras consultables.

## Concordancia

Se cuentan desde uno las páginas de los archivos PDF. Las abreviaturas r y v designan recto y vuelto. El número de entrada en la edición de 1953 y la cifra escrita en el margen se muestran juntos. La concordancia se establece por la rúbrica y el contenido de cada pasaje. Aquí no se justifica aplicar un desplazamiento numérico fijo al resto del códice.

| Tema | Referencia de 1953 | Margen | Cara | PDF UVa · objeto | Comprobación en la obra de 1953, impresa y en archivo |
| --- | --- | --- | --- | --- | --- |
| Comparecencia a medianedo | §35 | 35 | [7r](Ms158_07r.jpg) | 17 · 48 | Alvar, CABO y MEDIANEDO, pp. 693 y 755 (145, 207) |
| Área de protección de las palomas | §49 | 49 | [11r](Ms158_11r.jpg) | 25 · 72 | Alvar, ERA, YUNTAN y TIENE, pp. 722, 743 y 798 (174, 195, 250). Ruiz-Zorrilla p. 880 (334) |
| El molinero y el aro | §98 | 97 | [20v](Ms158_20v.jpg) | 44 · 129 | Alvar, elipsis, ARO y PULGAR, pp. 650, 680 y 778 (102, 132, 230) |
| Las medidas | §99 | 98 | [20v](Ms158_20v.jpg) | 44 · 129 | Alvar, MEDIA y MEDIDAS, p. 755 (207) |

En 20v, arriba, la rúbrica del aro queda sobre tres líneas de texto. Se distingue el pago de un maravedí por el molinero y una referencia a la mano con el pulgar. La rúbrica inferior abre las medidas. El pasaje superior por sí solo deja sin explicar dónde están los sacos, por qué falta el aro, si se detuvo el molino o cuánto mediría una pieza local en centímetros. El medianedo de 7r aparece en un procedimiento por una acusación de haber llevado a una mujer por la fuerza. La reunión invernal pertenece al argumento del juego.

[Pasajes.json](Pasajes.json) incluye extractos breves con ortografía actualizada, síntesis, localizadores y dos rectángulos en píxeles de la imagen original. El campo `zona` define la vista inicial. `renglon` delimita la guía opcional. Se expresan en el orden izquierda, arriba, ancho y alto. El visor ofrece lectura asistida y deja la transcripción crítica para una revisión paleográfica específica.

## Uso en una aplicación local

El archivo de **656 198 bytes** funciona sin conexión. Solo la consulta voluntaria de enlaces externos requiere red. El documento no lee partidas ni escribe datos del juego. En una pestaña independiente, los fragmentos `#35`, `#49`, `#98` y `#99` abren la referencia de 1953. Sin fragmento abre §98.

Para integrarlo en un marco de consulta basta asignar su contenido íntegro a `iframe.srcdoc`. El ensayo aislado utilizó `sandbox="allow-scripts allow-downloads"`. Conviene limitar las comunicaciones a la ventana que realmente aloja el lector mediante `event.source === iframe.contentWindow`. Los mensajes solo intercambian el número de referencia y el estado del visor.

| Emisor | Mensaje | Uso |
| --- | --- | --- |
| Lector | `{tipo:'folio-elegido',articulo:98}` | Informa de la primera selección y de las posteriores. El número es el de 1953. |
| Lector | `{tipo:'folio-listo'}` | El marco admite la petición de la aplicación. La primera selección ya se ha anunciado. |
| Aplicación | `{tipo:'folio',articulo:49}` | Solicita una de las cuatro referencias. El lector comprueba que el emisor sea la ventana padre. |
| Lector | `{tipo:'cerrar-folio'}` | Botón de regreso o Escape. La aplicación decide el cierre y devuelve el foco. |

Para reabrir el último pasaje, conservar la referencia deseada hasta que llegue `folio-listo`. El primer aviso de carga puede ser el §98 predeterminado. El marco aislado usa un origen opaco. De ahí que los mensajes se dirijan a la ventana concreta con `postMessage(datos,'*')` y se compruebe el remitente al recibirlos.

## Reproducción local

Desde la carpeta `Sepulveda`, `python -B Arte/Coloma/Manuscrito/publicar.py` verifica los tres JPEG y genera el HTML a partir de `Lector.html.in`, `Procedencia.json` y `Pasajes.json`. La prueba `python -B Pruebas/Coloma/lector.py` comprueba correspondencias, zoom, guía, mensajes y cierre con la red desactivada.

Para repetir la extracción a partir de una copia ya disponible del PDF exacto, ejecutar `python -B Arte/Coloma/Manuscrito/extraer.py /ruta/Rms158.pdf` con Pillow y Poppler instalados. Se contrastan las dos huellas antes de ejecutar `pdfimages -j` para cada página. Se conserva la codificación JPEG original. Los archivos se pueden comprobar con [el control de integridad](../../../Pruebas/Coloma/verificar.py).
