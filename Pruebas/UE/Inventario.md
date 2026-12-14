# Inventario para la prueba de Unreal

Resultado del conversor y sus lectores. No se inició el motor. Los conteos de triángulos describen archivos de intercambio y no indican cuántas caras renderizará una cámara.

El archivo VIS1 contiene 217 secciones, 2.324.817 vértices y 1.309.586 triángulos. Incluye 27 GLB y las capas geométricas de ensayo.

Hay 147 partes catastrales ocultas solo en el laboratorio más la excepción 0591, cuyo paso provisional tiene una colisión independiente. El resto de sustituciones mantiene las huellas de referencia. Se conservan 39 prolongaciones inferiores. Se omiten los apoyos de 0532, 0533, 0584, 0830 porque se oculta el volumen original.

Los contornos de colisión comprenden 3 obstáculos del museo, 4 del frente de la casa consistorial y 51 de las entregas adicionales. El conjunto de 16 sectores de pavimento mide 1359,51 m² al sumar sus máscaras. Sus juntas y alturas están pendientes de medición.

## Implantación visual

| Fuente | Sustituye | Superpuesta a | Triángulos | Obstáculos adicionales | SHA-256 abreviado |
|---|---|---|---:|---:|---|
| [Azogue_ensayo](../../Arte/Geometria/Azogue_ensayo.glb) | 0591 | — | 15.380 | 0 | `7d7bb9da7ab0` |
| [Castillo_ensayo](../../Arte/Geometria/Castillo_ensayo.glb) | 0540 | — | 46.656 | 0 | `1086332e1b25` |
| [Museo_ensayo](../../Arte/Referencias/Museo_ensayo.glb) | 0586 | — | 26.796 | 0 | `6df9edb665a0` |
| [Salvador_ensayo](../../Arte/Referencias/Salvador_ensayo.glb) | 0394, 0395, 0396 | — | 50.192 | 0 | `59187d3a4c4b` |
| [Trigo_ensayo](../../Arte/Referencias/Trigo_ensayo.glb) | 0551 | — | 30.536 | 0 | `6d426ba0f873` |
| [Plaza821_ensayo](../../Arte/Referencias/Plaza821_ensayo.glb) | 0821 | — | 12.424 | 0 | `e7d9b149a6b9` |
| [Carcel_ensayo](../../Arte/Geometria/Carcel_ensayo.glb) | — | 0539, 0541, 0542 | 44.816 | 0 | `5621bece8bfd` |
| [Plaza834_ensayo](../../Arte/Referencias/Plaza834_ensayo.glb) | — | 0834 | 23.156 | 0 | `e714bfe7dac0` |
| [Copas](../../Pruebas/Figuras/Alzado/Copas.glb) | — | — | 98.176 | 12 | `279d4696156e` |
| [Vehiculos](../../Pruebas/Figuras/Alzado/Vehiculos.glb) | — | — | 12.324 | 3 | `3cb9bd11e7a5` |
| [Casco_2025](../../Arte/Geometria/Techos/Casco_2025.glb) | [Selección de cubiertas](../../Arte/Geometria/Techos/partes.json) | — | 28.860 | 0 | `8ef0fc923cf6` |
| [Norte_ensayo](../../Arte/Geometria/Norte_ensayo.glb) | 0817, 0819 | — | 18.480 | 0 | `48ca9e91aa83` |
| [Barbacana_ensayo](../../Arte/Geometria/Barbacana_ensayo.glb) | 0532, 0533, 0538, 0584, 0809, 0812, 0813, 0814, 0815 | 0810 | 51.508 | 0 | `9ac44c698e0b` |
| [Santos_ensayo](../../Arte/Geometria/Santos_ensayo.glb) | 0590 | 0582, 0583, 0587 | 32.096 | 9 | `36d125620885` |
| [Esquina25_ensayo](../../Arte/Referencias/Esquina25_ensayo.glb) | 0747, 0748, 0750 | 0749 | 9.964 | 4 | `ab9be798a0c3` |
| [Este11_ensayo](../../Arte/Referencias/Este11_ensayo.glb) | 0799, 0800, 0801 | — | 31.356 | 0 | `8275c0319f58` |
| [Este9_ensayo](../../Arte/Referencias/Este9_ensayo.glb) | 0797, 0798 | — | 39.404 | 0 | `b11271a0cec9` |
| [Soportales_ensayo](../../Arte/Referencias/Soportales_ensayo.glb) | 0829, 0830, 0832 | 0831 | 44.188 | 10 | `9a8b7bcffc00` |
| [Sur13_ensayo](../../Arte/Referencias/Sur13_ensayo.glb) | 0706, 0707, 0708, 0709, 0710, 0711, 0712, 0713 | — | 13.020 | 2 | `8a6cf8a1158f` |
| [Sur15_ensayo](../../Arte/Referencias/Sur15_ensayo.glb) | — | 0807, 0808 | 32.784 | 0 | `0da052551e78` |
| [Sur16_ensayo](../../Arte/Referencias/Sur16_ensayo.glb) | 0806 | — | 26.648 | 0 | `cd4bce14b38e` |
| [Sur17_ensayo](../../Arte/Referencias/Sur17_ensayo.glb) | 0803, 0805 | 0802, 0804 | 7.216 | 0 | `95be9c45b1cd` |
| [Sur18_ensayo](../../Arte/Referencias/Sur18_ensayo.glb) | 0762 | 0761 | 34.272 | 2 | `e8eb34f7f6fa` |
| [Sur19_ensayo](../../Arte/Referencias/Sur19_ensayo.glb) | 0758 | 0759 | 15.096 | 3 | `fd34ed82d875` |
| [Sur24_ensayo](../../Arte/Referencias/Sur24_ensayo.glb) | 0751 | 0752, 0753, 0756, 0757 | 41.020 | 2 | `064453b467c1` |
| [Codo_ensayo](../../Arte/Subida/Codo_ensayo.glb) | 0530, 0531 | — | 49.092 | 18 | `46a9d0ff9322` |
| [Teatro_ensayo](../../Arte/Subida/Teatro_ensayo.glb) | 0534, 0535 | — | 3.876 | 1 | `cfd6a99cc9ec` |

## Superficies

| Sector | Material | Área en planta (m²) | Triángulos |
|---|---|---:|---:|
| P01 | adoquin_plaza | 288,094 | 68.644 |
| P02 | losa_clara | 318,505 | 24.870 |
| P03 | losa_clara | 28,116 | 2.401 |
| P04 | losa_clara | 116,895 | 10.205 |
| A01 | adoquin_azogue | 55,482 | 19.571 |
| A02 | adoquin_plaza | 12,898 | 3.436 |
| A03 | losa_clara | 9,218 | 1.103 |
| A04 | adoquin_azogue | 30,182 | 10.495 |
| T01 | losa_clara | 60,441 | 4.065 |
| T02 | losa_clara | 108,623 | 8.528 |
| M01 | adoquin_azogue | 13,828 | 4.861 |
| B01 | losa_clara | 5,224 | 1.030 |
| B03 | losa_clara | 8,414 | 1.504 |
| B04 | losa_clara | 7,817 | 2.842 |
| B08 | losa_clara | 14,593 | 4.606 |
| ES01 | empedrado_irregular | 281,181 | 301.471 |

Se emplean 4 mm de separación gráfica para la junta y 10 mm para la pieza. La colisión sigue el terreno. Se aplican las formas y tonalidades como hipótesis de estudio.

El [inventario completo](../../Content/Datos/Ensayos.json) contiene las procedencias, las cajas espaciales y las huellas SHA-256. El [registro de pruebas](resultados.txt) permite comprobar el lector C++ y el resto de datos del cliente.

SHA-256 de la superficie de 2025

`2854263d525eae95228fce7cd4819b48023db3e054a1a74e736ae111c94ab9d7`

SHA-256 de VIS1

`ab27fa5a4916cc353ae6e84e15fccacd57c69463e2ec38722f94cdef1db41d3e`
