"""Contraste independiente de T01 por losa tras la triangulación sobre la rasante."""
import hashlib
import json
from pathlib import Path
import struct

raiz = Path(__file__).resolve().parents[2]


def leer(ruta):
    return json.loads(ruta.read_text(encoding='utf-8'))


def extraer(datos,sector="T01",material="losa_clara"):
    """Lee la sección de firme desde el mismo VIS1 que consumirá el juego."""
    fichas = leer(datos/'Ensayos.json')['fuentes']
    with (datos/'Ensayos.spl').open('rb') as f:
        assert struct.unpack('<4sI', f.read(8)) == (b'VIS1', sum(len(g['materiales']) for g in fichas))
        for g in fichas:
            es_sector = g['parte'] == 2003 and g['elementos'][0]['id'] == sector
            if not es_sector:
                f.seek(len(g['materiales'])*24 + g['vertices']*36 + g['triangulos']*12, 1)
                continue
            assert g['materiales'] and set(g['materiales']) == {material}
            partes = []
            for _ in g['materiales']:
                parte, nv, nt, *_ = struct.unpack('<4I2f', f.read(24))
                assert parte == 2003
                vertices = list(struct.iter_unpack('<3f20x4s', f.read(nv*36)))
                caras = list(struct.iter_unpack('<3I', f.read(nt*12)))
                partes.append((vertices, caras))
            return g['elementos'][0], partes
    raise AssertionError('No se encuentra la máscara '+sector)


def medir(puntos):
    if len(puntos) < 3:
        return 0.
    return .5 * abs(sum(u*y - v*x for (x,y),(u,v) in zip(puntos, puntos[1:]+puntos[:1])))


def superficie(puntos, s0, s1, d0, d1):
    """Recorta en los ejes de la foto, sin consultar celdas, mallas ni cotas."""
    for eje, k, lado in ((0,s0,1), (0,s1,-1), (1,d0,1), (1,d1,-1)):
        recorte = []
        for a,b in zip(puntos, puntos[1:]+puntos[:1]):
            dentro_a = (a[eje]-k)*lado >= 0
            dentro_b = (b[eje]-k)*lado >= 0
            if dentro_a:
                recorte.append(a)
            if dentro_a != dentro_b:
                t = (k-a[eje]) / (b[eje]-a[eje])
                recorte.append(tuple(u+(v-u)*t for u,v in zip(a,b)))
        puntos = recorte
    return medir(puntos)


def lineal(tono):
    def canal(c):
        return round(255 * (c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4))
    return bytes(canal(x/255.) for x in tono.to_bytes(3, 'big')) + b'\xff'


def comprobar(datos):
    ficha, secciones = extraer(datos)
    registro = ficha['despiece']
    ruta = raiz / registro['archivo']
    assert hashlib.sha256(ruta.read_bytes()).hexdigest() == registro['sha256']
    fuente = leer(ruta)
    mascara = next(f for f in leer(raiz/'Arte/Geometria/firmes.json') if f['id']=='T01')
    x0,y0 = fuente['A']
    tx,ty = fuente['T']
    nx,ny = fuente['N']
    assert abs(tx*nx + ty*ny) < 1e-10
    assert abs(abs(tx*ny-ty*nx)-1) < 1e-10

    def ejes(x,y):
        return ((x-x0)*tx+(y-y0)*ty, (x-x0)*nx+(y-y0)*ny)

    limite = [ejes(x,y) for x,y in mascara['puntos']]
    juntas = lineal(0x897d6b)
    base = 0.
    piezas = fuente['piezas']
    colores = {}
    esperado, real = [], [0.]*len(piezas)
    for i, (s0,s1,d0,d1,tono,vistos) in enumerate(piezas):
        color = lineal(tono)
        assert color != juntas
        colores.setdefault(color, []).append(i)
        esperado.append(superficie(limite, s0,s1,d0,d1))
        for a,b,c,d,_,_ in piezas[:i]:
            assert min(s1,b) <= max(s0,a)+1e-8 or min(d1,d) <= max(d0,c)+1e-8
    for vertices, caras in secciones:
        for indices in caras:
            tri = [vertices[j] for j in indices]
            color = tri[0][3]
            assert all(p[3]==color for p in tri)
            puntos = [ejes(x,y) for x,y,_,_ in tri]
            area = medir(puntos)
            if color == juntas:
                base += area
                continue
            candidatos = []
            for i in colores[color]:
                s0,s1,d0,d1,_,_ = piezas[i]
                if all(s0-.000005 <= s <= s1+.000005 and d0-.000005 <= d <= d1+.000005 for s,d in puntos):
                    candidatos.append(i)
            assert len(candidatos) == 1, (puntos, color)
            real[candidatos[0]] += area
    activos = [i for i,v in enumerate(real) if v > 1e-8]
    observados = sum(piezas[i][5] for i in activos)
    error = max(abs(a-b) for a,b in zip(esperado, real))
    assert error < .00001 and abs(base-medir(limite)) < .0001, (error,base,medir(limite))
    assert abs(ficha['piezas_m2']-sum(real)) < .0001
    assert registro['piezas'] == len(activos) and registro['extremos_observados'] == observados
    print(f'60 OK  T01 · {len(activos)} losas en {sum(real):.4f} de {base:.4f} m², '
          f'{observados} con ambos extremos observados. Color por cara, separación y área por pieza '
          f'con desviación numérica máxima {error*1e6:.3f} mm².')


if __name__ == '__main__':
    comprobar(raiz/'Content/Datos')
