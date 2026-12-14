# El borde de Fernán González

[Vista interactiva](Perfil.html) · [Imagen](Perfil.jpg) · [Puntos, residuos y fuentes](Contraste.json)

La vuelta de la mula junto al edificio 0571 dejó un síntoma extraño. Vista desde arriba, su cuerpo parecía tocar a Elvira. En el instante de máximo solape de las proyecciones, sus apoyos estaban a **1,396 m en planta y 2,837 m de desnivel**. El cuerpo y la arriera seguían en dos niveles distintos de la calle. La rejilla del terreno permite deslizarse de uno a otro a velocidad baja. Esta prueba local no cambia la topografía ni crea colisiones en el juego.

## Qué mide el vuelo

Recorte de 7 × 3 m del vuelo del 13 de septiembre de 2025. EPSG 25830, E de 437217,20 a 437224,20 y N de 4572123,50 a 4572126,50. Se reconstruyen las coordenadas de los puntos al centímetro desde los enteros diferenciales de `Arte/Nube/puntos.xyzc`. Es la resolución de almacenamiento. La incertidumbre instrumental y la clasificación son limitaciones adicionales.

De los 110 retornos, 65 corresponden a la clase 2, suelo. Se ordenan por cota y se separan en el mayor salto vertical. Dos ajustes locales de plano por mínimos cuadrados dan estos valores.

| Grupo | Puntos | Cotas en m | Pendiente del plano | Residuo vertical P95 |
|---|---:|---:|---:|---:|
| Alto | 39 | 988,56–989,08 | 10,95 % | 3,38 cm |
| Bajo | 26 | 985,87–986,15 | 7,98 % | 7,12 cm |

El par de puntos de distinto grupo más próximo en planta tiene las coordenadas (437221,16, 4572123,56, 988,56) y (437221,32, 4572124,23, 986,14). Hay 0,689 m en planta entre ellos y 2,42 m de diferencia de altura. En el centro del par se miden 1,562 m al eje de la calle 292739207, 6,213 m al del camino de servicio 292739247 y 2,688 m a la huella 0571. La cartografía suministrada carece de etiqueta de puente o túnel en ambos ejes. Las clases de vegetación y construcción se muestran como contexto en los perfiles. La ortoimagen expedita de 2025 sirve para leer la situación general.

La franja sin retornos de suelo entre ambas cotas no determina si hay muro de contención, talud de tierra, acceso bajo cubierta o un error local de clasificación. Tampoco permite trazar la coronación. Hace falta una vista lateral georreferenciada o una sección comprobada in situ antes de modelar ese borde. La rejilla triangular de 0,50 m interpola parte del cambio, con un máximo local del 456 % en la línea entre las dos muestras. Ese valor describe la **superficie del juego**.

## Cuándo se cruza

El emplazamiento 1 del banco de flanco ya coloca a la pareja en niveles separados al inicio, con 1,785 m de diferencia. Es una configuración artificial de estrés. En el emplazamiento 15 la separación vertical aparece durante la maniobra. Las dos situaciones y el par de puntos de suelo se pueden seleccionar en la ficha. Las secciones proyectan retornos de una banda de 0,60 m a cada lado del eje, o de 0,42 m en la del par. El gráfico usa escalas diferentes en altura y distancia.

`perfiles.mjs` aísla la función `move` mediante segmentos transversales de 3,4 m cada 10 cm entre las progresivas 68,205 y 71,405 del eje 292739207. Evalúa 33 secciones en ambos sentidos sin escaleras ni obstáculos intermedios. Muestra radios de 0,275 m a pie y de 0,57 m para la mula. Se ensayan velocidades constantes de 0,50, 1,65 y 3,85 m/s para la persona y de 0,50 y 1,77 m/s para el animal. La simulación normal trabaja a 60 Hz. Se varía la integración para comprobar sensibilidad al tamaño de paso. Estas pruebas directas no representan la probabilidad de una caída en una partida.

| Filtro aislado | Cruces a 30 Hz | A 60 Hz | A 120 Hz | Avance vertical máx. | Tramos longitudinales completados |
|---|---:|---:|---:|---:|---:|
| Base | 132/330 | 201/330 | 272/330 | 2,911 m | 60/60 |
| Pendiente | 0/330 | 0/330 | 0/330 | 0,720 m | 60/60 |
| Anticipar | 0/330 | 0/330 | 0/330 | 0,506 m | 60/60 |

La base tolera hasta 9 cm de desnivel por paso numérico incluso si se rebasa la razón vertical/horizontal de 1,15. A paso corto, esa tolerancia deja atravesar la pendiente. `Pendiente` elimina ese mínimo en el recorte, salvo un margen de cálculo de 0,0000001 m. `Anticipar` compara la subida hacia delante y hacia atrás en el rumbo de avance, a una distancia de 0,90 radios limitada a 0,41 m. Rechaza si se rebasa 1,15 y el lado de avance supera al de salida en más de 4 mm. Conservar la posibilidad de salir importa tanto como frenar la entrada.

Ninguna variante está activa. Falta validar aproximaciones oblicuas y giros, recuperación con ambos centros ya sobre la pendiente, ancho de paso y relación real entre las dos calles. El control longitudinal solo cubre 4,25 m de la calle alta y 5 m del camino de servicio.

## Reproducción local

Desde `Pruebas/Figuras`, Node 24, Python con NumPy, Playwright y Chromium. La ficha abre también como archivo local dentro del proyecto completo. El proceso lee la ortofoto original y no utiliza red.

```bash
set -e
d=Continuidad/Hilo/Flanco
python -B "$d/Talud/medir.py"
python -B "$d/Talud/visor.py"
python -B "$d/Talud/preparar.py"
for v in Base Pendiente Anticipar
do
  g="$d/Talud/$v.js.txt"
  if [ "$v" = Base ]
  then
    g="$d/geoSegmento7.js.txt"
  fi
  env ESCENA=AN5 VERSION=AN9 ENSAYO="$v" GEO="$g" \
    MOTOR="$d/Peldaños/motor.js.txt" CONTACTO="$d/Peldaños/contactoMula.js.txt" \
    node --import "./$d/bifurcar.mjs" "$d/Talud/perfiles.mjs"
done
python -B "$d/Talud/comprobar.py"
```

Los tres JSON de simulación documentan cada entrada y posición final. `Verificacion.json` comprueba la carga local de la ortofoto, las tres secciones y los doce cambios de visibilidad. Los créditos y las licencias de vuelo, ejes y huellas figuran en el pie de la ficha y en las fuentes del proyecto.
