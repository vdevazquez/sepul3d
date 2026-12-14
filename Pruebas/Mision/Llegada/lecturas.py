"""Recuento transparente de ambas hipótesis de lectura sobre un registro ya jugado."""
import json,math,hashlib,sys
from pathlib import Path
def resumen(archivo,nombre='Lecturas.json'):
    datos=json.loads(archivo.read_text())
    def solo_palabras(t):
        t=t.replace('Seguir andando','').replace('Consultar el Fuero · El aro','')
        return sum(any(c.isalnum() for c in token) for token in t.split())
    lineas=[t['texto'] for t in datos['lecturas']]
    reloj=datos['reloj']
    base=sum(reloj[k] for k in ('marcha_s','espera_s','animacion_s'))
    resultado={'origen':archivo.name,'sha':hashlib.sha256(archivo.read_bytes()).hexdigest(),'marcha_espera_y_animacion_s':base,
        'fragmentos':len(lineas),'parametros':'Un segundo para elegir en cada fragmento. Pasos de 1/60 s redondeados al alza. Las lecturas repetidas del diario se incluyen completas. El calendario de la villa se detiene durante estos pasos.',
        'metodos':{'todo':'Tokens separados por blancos, también signos y botones fijos del panel.',
        'palabras':'Palabras con una letra o cifra. Se omiten los botones fijos Seguir andando y Consultar el Fuero · El aro.'},'series':[]}
    for etiqueta,conteo in [('todo',lambda t:len(t.split())),('palabras',solo_palabras)]:
        for ppm in [160,200,230,260,300]:
            pasos=sum(math.ceil(60*(1+conteo(t)*60/ppm)) for t in lineas)
            resultado['series'].append({'metodo':etiqueta,'unidades':sum(map(conteo,lineas)),
                'unidades_minuto':ppm,'lectura_s':round(pasos/60,3),'total_s':round(base+pasos/60,3)})
    assert abs(resultado['series'][2]['total_s']-reloj['total_s'])<.001
    (archivo.parent/nombre).write_text(json.dumps(resultado,ensure_ascii=False,indent=1)+'\n')
    return resultado
if __name__=='__main__':
    for p in sys.argv[1:]:
        for r in resumen(Path(p))['series']:print(r)
