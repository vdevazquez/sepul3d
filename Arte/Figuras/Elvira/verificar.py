"""Verifica los JPEG guardados, la composición de las parejas y su procedencia."""
from pathlib import Path
from argparse import ArgumentParser
import hashlib
import json

D = Path(__file__).resolve().parent
P = D.parents[2]
TOMAS = D/'Vistas'


def firma(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def leer(p):
    return json.loads(p.read_bytes())


def comprobar(juego):
    ficha = leer(TOMAS/'registro.json')
    tomas = ficha['tomas']
    assert not ficha['errores'], ficha['errores']
    assert firma(D/'capturar.py') == ficha['programa']
    if juego:
        assert firma(juego) == ficha['página']
    for partida, sha in ficha['partidas'].items():
        assert firma(P/'Pruebas/Mision/Partidas'/partida) == sha
    for documento in ('medidas', 'roces'):
        datos = leer(D/(documento+'.json'))
        assert datos.get('firmas', datos)['vestuario'] == firma(D/'vestuario.mjs')
    listados = set()
    firmas = set()
    parejas = 0
    for lote in leer(D/'serie.json'):
        for toma in lote['tomas']:
            parejas += 1
            base = None
            for forma in toma.get('formas', ('base', 'postura', 'viaje')):
                nombre = toma.get('id', toma['vista'])+'_'+forma+'.jpg'
                assert nombre not in listados
                listados.add(nombre)
                q = tomas[nombre]
                archivo = TOMAS/nombre
                assert firma(archivo) == q['sha256']
                assert q['sha256'] not in firmas, nombre
                firmas.add(q['sha256'])
                assert firma(D/'vestuario.mjs') == q['vestuario']
                assert firma(D/'camaras.js') == q['camaras']
                assert q['guion'] == lote
                assert q['forma'] == forma and q['vista'] == toma['vista']
                assert len(q['matriz']) == 16
                if toma['vista'] != 'juego':
                    assert abs(q['matriz'][13]-q['cotaSuelo']-1.65) < 1e-8
                if lote.get('charla'):
                    assert q['interaccion'] == 'talk' and 'sol' in q['opciones']
                if lote.get('andar') in ('recto','subida'):
                    assert q['velocidad'] > 0
                if base is None:
                    assert forma == 'base'
                    base = q
                for columna in ('esteNorte','rumbo','altura','matriz','lente','jugadores',
                                'paso','velocidad','ramal','interaccion','t','plano'):
                    assert base[columna] == q[columna], (nombre, columna)
    assert listados == set(tomas) == {p.name for p in TOMAS.glob('*.jpg')}
    print(len(listados), 'fotogramas distintos en', parejas, 'encuadres')
    print('Página de la sesión', ficha['página'])


if __name__ == '__main__':
    args = ArgumentParser(description=__doc__)
    args.add_argument('--juego', type=Path, help='Copia de la sesión para comparar su firma')
    comprobar(args.parse_args().juego)
