# Consulta opcional de cartografía histórica de Castilla y León

**Estado de la revisión del 14 de diciembre de 2026.** Esta carpeta contiene código y documentación. La versión jugable, los modelos, los formularios y los mapas de campo prescinden de la serie MapaCyL1. Sus datos, copias, recortes e informes privados quedan fuera del proyecto.

## Qué se puede comprobar

El [programa de consulta](contraste_privado.py) permite que quien ya disponga de una copia local de la cartografía municipal y de los derechos adecuados la contraste con tres ejes del proyecto. Corresponden a la Subida El Salvador, al enlace de Trigo 3 con el Conde y a la vía lateral bajo el pórtico. La herramienta trabaja en memoria, abre el ZIP local en lectura y muestra el informe solo en la terminal. No incluye una función de descarga ni crea archivos de juego. El proyecto funciona sin instalarla.

El historial de [OpenStreetMap](../Evolucion_OSM.json) atribuye a una encuesta del 21 de agosto de 2021 el recuento de 46 peldaños de la Subida. Un cruce entre una polilínea histórica y un eje actual no acredita una tabica. La representación cartográfica puede contener líneas partidas, desvíos, cierres y objetos de varias partes. El levantamiento fotogramétrico histórico tampoco prueba que se conserve el mismo estado.

## Fuente y condiciones de uso

* [Ficha de la serie Cartografía Topográfica Urbana 1:1.000](https://idecyl.jcyl.es/geonetwork/srv/spa/csw?service=CSW&version=2.0.2&request=GetRecordById&id=SPAGOBCYLCITSERCTU01&elementSetName=full&outputSchema=http%3A%2F%2Fwww.isotc211.org%2F2005%2Fgmd) de la Junta de Castilla y León. La ficha de 31/01/2019 indica restituciones fotogramétricas producidas entre 1987 y 2011. El intervalo corresponde a la serie general. Una fecha de escritura de un fichero no permite fechar la observación de una calle.
* [Condiciones publicadas en el portal de datos abiertos](https://datosabiertos.jcyl.es/web/jcyl/RISP/es/Plantilla100/1284235967637/_/_/_). La página recoge los dos regímenes IGCYL-NC e IGCYL-C, contempla el uso con aceptación implícita de las condiciones y exige respetar el sentido de la información. El comentario de la copia municipal consultada indica expresamente IGCYL-NC y remite el uso comercial al Centro de Información Territorial.
* [Decreto 27/2012 de 19 de julio en el BOCYL de 25 de julio de 2012](https://bocyl.jcyl.es/boletines/2012/07/25/pdf/BOCYL-D-25072012-1.pdf), publicación original, páginas 48577 y 48578. El artículo 2.5 exime de licencia la descarga de metadatos. El artículo 3.d prevé la aceptación explícita de las condiciones por el nuevo usuario en la cesión no comercial. El artículo 4.e también contempla una nueva licencia o aceptación explícita en la cesión prevista en ese apartado. La existencia de una modalidad comercial en la web no permite dar por resuelta la cesión de la copia municipal ni de sus derivados.
* El crédito de referencia es **©Junta de Castilla y León**. La cartografía e información geográfica está disponible gratuitamente en www.jcyl.es. Las licencias de los productos PNOA y las condiciones de OpenStreetMap se recogen por separado en [las fuentes del sector](../LEEME.md#fuentes-derechos-y-fechas).

Se ha optado por mantener los datos históricos y sus derivados en el ámbito privado. Esta nota deja constancia de las condiciones observadas. No concede derechos de uso o redistribución.

## Ejecución local

Se utilizó Python 3.13.5 y GDAL/OGR 3.10.3 con GEOS. El paquete Python se importa como osgeo. La primera orden ejecuta casos enteramente sintéticos. La segunda es opcional, solo para quien dispone de una copia y licencia apropiadas. Ejecutar dentro de esta carpeta y sustituir la ruta por la de la copia privada.

```sh
python3 -B prueba_sintetica.py
python3 -B contraste_privado.py /ruta/privada/municipio.zip
```

La herramienta requiere la capa municipal de líneas de edificaciones y construcciones con sistema horizontal EPSG 25830. Distingue entre proximidad, cruce, contacto y coincidencia lineal. Evalúa varias distancias para saber cuánto depende el resultado del ancho de la zona de consulta. Cuenta por separado los contactos puntuales y las entidades con varios cruces. La dirección del eje se indica en el informe. Para consultar las cotas se proyecta cada cruce sobre su segmento original, se descartan las cotas nulas o cero y se compara con la cuadrícula de 2025 anterior a los ajustes de jugabilidad. Se utiliza la componente vertical declarada en la fuente sin transformarla.

El [control sintético](prueba_sintetica.py) verifica cruces simples y múltiples, contactos en extremo, solapes, distancias, interpolación y faltas de cobertura. También comprueba el rechazo de ZIP sin la capa esperada, con capas ambiguas o con rutas no válidas. Las pruebas utilizan geometría creada para ese fin. La salida del programa se debe mantener privada de acuerdo con las condiciones aplicables a la copia. Ninguno de estos cálculos autoriza a completar huecos de la escalera mediante interpolación.

## Prioridad de fotografía basada en el vuelo de 2025

El [desembarco](../Desembarco.md) cambia de pendiente cerca de los 91,12 m desde el Teatro. Los puntos siguientes proceden de [la ficha de campo de la Subida](../Tomas.csv), definida con el eje de OpenStreetMap y el vuelo de 2025.

1. Desde el cruce alto F, con referencia WGS84 41,2978174 y −3,7502205, mirar hacia el Teatro con rumbo verdadero 114,08°. Encuadrar los últimos cantos, el arranque del pretil, la franja lisa y los dos márgenes.
2. Desde EF3, con referencia WGS84 41,2977987 y −3,7501651, mirar hacia el ábside con rumbo verdadero 294,08°. Añadir vistas laterales con solape del 70 al 80 % y, si el acceso lo permite, una escala en el plano medido.
3. En la [vía lateral bajo la galería](../Escalera_lateral.md) comprobar si se ve el mismo punto de giro desde ambos niveles. En [Trigo 3](../Trigo3_campo.pdf) interesa captar la entrada, los bordes ocultos junto al tubo y el último contacto con el Conde.

Las referencias orientan la mirada desde la vía pública. Se recomienda detenerse para fotografiar, guardar las fotos en privado y repetir el recuento sin conocer el resultado de la primera pasada.
