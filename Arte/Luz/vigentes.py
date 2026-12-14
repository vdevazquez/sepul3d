"""Alcance de las sombras locales y los reflejos de fachada."""
from pathlib import Path

def mallas():
    arte=Path(__file__).resolve().parents[1]
    archivos=sorted(arte.glob('*/*_ensayo.glb'))
    # La versión anterior se conserva para los estudios de cámara.
    i=archivos.index(arte/'Referencias/Salvador_ensayo.glb')
    archivos[i]=arte/'Subida/Poniente/Salvador_H06.glb'
    if len({p.stem for p in archivos})!=len(archivos):raise ValueError('Nombre de lote duplicado')
    return archivos
