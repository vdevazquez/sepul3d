"""Mide la distribución de luma en dos pares de capturas, sin modificarlas."""
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image, __version__ as version_pillow

BASE = Path(__file__).resolve().parent
# Rectángulos elegidos a mano en el interior de las figuras. Al pie se
# incluyen otras dos zonas de suelo para observar la sombra de contacto.
ZONAS = {
    'cargarS1': {
        'Saco': (576, 309, 656, 397),
        'Elvira': (631, 224, 665, 247),
        'Cenefa': (667, 310, 712, 326),
        'Mano': (669, 379, 688, 393),
        'Ojo de la mula': (949, 240, 983, 271),
        'Saya': (636, 435, 700, 497),
        'Suelo bajo la punta': (674, 606, 700, 620),
        'Suelo contiguo': (614, 606, 640, 620),
    },
    'descargarS2': {
        'Saco': (596, 306, 674, 402),
        'Elvira': (629, 224, 665, 247),
        'Cenefa': (688, 301, 715, 317),
        'Mano': (692, 373, 707, 387),
        'Inés': (510, 274, 572, 298),
        'Saya': (628, 442, 685, 488),
        'Suelo bajo la punta': (594, 568, 621, 576),
        'Suelo contiguo': (623, 570, 650, 578),
    },
}


def observar(imagen, zona):
    x0, y0, x1, y1 = zona
    rgb = imagen.load()
    colores = [rgb[x, y] for y in range(y0, y1) for x in range(x0, x1)]
    valores = sorted(.2126*r + .7152*g + .0722*b for r, g, b in colores)
    n = len(valores)
    p5, p50, p95 = (valores[round(p*(n-1))] for p in (.05, .50, .95))
    return {
        'pixeles': n, 'p5': round(p5, 3), 'p50': round(p50, 3),
        'p95': round(p95, 3), 'p95_p5': round(p95-p5, 3),
        'luma_250_o_mas': sum(x >= 250 for x in valores),
        'luma_5_o_menos': sum(x <= 5 for x in valores),
        'canales_con_valor_255': {
            canal: sum(color[k] == 255 for color in colores)
            for k, canal in enumerate('RGB')
        },
    }


def toma(carpeta, caso):
    d = BASE / carpeta
    origen = json.loads((d / 'capturas.json').read_text(encoding='utf-8'))
    registro = origen['casos'][caso]
    f = d / (caso + '_camina.jpg')
    with Image.open(f) as foto:
        assert foto.mode == 'RGB' and foto.size == (1280, 720)
        zonas = {k: observar(foto, v) for k, v in ZONAS[caso].items()}
    return {
        'html': origen['sha256Html'], 'foto': f.relative_to(BASE).as_posix(),
        'sha256Jpeg': sha256(f.read_bytes()).hexdigest(),
        'fase': registro['fases']['camina']['t'], 'zonas': zonas,
    }


def principal():
    tomas = {}
    for caso, zonas in ZONAS.items():
        antes = toma('ControlLuz', caso)
        ahora = toma('Calle', caso)
        assert abs(antes['fase'] - ahora['fase']) < .02
        diferencias = {}
        for zona in zonas:
            a, b = antes['zonas'][zona], ahora['zonas'][zona]
            diferencias[zona] = round(b['p95_p5'] - a['p95_p5'], 3)
            print(caso, zona, a['p95_p5'], '→', b['p95_p5'])
        tomas[caso] = {'anterior': antes, 'revision': ahora,
                       'cambio_p95_p5': diferencias}
    resultado = {
        'metodo': 'Luma de los RGB de 8 bits decodificados del JPEG. '
                  'Coeficientes 0,2126 / 0,7152 / 0,0722. '
                  'Percentil por índice redondeado p*(n-1).',
        'rectangulos': 'x inicial, y inicial, x final, y final. Los bordes '
                       'derecho e inferior quedan fuera. Origen superior izquierdo.',
        'pillow': version_pillow,
        'zonas': ZONAS, 'tomas': tomas,
    }
    (BASE / 'contraste.json').write_text(
        json.dumps(resultado, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )


if __name__ == '__main__':
    principal()
