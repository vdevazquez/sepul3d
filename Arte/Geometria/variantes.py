"""Contratos de lectura de los lotes que conservan una versión histórica completa."""
from pathlib import Path
import json,hashlib
raiz=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def fuente(nombre,directorio=None,huella=None):
    """Ruta sin extensión. Los modelos cargados en el estudio conservan su clave lógica."""
    if nombre=='Salvador':
        carpeta=raiz.parent/'Subida/Poniente'
        d=json.loads((carpeta/'Entrega_H06.json').read_text(encoding='utf-8'))
        original=raiz.parent/'Referencias/Salvador_ensayo'
        nueva=carpeta/'Salvador_H06'
        assert sha(original.with_suffix('.glb'))==d['sha256_original']
        if huella==d['sha256_original']:return original  # Contrastes históricos de H05.
        assert sha(nueva.with_suffix('.glb'))==d['sha256']
        assert sha(nueva.with_suffix('.blend'))==d['sha256_blend']
        assert sha(raiz.parent/'Referencias/mobiliario_salvador.json')==d['sha256_pilar']
        return nueva
    if directorio is None:
        p,=raiz.parent.glob('*/'+nombre+'_ensayo.glb')
        return p.with_suffix('')
    return Path(directorio)/(nombre+'_ensayo')

def prefijos(nombre):
    if nombre=='Salvador':return ('Templo de referencia · ','A Poniente · lectura del hierro · ','C · Fábrica junto al vano de poniente')
    return (nombre+'_ensayo · ',nombre+'_estudio · ')

def normalizar(nombre,objeto):
    """Conserva las etiquetas del conjunto tras cotejar la transformación con la biblioteca fuente."""
    etiqueta=objeto.split('.')[0]
    if nombre=='Salvador':
        if etiqueta.startswith('Templo de referencia · '):material=etiqueta.split(' · ',1)[1]
        elif etiqueta.startswith('A Poniente · '):material='Hierro de poniente'
        elif etiqueta.startswith('C · '):material='Fábrica de poniente'
        else:raise ValueError(etiqueta)
        return 'Salvador_ensayo · '+material
    return etiqueta.replace(nombre+'_estudio · ',nombre+'_ensayo · ')
