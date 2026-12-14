# Compás · Brazos, rodillas y apoyo de Elvira

La comprobación combina tres ensayos. [Las dos partidas](../../../Movimiento/Mandos/Compas/Sepulveda_Dos_partidas.json) comparan los mandos de Plano 10 y Compás en Chromium. El [ensayo de perfil](control.json) mantiene fija la trayectoria de Pisadas y Compás para aislar la postura. El [banco de movimiento](Resultados.json) amplía el recorrido a 288 series y 119.265 posturas por versión. En este último informe, «antes» es la figura inicial y «después» es Compás.

La marcha es procedimental. Los pies usan el perfil de suelo y la distancia recorrida, y la rodilla se calcula desde la cadera y el pie. La ropa se ajusta después. La fase del hombro, la flexión del codo y el retardo de la mano dependen del régimen de marcha. Las cifras de CMU son una referencia de escala y fase. Faltan una valoración independiente de esta versión y una comparación de la interpretación del personaje en Unreal.

## Contraste con movimiento humano

La [medición](../braceo.py) toma la separación de las dos muñecas proyectada sobre el avance. Se resta el percentil 1 al 99. Es un recorrido relativo de las dos muñecas. Los valores negativos del desfase indican que la muñeca llega después del tobillo opuesto. La flexión del codo se expresa en grados, con los percentiles 5, 50 y 95.

| Serie | Rapidez en m/s | Recorrido en cm | Desfase en ms | Codo |
|---|---:|---:|---:|---|
| [Pisadas](BrazosP12.json) | 1,65 | 93,51 | 0 | 11,2 / 21,6 / 31,8 |
| [Compás](Brazos.json) | 1,65 | 56,58 | −33,3 | 17,3 / 29,9 / 41,0 |
| [CMU 16_21 y 16_22](ReferenciaBrazos.json) | 1,63–1,69 | 52,06–62,58 | −33,3 a −8,3 | 18–19 / 29–31 / 41–44 |
| Pisadas | 3,50 | 90,48 | −50 | 78,5 / 88,7 / 98,6 |
| Compás | 3,50 | 68,56 | +50 | 82,4 / 102,4 / 123,9 |
| CMU 09_01, 03, 07 y 11 | 3,43–3,56 | 52,50–70,34 | +58,3 a +66,7 | 73–90 / 101–109 / 119–128 |

Las [rodillas](Cinematica.json) flexionan 15,49 / 32,47 / 66,72° al caminar a 1,65 m/s. La máxima segunda diferencia de la flexión a 60 Hz baja de 7,14 a 4,07° respecto a [Pisadas](../Pisadas/Cinematica.json). A 3,5 m/s, la flexión en el percentil 5 baja de 26,44 a 14,70°. En las [tomas humanas](../Referencias.json) a esa velocidad la rodilla se extiende más. El percentil 95 de la segunda diferencia en carrera sube de 4,27 a 4,59°. Es una medida de brusquedad, sensible a la frecuencia de muestreo.

## Qué se comprobó en la calle

- Ninguna inversión del orden lateral de las botas ni solape superior a 0,5 mm en el banco. De 238.530 lecturas de bota, ninguna rebasó el suelo más de 1 mm. En las 46.903 observaciones con manos libres y zancada amplia, el brazo y la pierna del mismo lado nunca avanzaron juntos.
- Los [contactos](Contactos.json) incluyen 6.188 instantes junto a una pared de un total de 17.949. Se inspeccionaron 2.945.488 vértices de bota o caña. No se detectaron cruces por encima del umbral de 0,5 mm. Se midieron aparte el [vestido](../../Actuacion/Compas/prenda.json), los [brazos junto a la pared](../../Actuacion/Compas/pared.json) y la [manipulación de los sacos](../../Actuacion/Compas/carga.json).
- En [rasante](Rasante.json) hay 137.292 parejas consecutivas con la misma bota a 1 mm del suelo o menos. La mayor deriva a lo largo del suelo es de 1,617 mm, en el paso 89 de cambio18. En Pisadas era de 1,145 mm. Ambas son inferiores al límite del ensayo, 2 mm. Las [huellas del perfil](Apoyos.csv) mostraron un máximo de 0 mm en los 889 pares de Compás. Esa escena solo cubre la plaza.
- [Orientación relativa de la bota](Torsion.json) frente a la pelvis en contacto. En el Trigo el percentil 95 es de 28,81° y el máximo de 51,03°. En la sucesión de cambios de tecla aún se llega a 75,78°. Esta medición combina giro de la cadera, dirección de la pierna y rotación de la bota. Queda por afinar el relevo sobre la punta en los cambios rápidos.
- [Muestra de coste](RendimientoNormal.json) de 9.264 cálculos de postura. Mediana 0,043 ms, p95 0,127 ms, p99 0,213 ms y máximo 22,40 ms. Seis superaron 16,67 ms, un 0,065 %. El ensayo de Node omite el vestuario, el motor gráfico y el navegador. El coste total se mide por separado.

## Repetir

Usa las órdenes de [Pisadas](../Pisadas/LEEME.md) con los módulos actuales. Para los brazos, desde la carpeta superior a esta, con NumPy instalado y el formato de [las referencias](../LEEME.md), ejecuta lo siguiente.

```bash
node cinematica.mjs | python3 braceo.py > /tmp/compas-brazos.json
python3 braceo.py --cmu "$DIRECTORIO_MARCADORES" > /tmp/compas-referencia.json
```

El segundo comando necesita las tomas originales. Se incluyen sus identificadores y medidas agregadas. Para la lectura de la comparación de teclado consulta [movimiento y controles](../../../Movimiento/LEEME.md).
