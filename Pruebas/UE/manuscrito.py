"""Empaqueta únicamente los tres folios locales y el comentario del lector del Fuero."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import struct
import zlib

root = Path(__file__).resolve().parents[2]
src = root / 'Arte/Coloma/Manuscrito'
dest = root / 'Content/Historia'
code = root / 'Source/Sepulveda/Nucleo/Pasajes.inl'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--comprobar', action='store_true', help='Verifica sin modificar las copias del proyecto.')
test = parser.parse_args().comprobar


def save(path, data):
    if test:
        if path.read_bytes() != data:
            raise ValueError(f'Copia desactualizada de {path.relative_to(root)}')
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def jpeg(data):
    """Dimensiones de las tres copias baseline, sin abrir el PDF ni recodificar."""
    if data[:2] != b'\xff\xd8' or data[-2:] != b'\xff\xd9':
        raise ValueError('JPEG incompleto')
    pos = 2
    while pos < len(data) - 9:
        key, size = struct.unpack_from('>HH', data, pos)
        if key == 0xffc0:
            height, width = struct.unpack_from('>HH', data, pos + 5)
            return width, height
        if key == 0xffda or key < 0xff00 or size < 2:
            break
        pos += 2 + size
    raise ValueError('Se esperaba un marco de JPEG baseline')


def literal(text):
    if not isinstance(text, str) or not text.strip() or any(ch in text for ch in '{}\n\t'):
        raise ValueError('Texto histórico incompleto o con órdenes de formato')
    return json.dumps(text, ensure_ascii=False)


def box(region, width, height):
    x, y, w, h = region
    if not (all(type(v) is int for v in region) and 0 <= x < x+w <= width and 0 <= y < y+h <= height):
        raise ValueError(f'Recuadro fuera del folio de {width} × {height}')
    return '{'+','.join(map(str, region))+'}'


def read(name):
    return json.loads((src / name).read_text(encoding='utf-8'))


metadata = read('Procedencia.json')
notes = read('Pasajes.json')
folios = {f['folio']: f for f in metadata['folios']}
order = ('98','49','35','99')
if (metadata['signatura'], metadata['derechos']) != ('U/Bc Ms 158','Public Domain Mark 1.0'):
    raise ValueError('Revisar la atribución y el estado de los derechos')
if set(folios) != {'07r','11r','20v'} or set(notes) != set(order):
    raise ValueError('Cambió el conjunto de referencias del manuscrito')
lines = ['// Generado con Pruebas/UE/manuscrito.py a partir de Arte/Coloma/Manuscrito.',
         'inline constexpr Folio Hojas[] = {']
for i, (name, f) in enumerate(sorted(folios.items())):
    file = f'Ms158_{name}.jpg'
    if file != f['archivo'] or not re.fullmatch(r'Ms158_[0-9]{2}[rv]\.jpg', file):
        raise ValueError(file)
    raw = (src/file).read_bytes()
    if (hashlib.sha256(raw).hexdigest(), len(raw), jpeg(raw)) != (f['sha256'], f['bytes'], (f['ancho'],f['alto'])):
        raise ValueError(f'No coincide la ficha de procedencia de {file}')
    save(dest/file, raw)
    f['hoja'] = i
    fields = [literal(name), literal(file), f['ancho'], f['alto'], f['bytes'], f'0x{zlib.crc32(raw):08x}u']
    lines.append('    {'+', '.join(map(str,fields))+'},')
lines += ['};','inline constexpr Pasaje Pasajes[] = {']
for article in order:
    item = notes[article]
    f = folios[item['folio']]
    fields = [article, f['hoja'], literal(item['margen'])]
    fields += [box(item[k],f['ancho'],f['alto']) for k in ('zona','renglon')]
    fields += [literal(item[k]) for k in ('tema','oracion','pista','lectura','limite','estudio')]
    lines.append('    {'+',\n     '.join(map(str,fields))+'},')
lines += ['};','']
save(code, '\n'.join(lines).encode('utf-8'))
# Conservar atribución, URL y sumas sin conectar el juego a ningún servicio.
save(dest/'Procedencia.json', (src/'Procedencia.json').read_bytes())
if not '+DirectoriesToAlwaysStageAsUFS=(Path="Historia")' in (root/'Config/DefaultGame.ini').read_text(encoding='utf-8'):
    raise ValueError('No consta el directorio UFS Historia')
print('50 OK  Fuero · tres JPEG originales de la UVa con SHA-256, 4 pasajes, 8 zonas y fuente local de dominio público.')
