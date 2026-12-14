"""Compone una comparativa local a partir de los impactos opacos y la cartografía aportada."""
from pathlib import Path
import json,struct
base=Path(__file__).resolve().parent
leer=lambda p:json.loads(p.read_text(encoding='utf-8'))
ids=leer(base/'Cubiertas.json')['sustituye_visual']
v=leer(base/'Oclusiones.json')['lecturas']
cat=leer(base.parents[3]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
p={i:cat[i][1][0]for i in ids}
lab={
'Torre':['Torreón','Doce piezas en la ladera',732,'Desde arriba se distinguen el tejado a cuatro aguas de 0732, las cubiertas próximas a San Gil y las vertientes al otro lado del valle.','La cámara se sitúa sobre el torreón sur. Esta posición de estudio no acredita un acceso público.'],
'Aerea':['Sobre el Trigo','Al otro lado del tejado',726,'El conjunto de Sancho García 27 aparece en el extremo derecho, detrás de la Casa Consistorial. El ajuste reúne las dos vertientes de las partes 0726 y 0727.','La leve diferencia de altura entre los bordes de ambas partes procede de ajustar por separado los retornos de cada contorno.'],
'EV114':['Enlace','Vista de vuelta hacia el Trigo',732,'A los 16 m del Enlace, el cierre de Los Fueros interrumpe la vista de las cubiertas. Amplía el área señalada para buscar el borde de teja de 0732.','EV114 está a 1,65 m sobre la rasante del perfil. Con esta resolución sólo se distinguen ocho píxeles del tejado y ninguno de fachada.'],
'IV326':['Inicio','Desde Los Fueros',480,'La mirada de vuelta en el origen de la ruta se dirige a poniente. El pretil de Los Fueros oculta por completo los doce edificios de este ensayo.','Esta pareja de control se conserva para demostrar la oclusión. Las posibles diferencias de ruido e iluminación entre cálculos no indican visibilidad de la malla.'],
'C29':['Esquina','España y Trigo',779,'Una estrecha abertura permite ver tres piezas del conjunto de San Gil. Al bajar la altura atribuida a la casa más próxima aparecen las otras dos.','La cámara C29 mira hacia las plantas superiores a 21 mm. En la vista ampliada se aprecia el alcance real del cambio al pie del edificio.'],
'Lateral':['Cumbrera','La línea de teja en el 27',727,'La altura anterior dejaba el frente casi bajo la calzada en parte del recorrido. El ajuste conserva el contorno y eleva ambas vertientes hasta el encuentro medido.','El color es orientativo. La cámara elevada sobre el lateral permite revisar la unión entre los dos cuerpos.'],
'Paso27':['Calle','Caminando por Sancho García',726,'Prueba en la dirección de la calle desde 1,65 m sobre su eje. La fachada queda a la izquierda, donde antes se perdía parte de su altura.','El ensayo comprueba el volumen y la continuidad visual del eje. Hay desniveles, accesos, mobiliario y vegetación pendientes de medir.'],
'SC27':['N.º 27','El bajo y la pendiente',727,'La referencia de abril de 2015 muestra un gran portón, luces altas y huecos en dos niveles. La bajante divide la fachada.','Falta fijar cuánto corresponde a cada parte, las alturas de umbral y el encuentro con el terreno. La pared sigue lisa hasta resolverlos.'],
'SC21':['N.º 21','El faldón de cuatro aguas',732,'La foto de 2015 permite reconocer cinco ejes de huecos y una entrada central detrás del pretil. El vuelo de 2025 respalda la forma del tejado.','La foto corresponde a la fachada oriental. En el recorrido de juego aparecen otras dos caras del edificio.'],
'PasoGil':['San Gil','Un paso estrecho entre dos casas',779,'El eje atraviesa la caída de la ladera. Los dos sólidos conservan la proyección de cada huella, incluido el quiebro que estrecha la vista.','No se han añadido peldaños, vuelos, balcones ni nuevos obstáculos. Las cotas transversales piden observación a pie.'],
'SG1':['San Gil 1T','El tejado baja hacia la esquina',781,'El vuelo de septiembre de 2025 mide una vertiente corta y muy inclinada. La foto de abril de 2015 enseña una entrada en el nivel superior.','El edificio estaba en obra cuando se tomó esa foto. Los medios auxiliares y el acabado de entonces quedan fuera de la malla.']}
puntos={}
for k,t in lab.items():
 r=v[k]
 def nombre(estado):
    f=base/'Vistas'/(k+'_'+estado+'.png')
    if estado=='Base' and k in ['Torre','Aerea'] and not f.exists():
        f=base.parent/'Vistas'/(k+'_Con.png')
    return f
 a,b=[nombre(e)for e in ['Base','Con']]
 def dimension(f):
    with f.open('rb')as fd:
        assert fd.read(8)==b'\x89PNG\r\n\x1a\n'
        fd.seek(16);return struct.unpack('>II',fd.read(8))
 assert dimension(a)==dimension(b) and a!=b
 rel=lambda f:str(f.relative_to(base))if f.is_relative_to(base)else '../'+str(f.relative_to(base.parent))
 if r['rectangulos_de_control_px']:assert str(t[2]) in r['rectangulos_de_control_px'],k
 puntos[k]=dict(leyenda=t,antes=rel(a),ahora=rel(b),anterior=r['visibles_antes'],posterior=r['visibles_ahora'],teja=r['teja_ahora'],
   por_parte=r['parte_antes_ahora'],cajas=r['rectangulos_de_control_px'])
d=dict(camaras=puntos,partes=p)
plantilla=(base/'plantilla.html.txt').read_text(encoding='utf-8')
(base/'Comparar.html').write_text(plantilla.replace('@@DATOS@@',json.dumps(d,ensure_ascii=False,separators=(',',':'))),encoding='utf-8')
