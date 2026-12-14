# Próximo objetivo después del séptimo hito

**Completar el pueblo como escenario visitable autónomo.** Los edificios y el terreno se comparten entre los modos. Se aplaza el desarrollo de personajes, diálogos y trama.

## Geometría y materiales de la villa

1. **Traseras de la Barbacana vistas desde Alfonso VI.** Replantear la cara noreste de 0810 y su encuentro con 0811 y 0579. Cotejar la foto oblicua tomada frente al 2, las otras vistas disponibles y los retornos LiDAR. Mantener el frente de la Barbacana y el garaje. En el acceso 7, revisar el brillo del fondo sin hoja visible. Comprobar marcha, oclusión y reapertura de las vistas 26, 29 y 35. Reservar en el inventario los huecos no observados.
2. **Continuidad de los tejados y de la hoz.** Examinar el extremo de la parte 0134 y los demás errores espaciales superiores a un metro. Clasificar las cubiertas pendientes por falta de datos, cuerpos solapados y vegetación. Comparar orientación de los estratos, textura y silueta de las paredes de la hoz con imágenes actuales.
3. **San Bartolomé, La Peña y Castrón.** Verificar los extremos de los pretiles, la alineación de los troncos, los encuentros con el terreno y las cotas independientes de cada entrada. Revisar las medianeras y traseras.
4. **Rendimiento.** Medir el tiempo hasta el primer fotograma, las pausas de cámara y los percentiles de tiempos al caminar y al volar, en particular en las vistas de mucha vegetación.
5. **Unreal.** Incorporar el suelo exterior de 1,25 m, dar apoyo propio a cada paso elevado y hacer posible la visita sin partida. Probar en el editor las mallas trasladadas de las dos aceras. Conservar las entradas por coordenadas y el sistema en centímetros. Medir con GPU real.

## Trabajo de campo del recorrido principal

1. **Subida El Salvador.** Numerar cada contrahuella desde el pie de la cuesta. Medir nariz, anchura útil y desnivel por ambos lados y en el centro. Fotografiar los encuentros del pavimento y los descansillos con escala. Conservar las dos franjas de paso y desagües que muestren las vistas fechadas. Los 46 peldaños de OSM son una pista. Contrastar por separado los tramos con datos de vuelo y las fotos de campo. Mantener un ensayo reversible del borde de los cinco saltos mejor acotados en la parte superior. Verificar apoyos, distancia al terreno, vistas laterales y el recorrido en ambos sentidos. Revisar también la profundidad de la reja en cada acceso de la iglesia. [Cuaderno de tomas](Arte/Subida/Campo.pdf).
2. **Plaza del Trigo, España y Barbacana.** Levantar la esquina de Los Fueros, las rasantes bajo soportales y los extremos del castillo. Verificar las dos aceras y el muro de la curva contra las [secciones de calzada](Arte/Calzada/Secciones.csv). Enfrentar el reloj desde un punto donde quepa la espadaña. Conservar el encuadre de paso a pie junto al balcón y permitir levantar la vista sin ensanchar la calle.
3. **Corral y Museo.** Los [rayos del segundo 85](Pruebas/Web/Sondas/ruta_085.00.json) sitúan el fondo neutro a la derecha en F0554-00-005. Comprobar las jambas y el pie de los paños 005 y 006 de 0556 antes de tocar su altura. Comprobar la dimensión de los aleros con puntos independientes de la cubierta y el cambio entre vuelos. Separar calzada superior y servicio en la esquina de 0571. En la unión de dos niveles hacen falta secciones y pruebas de paso por cada lado.
4. **Azogue.** Medir ambas jambas y el suelo exterior e interior de Parte_0591. El paso propuesto, desplazado 1,13 m al sur del eje, es de laboratorio. Probar ida y vuelta por ambos lados con cámara baja y alta, tres estados de carga y la mula. Mantener el bloqueo original al mostrar la base.
5. **Inventario.** Actualizar [Frentes.csv](Arte/Geometria/Frentes.csv) y [Tomas.csv](Arte/Geometria/Tomas.csv) por identificador. Conservar los estados aproximado y pendiente si faltan fotografías actuales, medidas de detalle o control independiente. Preservar fuentes, permisos y fecha de cada cambio. No publicar datos particulares.

## Comprobación de las entregas

Restaurar una copia limpia del proyecto. Contrastar las sumas de los HTML y las mallas. Comprobar la vuelta entre mapa, pie y vuelo y el encuadre del mismo punto en Blender. Comparar contra las [pruebas de la villa](Docs/Villa.md). Indicar lo que siga sin medición independiente. En un equipo con Unreal Engine 5.5 seguir la [preparación de editor](Docs/Unreal.md) y registrar capturas y rendimiento del cliente en hardware real.
