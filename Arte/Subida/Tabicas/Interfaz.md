# Variante de presentación de las cinco tabicas

El ensayo utiliza los módulos de esta carpeta. La física, el trazado, la comprobación de paso, las partidas existentes y la altura de la cámara dependen de `Planeamiento/Perfil_2.json`. La variante cambia únicamente el dibujo de la superficie de esas 121 celdas, la altura que consultan las suelas y la sombra de contacto humana. La circulación lateral continúa cerrada en sus límites anteriores. El eje auxiliar de ensayo no es una nueva vía.

## Three.js en H06

El terreno de la nube de 2025 presenta los cinco fragmentos por defecto. El mapa que se abre con **M** permite elegir «Subida · Comparar con el perfil continuo» y volver con «Subida · Ensayar cinco cantos de piedra». La interfaz guarda la partida y recarga la vista. Esta opción aparece cuando el terreno de la nube está activo y la vista permite guardar. La presencia de `?perfilContinuo=1` elige el perfil anterior, y `?mdt05=1` conserva la maqueta independientemente de la otra opción. El motor evalúa la presencia de la clave en la URL. Para volver al modelo ensayado se retira la clave por completo.

El ensayo previo utilizaba `carga.mjs` y `fisica.mjs` para probar en memoria la corrección. La incorporación a H06 separa los dos conjuntos de dibujo y movimiento desde su creación. No se necesita modificar archivos del motor para reproducir los controles nativos.

En `PrototipoWeb/borde.js` se verifica primero la igualdad de los códigos de celda en ambas mallas. Se conserva el conjunto de marcha con `superior` y se compone el conjunto visible con `relieve` solo cuando corresponde.

```js
export const usarTabicas=usarNube&&(typeof location==='undefined'||!new URLSearchParams(location.search).has('perfilContinuo'))
const marcha=agrupar(piezas)
export const [marchaFaces,marchaVertices]=marcha
export const [bordeFaces,bordeVertices]=usarTabicas?agrupar(piezas.map(z=>z===superior?relieve:z)):marcha
const enTabica=superficieTabicas(relieve,usarTabicas)
export function bordeApoyo(x,y){
 return enTabica(x,y)??bordeZ(x,y)
}
```

El índice de alturas que consulta `bordeZ` se construye exclusivamente sobre `marchaFaces` y `marchaVertices`. La malla que se dibuja utiliza `bordeFaces` y `bordeVertices`. `figuras.js` llama a `bordeApoyo(este,norte)` desde `sueloVisual`. Cuando dos caras con superficie en planta comparten el mismo punto, la función de apoyo elige la cota más alta. En `pisadas.js`, la función `situar` calcula la altura del cuerpo con `bordeZ(...p)??sueloVisual(p)`, y conserva `sueloVisual` para las sondas bajo los pies.

En `sombraContacto.js` se crea un único índice mediante `contactosTabicas(T,bordeCells,bordeFaces,bordeVertices,height,usarTabicas)`. La función `apoyar` aplica `sombraEnPiedra(sh,actor)` después de fijar posición y orientación. Cuando esta devuelve falso se mantiene el retículo previo. Se conserva el cálculo ordinario de las marcas de los pies y su separación de 9 mm para el dibujo.

La sombra dinámica se usa con dos pies, entre x −57 y −45 y entre y 30 y 39 m locales. Los personajes de cuatro apoyos conservan el retículo previo. Un único búfer mutable de hasta 4096 triángulos por sombra activa se actualiza solo en su intervalo útil. El descarte directo al desactivar la variante mantiene el camino ordinario en toda la villa. Los ensayos de apoyo se hicieron con Elvira. Las otras anatomías y los animales requieren validación propia.

## Unreal Engine y Blender

`Visible.json` contiene 2647 vértices, en metros este, norte y cota ortométrica menos 900 m. Las 121 celdas y las 70 aristas de perímetro se corresponden con las de `Perfil_2.json`. Usar el original para BOR1, navegación y guardado. Para el dibujo, retirar únicamente las caras de este sector y sustituirlas por sus 5222 triángulos. Conservar la precisión de coordenadas de los bordes en Float32, sin reajustar el perímetro sobre el terreno. El valor `t` es la última componente de cada triángulo.

| t | Cantidad | Uso |
| --- | ---: | --- |
| 0 | 5002 | Suelo ES01 con proyección existente. Área en planta positiva. Sonda descendente desde arriba para la suela y proyección de contacto sobre la misma cara. |
| 1 | 220 | Piedra vertical. Se omite al recortar el pavimento y consultar cotas en planta. Carece de área planimétrica. |

El estudio `Tabicas.blend` contiene la comparación y sus ayudas de lectura. El GLB se destina a inspección del estudio. Para incorporar solo el suelo se utiliza la malla numérica de `Visible.json`. No se añade colisión a la pieza ni se cambia la selección de material en el resto de la ruta.

## Comprobaciones mínimas al incorporar

1. Verificar el mismo hash de `Perfil_2.json` y el de `Visible.json` indicado en `Vistas_apoyo.json`.
2. Comparar idéntica marcha entre ambos modos y comprobar que no se mueve la cámara ni cambia el paso. El control negativo obliga a la marcha a usar la malla abrupta y produce detenciones. Se excluye del uso ordinario.
3. Comparar las siete parejas de la carpeta `Apoyo`, incluidas las dos orientaciones de luz en la primera tabica y la diagonal a ras de bota en la tercera.
4. Ejecutar las sondas de suela y los controles de sombra. El contacto de la sombra se compara una vez descontado el desplazamiento de dibujo de 9 mm.
5. Verificar una marcha exterior y el modo MDT05 con y sin selector. Comprobar el empalme de los 70 bordes en cada motor después de cualquier reindexación.
