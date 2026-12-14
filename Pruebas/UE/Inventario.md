# Inventario para la prueba de Unreal

Resultado del conversor y sus lectores. No se inició el motor. Los conteos de triángulos describen archivos de intercambio y no indican cuántas caras renderizará una cámara.

El archivo VIS1 contiene 365 secciones, 3.372.718 vértices y 1.804.535 triángulos. Incluye 59 GLB y las capas geométricas de ensayo.

Hay 198 partes catastrales ocultas solo en el laboratorio más la excepción 0591, cuyo paso provisional tiene una colisión independiente. El resto de sustituciones mantiene las huellas de referencia. Se conservan 36 prolongaciones inferiores. Se omiten los apoyos de 0532, 0533, 0570, 0571, 0584, 0585, 0830 porque se oculta el volumen original.

Los contornos de colisión comprenden 3 obstáculos del museo, 4 del frente de la casa consistorial y 512 prismas adicionales. Los 22 contornos del pretil de Los Fueros se dividen en 152 prismas convexos según los apoyos de su perfil, conservando las esquinas originales. Los 19 contornos de La Peña y San Bartolomé conservan sus aristas exteriores al separar los entrantes. El conjunto de 25 superficies de calle y jardín mide 2357,93 m² al sumar sus máscaras. Sus juntas y alturas están pendientes de medición.

## Implantación visual

| Fuente | Sustituye | Superpuesta a | Triángulos | Obstáculos adicionales | SHA-256 abreviado |
|---|---|---|---:|---:|---|
| [Azogue_ensayo](../../Arte/Geometria/Azogue_ensayo.glb) | 0591 | — | 25.492 | 0 | `9c7cba6d39e9` |
| [Castillo_ensayo](../../Arte/Geometria/Castillo_ensayo.glb) | 0540 | — | 64.676 | 0 | `7644ced57e8a` |
| [Museo_ensayo](../../Arte/Referencias/Museo_ensayo.glb) | 0586 | — | 26.932 | 0 | `18ac813b2b6d` |
| [Salvador_H06](../../Arte/Subida/Poniente/Salvador_H06.glb) | 0394, 0395, 0396 | — | 50.368 | 2 | `f7164e4d8fea` |
| [Trigo_ensayo](../../Arte/Referencias/Trigo_ensayo.glb) | 0551 | — | 38.984 | 0 | `f5887aa4de14` |
| [Plaza821_ensayo](../../Arte/Referencias/Plaza821_ensayo.glb) | 0821 | — | 12.424 | 0 | `e7d9b149a6b9` |
| [Carcel_ensayo](../../Arte/Geometria/Carcel_ensayo.glb) | — | 0539, 0541, 0542 | 34.964 | 0 | `e051080cec70` |
| [Plaza834_ensayo](../../Arte/Referencias/Plaza834_ensayo.glb) | — | 0834 | 23.156 | 0 | `e714bfe7dac0` |
| [Copas](../../Pruebas/Figuras/Alzado/Copas.glb) | — | — | 98.176 | 12 | `279d4696156e` |
| [Ramaje_UE](../../Arte/Subida/Frentes/Bordes/Copas/Curva/Ramaje_UE.glb) | — | 0506, 0507 | 51.792 | 0 | `3b6b5ed7a59f` |
| [RamajeMargen_UE](../../Arte/Subida/Ladera/RamajeMargen_UE.glb) | — | — | 174.564 | 0 | `7d70b1db9ba3` |
| [Vehiculos](../../Pruebas/Figuras/Alzado/Vehiculos.glb) | — | — | 12.468 | 3 | `502839992b1a` |
| [Casco_2025](../../Arte/Villa/Casco/Casco_2025.glb) | [Selección de cubiertas](../../Arte/Villa/Casco/partes.json) | — | 27.324 | 0 | `eee238666f54` |
| [Norte_ensayo](../../Arte/Geometria/Norte_ensayo.glb) | 0817, 0819 | — | 18.700 | 0 | `dafe5bbdf755` |
| [Ala537_ensayo](../../Arte/Geometria/Ala537_ensayo.glb) | 0537 | — | 6.696 | 0 | `da07f50ec026` |
| [Alfonso_ensayo](../../Arte/Geometria/Alfonso_ensayo.glb) | 0556 | — | 42.580 | 0 | `dfb48e5dcaae` |
| [Bajada_ensayo](../../Arte/Geometria/Bajada_ensayo.glb) | 0491 | 0492, 0493 | 22.196 | 8 | `2bd0ce1e4a5a` |
| [Barbacana_ensayo](../../Arte/Geometria/Barbacana_ensayo.glb) | 0532, 0533, 0538, 0584, 0809, 0812, 0813, 0814, 0815 | 0810, 0585 | 59.284 | 0 | `442f6c96e658` |
| [Cubierta571_ensayo](../../Arte/Geometria/Cubierta571_ensayo.glb) | 0571 | — | 4.872 | 0 | `d31bfbf753ee` |
| [Remate_ensayo](../../Arte/Geometria/Remate_ensayo.glb) | 0585 | — | 4.620 | 0 | `8c235f717624` |
| [Santos_ensayo](../../Arte/Geometria/Santos_ensayo.glb) | 0590 | 0582, 0583, 0587 | 47.516 | 9 | `ef6895b64d4f` |
| [Terraza_ensayo](../../Arte/Geometria/Terraza_ensayo.glb) | — | 0815, 0817 | 2.008 | 3 | `edff535d2f12` |
| [Fueros_ensayo](../../Arte/Precision/Fueros_ensayo.glb) | — | — | 5.284 | 22 | `968e28eb3dfc` |
| [Merlones_ensayo](../../Arte/Precision/Merlones_ensayo.glb) | — | — | 624 | 21 | `ea61f43bace9` |
| [Cruce_ensayo](../../Arte/Referencias/Cruce_ensayo.glb) | 0566, 0570 | — | 33.296 | 0 | `2e40b3be7f7e` |
| [Curva_ensayo](../../Arte/Referencias/Curva_ensayo.glb) | — | — | 296 | 14 | `3abf62f6dcdd` |
| [Encuentro_ensayo](../../Arte/Referencias/Encuentro_ensayo.glb) | — | 0542, 0747, 0748 | 21.866 | 0 | `84a97f6b63ad` |
| [Esquina25_ensayo](../../Arte/Referencias/Esquina25_ensayo.glb) | 0747, 0748, 0750 | 0749 | 9.964 | 4 | `ab9be798a0c3` |
| [Este11_ensayo](../../Arte/Referencias/Este11_ensayo.glb) | 0799, 0800, 0801 | — | 31.356 | 0 | `8275c0319f58` |
| [Este9_ensayo](../../Arte/Referencias/Este9_ensayo.glb) | 0797, 0798 | — | 39.404 | 0 | `b11271a0cec9` |
| [Fernan12_ensayo](../../Arte/Referencias/Fernan12_ensayo.glb) | — | 0571 | 2.428 | 9 | `bcded17e02d3` |
| [Fondo_ensayo](../../Arte/Referencias/Fondo_ensayo.glb) | 0280, 0442, 0444, 0479, 0480, 0487, 0726, 0727, 0732, 0744, 0779, 0781 | — | 1.280 | 0 | `ebc00fafdf87` |
| [Ladera_ensayo](../../Arte/Referencias/Ladera_ensayo.glb) | 0488, 0489, 0490 | — | 27.716 | 0 | `df1a9382e5b9` |
| [Moviles_ensayo](../../Arte/Referencias/Moviles_ensayo.glb) | — | — | 7.052 | 9 | `bab8602f2f52` |
| [Peana_ensayo](../../Arte/Referencias/Peana_ensayo.glb) | — | — | 60 | 1 | `2925e84be503` |
| [Soportales_ensayo](../../Arte/Referencias/Soportales_ensayo.glb) | 0829, 0830, 0832 | 0831 | 44.188 | 10 | `9a8b7bcffc00` |
| [Sur13_ensayo](../../Arte/Referencias/Sur13_ensayo.glb) | 0706, 0707, 0708, 0709, 0710, 0711, 0712, 0713 | — | 13.020 | 2 | `8a6cf8a1158f` |
| [Sur15_ensayo](../../Arte/Referencias/Sur15_ensayo.glb) | — | 0807, 0808 | 32.784 | 0 | `0da052551e78` |
| [Sur16_ensayo](../../Arte/Referencias/Sur16_ensayo.glb) | 0806 | — | 26.648 | 0 | `cd4bce14b38e` |
| [Sur17_ensayo](../../Arte/Referencias/Sur17_ensayo.glb) | 0803, 0805 | 0802, 0804 | 7.216 | 0 | `95be9c45b1cd` |
| [Sur18_ensayo](../../Arte/Referencias/Sur18_ensayo.glb) | 0762 | 0761 | 38.388 | 2 | `62ed73b4a4ec` |
| [Sur19_ensayo](../../Arte/Referencias/Sur19_ensayo.glb) | 0758 | 0759 | 15.096 | 13 | `fd34ed82d875` |
| [Sur24_ensayo](../../Arte/Referencias/Sur24_ensayo.glb) | 0751 | 0752, 0753, 0756, 0757 | 41.020 | 2 | `064453b467c1` |
| [Cierre_ensayo](../../Arte/Subida/Cierre_ensayo.glb) | — | 0506, 0507 | 18.924 | 48 | `5b1d95412140` |
| [Codo_ensayo](../../Arte/Subida/Codo_ensayo.glb) | 0530, 0531 | — | 49.092 | 18 | `46a9d0ff9322` |
| [Eulogio_ensayo](../../Arte/Subida/Eulogio_ensayo.glb) | 0506, 0507 | — | 27.612 | 13 | `23d41d38edf8` |
| [Fernan5_ensayo](../../Arte/Subida/Fernan5_ensayo.glb) | 0527, 0528, 0529 | — | 14.628 | 10 | `47150d15a491` |
| [Fernan_ensayo](../../Arte/Subida/Fernan_ensayo.glb) | 0508, 0509 | — | 16.416 | 5 | `2b19f1bd1fd6` |
| [Levante_ensayo](../../Arte/Subida/Levante_ensayo.glb) | — | 0394, 0396 | 76 | 6 | `a77fa5a8f120` |
| [Margen_ensayo](../../Arte/Subida/Margen_ensayo.glb) | — | — | 13.844 | 43 | `dbd8ad3c9767` |
| [Pretil_ensayo](../../Arte/Subida/Pretil_ensayo.glb) | — | — | 15.440 | 41 | `09e6b68c660f` |
| [Teatro_ensayo](../../Arte/Subida/Teatro_ensayo.glb) | 0534, 0535 | — | 3.876 | 7 | `cfd6a99cc9ec` |
| [Oeste_ensayo](../../Arte/Trigo/Oeste_ensayo.glb) | 0543, 0545 | 0544, 0547 | 13.404 | 0 | `62a90c3678ba` |
| [Sur_ensayo](../../Arte/Trigo/Sur_ensayo.glb) | 0549, 0550, 0552 | — | 10.336 | 1 | `30a3af72dc94` |
| [Castron_ensayo](../../Arte/Villa/Castron_ensayo.glb) | 0434, 0435, 0436, 0437 | — | 67.888 | 0 | `532677c23874` |
| [Figon_ensayo](../../Arte/Villa/Figon_ensayo.glb) | 1019, 1020, 1021, 1022 | — | 26.100 | 1 | `a2a5847cee5d` |
| [Ortigales_ensayo](../../Arte/Villa/Ortigales_ensayo.glb) | 0836, 0837, 0838 | — | 48.324 | 0 | `4f5ec2e137cc` |
| [Pares_ensayo](../../Arte/Villa/Pares_ensayo.glb) | 0579, 0580, 0581, 0787 | — | 43.344 | 0 | `b1b93f33d9aa` |
| [Pena_ensayo](../../Arte/Villa/Pena_ensayo.glb) | 0428, 0429, 0430, 0431, 0432, 0433 | — | 95.916 | 18 | `d8500456b908` |

## Superficies

| Sector | Material | Área en planta (m²) | Triángulos |
|---|---|---:|---:|
| P01 | adoquin_plaza | 290,040 | 3.038 |
| P02 | losa_clara | 321,923 | 4.889 |
| P03 | losa_clara | 10,791 | 233 |
| P04 | losa_clara | 102,947 | 2.194 |
| P05 | adoquin_plaza | 100,835 | 2.142 |
| P06 | losa_clara | 78,442 | 2.166 |
| A01 | adoquin_azogue | 61,527 | 1.915 |
| A02 | adoquin_plaza | 16,164 | 347 |
| A03 | losa_clara | 13,732 | 363 |
| A05 | losa_clara | 2,283 | 91 |
| A04 | adoquin_azogue | 30,182 | 577 |
| T01 | losa_clara | 88,802 | 9.806 |
| T02 | losa_clara | 138,616 | 2.279 |
| T03 | losa_clara | 23,267 | 682 |
| M01 | adoquin_azogue | 13,828 | 355 |
| B01 | losa_clara | 5,224 | 348 |
| B03 | losa_clara | 8,414 | 510 |
| B04 | losa_clara | 7,817 | 1.106 |
| B08 | losa_clara | 14,593 | 1.784 |
| ES01 | empedrado_irregular | 341,077 | 19.611 |
| LF01 | losa_clara | 54,351 | 10.180 |
| J01 | suelo_de_jardin | 211,707 | 3.042 |
| LF02 | tono_intermedio | 29,597 | 5.580 |
| BA01 | calzada | 368,500 | 14.836 |
| BA02 | tono_intermedio | 23,272 | 1.891 |

En T01 se han recortado 263 losas al contorno. En 33 de ellas se distinguen los dos extremos en la foto. Las piezas cubren 85,1868 m². El argumento `-SinAtlas` permite contrastar los colores planos por pieza. Consulta el [despiece](../../Arte/Trigo/Firme/Losas.json) para distinguir las hipótesis.

En P01 y P05 la [tesela de la plaza](Adoquin.json) sigue la superficie de 390,875 m² de los dos sectores. Se emplean dos normales de escala propia, una sola textura de color y rugosidad, y 10 mm de separación visual sobre la rasante.

El [paño T02](Carcel.json) usa una sola proyección de 24 × 12 m frente a la Cárcel. Los sectores LF02 y BA02 mantienen el tono intermedio de grano fino. En BA01 se ensaya un [adoquín oscuro](Barbacana.json) con las hiladas orientadas según el eje curvo de la calle. La opción `-Asfalto` devuelve a BA01 el material anterior. Las transiciones de LF02, BA02 y BA01 ocupan los 55, 28 y 58 cm finales. Se conservan las mallas físicas y el sonido de las pisadas.

El [paño del Regidor](Regidor.json) mantiene el origen y la extensión de las UV de glTF. Los [torreones del Castillo](Torreones.json) repiten la mampostería cada 4 m. Son hipótesis de acabado sobre la geometría 0540, pendientes de cotejo en campo.

La [canaleta de la Subida](AtlasCanal.json) proyecta ES01 mediante UV con origen superior izquierdo. En J01, el [mantillo de ensayo](Mantillo.json) se proyecta sobre el plano dominante del talud. El mantillo sigue la malla de origen a 10 mm y ES01 a 0,5 mm de la rasante y carecen de colisión. J01 se excluye del registro de pisadas sobre adoquín.

El resto de sectores emplea las [tres familias de pavimento de Three](Calzadas.json) a 10 mm de la rasante. En LF01 la banda sigue el eje de 98 estaciones de Los Fueros. Se conserva un color por vértice para equipos sin estos mapas. La colisión sigue el terreno. El despiece es una hipótesis de estudio.

El [inventario completo](../../Content/Datos/Ensayos.json) contiene las procedencias, las cajas espaciales y las huellas SHA-256. El [registro de pruebas](resultados.txt) permite comprobar el lector C++ y el resto de datos del cliente.

SHA-256 de la superficie de 2025

`6e27eab72dc4c88cae7b9d4fc13fa7200ec1d586fee14f4e99e6b6c73fb74138`

SHA-256 de VIS1

`b61d59146d45ee95fad6db6ad8071f466a4f970193a18d7a07b34209965e908c`
