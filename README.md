# SEPÚLVEDA — EL PESO DEL AGUA

**Sepúlveda de hoy. Una historia de 1300.**

Elvira, arriera, llega al Trigo. Ocho sacos salieron del horno y solo seis llegaron al molino. El alcalde ya encontró el molino sin aro. Para saber qué ocurrió con el porte habrá que seguir otra pista.

## Hito 01 · Los dos sacos

La primera entrega contiene las reglas del caso, sus diálogos, pruebas reproducibles y nueve partidas de control. El prototipo se ejecuta en Three.js. El proyecto de destino es Unreal Engine 5. Los resultados del navegador y del núcleo portátil se documentan por separado de las pruebas que requieren el editor.

- [Historia y fuentes del Fuero](Docs/Historia.md)
- [Guía de la misión con desenlaces](Docs/Mision.md)
- [Pruebas de decisiones](Pruebas/Mision/resultado.json)
- [Partidas para comparar las tres mañanas](Pruebas/Mision/Partidas/)

### Confirmar las reglas

Desde la raíz, con Node.js 24, ejecuta las dos pruebas sin dependencias externas.

```sh
node Pruebas/Mision/comprobar.mjs
node Pruebas/Mision/secuencias.mjs
```

Se probaron 16 casos, las 38 acciones del catálogo y 80 secuencias de 90 acciones. La ubicación de cada saco, los testimonios y las deudas se conservan por separado. La inspección del molino queda fuera de la regla de atribución.

### Tres mañanas en el mismo puesto

| Resolución | Hogazas | Fila | Trabajo |
|---|---:|---:|---|
| Queja pública | 14 | 1 | Inés ofrece un porte |
| Pacto privado cumplido | 12 | 2 | Elvira debe un viaje a Sol |
| Silencio | 3 | 7 | Martín propone reparar más adelante |

![El puesto de Inés al alba tras el pacto privado](Docs/Capturas/08_Alba_privada.jpg)

[Ver la queja pública](Docs/Capturas/07_Alba_publica.jpg) · [Ver el silencio](Docs/Capturas/09_Alba_silencio.jpg)

El trazado utiliza ETRS89 / UTM 30N, EPSG:25830. El origen local es E 437250, N 4572050 y cota 900 m. La escala de trabajo es métrica. Quedan por verificar en campo los alzados, peldaños, descansillos, pasos y elementos urbanos. Las escenas del horno y del molino son decorados de ficción.

Material para pruebas internas. Mantener separados los datos originales, las fuentes con restricciones de uso y las obras derivadas.
