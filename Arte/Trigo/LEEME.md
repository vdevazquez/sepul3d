# Plaza del Trigo · estudios Sur y Oeste

En Blender, los modelos aislados dejan libre el fondo. El estudio conjunto de [Geometría](../Geometria/) conserva las casas vecinas y la rasante del vuelo de 2025. En el juego se puede volver al Catastro desde el mapa. Todas las cotas y anchos se expresan en metros. Se resta el origen E 437250, N 4572050 y cota 900 en EPSG:25830.

## Qué se ha representado

| Dirección | Frentes de referencia | Lectura provisional | Qué comprobar en la plaza |
|---|---|---|---|
| Trigo 2 | F0549-00-002 y F0550-00-000 | Dos puertas. Dos ejes altos con balcones alternos. Bajantes, cableado, cajas, soporte neutro y esquinal | Ancho y cota de puertas, antepechos, bajantes, acabado y uso actual de la planta baja |
| Trigo 9 | F0552-00-000 | Portón bajo dos huecos con persianas. Paños horizontales, juntas, barandilla, mástil y papelera | Posición, clase y permanencia de la papelera, verjas, zócalo y persianas |
| Trigo 3 | F0547-00-000 | Rejería, dos balconeras superpuestas, alero, acometida, soporte y placa de la plaza | Umbral, escalera, cota de meseta y pasamanos. El suelo no resuelve los escalones |
| Trigo 4 | F0544-00-006 y F0545-00-003 | Tres huecos en planta baja, dos y tres en las plantas superiores, toldo, persianas, cables y bajante | Estado del comercio, salida del balcón, ancho y continuidad hacia el 5 |
| Trigo 5 | Parte 0543 | Cambio de cubierta entre campañas. Cuerpos laterales y retornos bajos de 2025 en material de estudio. Parcela cerrada al juego | Fotografiar desde ambos extremos de la plaza. No se asigna causa al cambio, ni se afirma el estado posterior a septiembre de 2025 |

Los frentes 2, 9, 3 y 4 se han individualizado con la geometría y la dirección de la DGC, el vuelo PNOA, y la observación exterior en imágenes institucionales del 13 de abril de 2015. Las imágenes de consulta, sus URL de parcela y los datos particulares quedan fuera del proyecto. Las mallas, colores, materiales y rótulos neutros son propios. Los marcos están sobre un cerramiento ciego. No se han proyectado fotografías ni se ha deducido la distribución de los interiores. Los portalones, antepechos y toldos requieren una medición independiente antes de considerar un hueco dentro de 15 cm de su posición real.

## Contraste con LiDAR

El [ajuste](ajuste.json) selecciona ecos de cubierta de clase 6, aparta uno de cada cinco tras una permutación reproducible y ajusta uno o dos faldones con pérdida de Cauchy. Para la parte estrecha del 4 se ajusta el plano junto al paño vecino. Solo se sustituye el volumen local indicado en [Oeste](Oeste_ensayo.json). Las superficies de comparación salen de alturas de la maqueta de Blender. La tabla mide error vertical absoluto sobre la reserva de la misma campaña. Comparte las incertidumbres del vuelo.

| Zona | Puntos de ajuste / reserva | Mediana inicial | Mediana ajustada | p95 ajustado | Máximo |
|---|---:|---:|---:|---:|---:|
| Trigo 2 | 260 / 65 | 3,398 m | 0,035 m | 0,096 m | 0,127 m |
| Trigo 9 | 227 / 57 | 3,689 m | 0,021 m | 0,074 m | 0,162 m |
| Trigo 4, frente | 357 / 90 | 1,171 m | 0,048 m | 0,132 m | 0,277 m |
| Fondo del 4 | 38 / 10 | 0,974 m | 0,065 m | **1,206 m** | 1,282 m |
| Fondo del 5 | 17 / 5 | 0,397 m | 0,085 m | 0,247 m | 0,277 m |
| Medianera 4 y 5 | 60 / 15 | 3,618 m | 0,024 m | **0,653 m** | 1,710 m |

En los fondos el número de puntos es pequeño. Tres retornos reservados del fondo del 4 y uno en la medianera discrepan en más de medio metro. Mantener el aviso al evaluar la silueta desde arriba. El error de cubierta no es una medida de los huecos ni del desplazamiento horizontal de la huella.

Al retirar un metro de margen del polígono 0543 quedan 58 retornos. Dieciséis son de suelo y ninguno es de edificio. En cambio, hay ecos de cubierta en los edificios próximos. El [control de Tejados](../Geometria/Techos/control_543.json) coteja ambos vuelos. El [primer ensayo](retornos_bajos.json) mezclaba retornos de niveles distintos. En la variante activa del Oeste, [el análisis por pulsos y estratos](Solar/LEEME.md) separa 89 retornos bajos, 16 sobre ese nivel y uno aislado. El relieve inferior es provisional. La parcela sigue cerrada y no se incorpora una conexión vial.

## Reconstrucción

Con las dependencias de Python, la base y los productos LiDAR preparados, ejecutar desde la raíz las siguientes órdenes. Los resultados pequeños de la primera orden ya se incluyen, por lo que la segunda se puede ejecutar sin la nube bruta.

```bash
python Arte/Trigo/levantamiento.py /ruta/nube.npz
blender -b --factory-startup --python-exit-code 1 --python Arte/Trigo/modelar.py
```

Para las vistas aisladas, definir RENDER=1, MUESTRAS=32 y PORCENTAJE=100 en el entorno de Blender. Se admiten LOTE=sur y LOTE=oeste. Los manifiestos contienen las sustituciones y el número de triángulos. [Sur](Sur_ensayo.json) sustituye 0549, 0550 y 0552. [Oeste](Oeste_ensayo.json) sustituye 0543 y 0545 y añade los alzados a 0544 y 0547 sin repetir sus cubiertas. Escala métrica y ejes de traslación de [taller.py](../Geometria/taller.py).

Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, 40227, sin carácter oficial. [Fechas, licencia y límites de las fuentes](../../Docs/Fuentes.md).
