# Próximo objetivo después del quinto hito

**Recorrer desde el Trigo hasta el Museo con la mula sujeta en los dos cruces y demostrar qué se ve en la Subida al apoyar el pie.** Repetir después la elección y la devolución de la carga. Mantener [la entrega actual](Jugar/Sepulveda.zip), su estado de prueba y la referencia geográfica. Las cuatro revisiones de imagen siguen por debajo del umbral de 8/10 en varias categorías. La expansión hacia otros barrios depende de que antes se reconozcan los dos recorridos principales.

## Prioridad de campo y geometría

1. **Subida El Salvador.** Numerar cada contrahuella desde el pie de la cuesta. Medir nariz, anchura útil y desnivel por ambos lados y en el centro. Fotografiar los encuentros del pavimento y los descansillos con escala. Conservar las dos franjas de paso y desagües que muestren las vistas fechadas. Los 46 peldaños de OSM son una pista. Contrastar por separado los tramos con datos de vuelo y las fotos de campo. Mantener un ensayo reversible del borde de los cinco saltos mejor acotados en la parte superior. Verificar apoyos, distancia al terreno, vistas laterales y el recorrido en ambos sentidos. Revisar también la profundidad de la reja en cada acceso de la iglesia. [Cuaderno de tomas](Arte/Subida/Campo.pdf).
2. **Plaza del Trigo, España y Barbacana.** Levantar la esquina de Los Fueros, las rasantes bajo soportales y los extremos del castillo. Verificar las dos aceras y el muro de la curva contra las [secciones de calzada](Arte/Calzada/Secciones.csv). Enfrentar el reloj desde un punto donde quepa la espadaña. Conservar el encuadre de paso a pie junto al balcón y permitir levantar la vista sin ensanchar la calle.
3. **Corral y Museo.** Los [rayos del segundo 85](Pruebas/Web/Sondas/ruta_085.00.json) sitúan el fondo neutro a la derecha en F0554-00-005. Comprobar las jambas y el pie de los paños 005 y 006 de 0556 antes de tocar su altura. Comprobar la dimensión de los aleros con puntos independientes de la cubierta y el cambio entre vuelos. Separar calzada superior y servicio en la esquina de 0571. En la unión de dos niveles hacen falta secciones y pruebas de paso por cada lado.
4. **Azogue.** Medir ambas jambas y el suelo exterior e interior de Parte_0591. El paso propuesto, desplazado 1,13 m al sur del eje, es de laboratorio. Probar ida y vuelta por ambos lados con cámara baja y alta, tres estados de carga y la mula. Mantener el bloqueo original al mostrar la base.
5. **Inventario.** Actualizar [Frentes.csv](Arte/Geometria/Frentes.csv) y [Tomas.csv](Arte/Geometria/Tomas.csv) por identificador. Conservar los estados aproximado y pendiente si faltan fotografías actuales, medidas de detalle o control independiente. Preservar fuentes, permisos y fecha de cada cambio. No publicar datos particulares.

## Juego y evaluación

- Al recoger la cuerda a los 51,25 s se ve un salto del extremo de unos 86 cm. Ensayar una suelta progresiva con mano, muñeca y extremo visibles. Medir la continuidad a 30 y 60 Hz, las intersecciones con la ropa y el terreno y la respuesta inmediata al control. Repetir el [segundo control de cruces](Pruebas/Web/cruces.json).
- Registrar una partida continua desde antes de decidir la vía. Mostrar la deuda, el primer saco, el guardado y la recuperación, la devolución del segundo y el puesto de Inés al día siguiente. Contrastar ante el puesto las tres colas y la reparación tardía. Verificar que el aviso de entrega y el nuevo trabajo se entienden a pie de calle.
- Repetir a la misma hora la ruta y la Subida con y sin el dibujo de las colisiones. Grabar por separado. Repetir [las mediciones sin captura](Docs/Rendimiento.md) en equipo con GPU, con resolución interna y datos de memoria.
- Entregar al siguiente revisor la consigna, referencias, archivos anónimos y métricas sin informar de cuál es la versión nueva. Una prueba de orientación sin rótulos con vecinos seguirá siendo necesaria. [Último dictamen](Pruebas/Revision/Revision_4.md).

## En un equipo con Unreal Engine 5.5

Seguir [la preparación de Unreal](Docs/Unreal.md), compilar Development Editor y comprobar el módulo en un proyecto recién extraído. Generar los mapas y Blueprints y guardar un registro del editor. Abrir primero el mapa vacío y después el de recursos. Verificar escala, orientación, posición del pivote y normales, sombras, colisión, entrada, cámara y apoyo antes de activar una malla en la ruta. Las pruebas de C++ portátil cubren el núcleo. Quedan por probar dentro del motor el mapa, el controlador real, la interfaz, el guardado en disco, la iluminación y el rendimiento de una compilación para PC.

Antes de publicar otro hito, repetir la [extracción y verificación](Docs/Pruebas.md) en una copia limpia y documentar qué cambia y qué sigue provisional.
