# Plaza del Trigo 5 · Cómo leer la parte 0543

Abre el visor de Trigo 5 con un navegador. Las tres vistas permiten comparar la llegada en el juego, girar la nube y recorrer dos ortofotos del IGN. En la nube usa el desplegable para cambiar de pulso y arrastra para girar. El plano de la cuadrícula tiene un metro de paso. Los puntos se muestran incluso al quedar tras la superficie de ensayo.

## Qué cambia en la calle

En septiembre de 2025 se observó una diferencia con la cubierta de 2023. La parte catastral tiene 44,15 m². El recorte que no cubren los faldones ajustados a la nube abarca 32,35 m². Sin una toma reciente de la calle no podemos establecer si el frente está cerrado, qué pasó con la cubierta o qué había sobre la parcela. Se mantiene la colisión completa de Catastro, incluida la zona aparentemente abierta. La revisión cambia únicamente la malla visible y la oclusión ambiental de la capa de estudio.

Todas las posiciones usan coordenadas locales en metros. Suma 437250 al primer valor para obtener el este, 4572050 al segundo para el norte y 900 al tercero para la cota. El sistema es ETRS89 / UTM 30N, EPSG 25830.

## Conservar la evidencia

Se separaron 106 puntos por debajo de cota local 81 m. Se usaron las clases 1 a 4 en el recorte interior con margen de 35 mm. Ninguno se borra del registro.

- Hay siete primeros impactos cuyo código señala otro retorno. En seis se ha identificado un segundo impacto del mismo pulso mediante el tiempo GPS, canal y pasada. Cinco segundos impactos quedan también en el conjunto de 106 y otro cae fuera del recorte. La diferencia vertical va de 0,886 a 1,229 m. El pulso sin segundo impacto cotejado no cuenta en esos seis.
- Alrededor de esos primeros impactos se agrupan los puntos elevados más de 28 cm sobre la rejilla. Para enlazar dos se exigen menos de 52 cm en planta y una diferencia vertical menor de 27 cm. Los tres grupos contienen 3, 2 y 11 ecos. Se repite con 27 combinaciones de umbral en `estratos.py`. En las 27 se separan los mismos 16 puntos. Un retorno aislado se muestra en salmón.
- Los otros 89 puntos, incluidos los 33 de clase suelo, definen el apoyo inferior. Se limita a triángulos de lados inferiores a 98,5 cm. La cota se evalúa por Shepard local con radio de 86 cm. La extensión de su cara superior es 12,59 m² en planta y no rebasa el polígono. Se cierra el faldón en los bordes para evitar huecos. El contorno de ese material neutro es el límite de los datos que se han unido, no una pared medida.
- El ensayo anterior unía 105 muestras en una única superficie. En la vista 3D permite localizar los picos que introducía ese supuesto. La proyección de caras de más de 75° pasa de 0,297 m² a cero, excluidos los faldones de cierre.

## Comparación interna

Al retirar cada uno de los mismos 89 ecos bajos y volver a determinar las agrupaciones con el resto, el error absoluto mediano de predicción baja de 0,112 a 0,083 m. El percentil 95 pasa de 0,707 a 0,336 m. Si se evalúan los 106 niveles contra una sola superficie, el percentil 95 sube de 0,841 a 1,024 m. Por eso los 17 ecos restantes se conservan por separado y no se usan para reconstruir sin evidencia una estructura vertical sobre el suelo.

La comprobación utiliza una única pasada, 7531, de 13/09/2025. El ráster de referencia es común a ambas series. Solo una medición independiente podría establecer el error topográfico. Las dos vistas del juego están en el instante cero. La segunda contiene además mejoras en otras partes del juego, como la optimización de los paños.

## Reproducción en el proyecto

Desde `Arte/Trigo/Solar`, con NumPy, SciPy, Shapely 2.1 y laspy con lazrs para extraer los pulsos.

```bash
python huella.py
python residuos.py
python lectura.py /ruta/PNOA_2025_437_4573.laz /tmp/trigo_543.npz
python estratos.py
python visor.py AN8 AO4 /tmp/Trigo_5.zip
```

Si utilizas el registro incluido `pulsos.json` puedes omitir la lectura del LAZ. Para exportar la nueva malla desde la raíz del proyecto usa `LOTE=oeste LLEGADA=1 blender -b --factory-startup --python-exit-code 1 --python Arte/Trigo/modelar.py`. Se puede reproducir la comparación anterior con `SOPORTE_0543=Arte/Trigo/Solar/bajos.json` y una ruta alternativa de salida en `TALLER_TRIGO`.

## Fuentes y licencia

- Dirección General del Catastro, INSPIRE BU, municipio 40227. Datos sin carácter oficial.
- Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.
- Ortofotos PNOA MA, julio de 2023, y OrtoExpeditaLIDAR 2025, © IGN, CC BY 4.0. Consulta y rejilla en `Arte/Referencias/IGN` y `Arte/Subida/PNOA_expedita_2025.json`. Transformación a coordenadas locales y ampliación de la zona. [Licencia CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Trazado y contexto viario de las capturas © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).

