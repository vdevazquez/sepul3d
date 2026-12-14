"""Revisión estática de las ayudas. No interpreta eventos de Enhanced Input."""
from pathlib import Path
import configparser
import re
root=Path(__file__).resolve().parents[2]
src=root/'Source/Sepulveda'
ini=configparser.ConfigParser(interpolation=None)
ini.optionxform=str
texto=(root/'Config/DefaultGame.ini').read_text(encoding='utf-8-sig')
ini.read_string(texto[texto.index('[Sepulveda.Teclas]'):])
valores=dict(ini['Sepulveda.Teclas'])
control=(src/'Elvira.cpp').read_text(encoding='utf-8')
hud=(src/'Interfaz.cpp').read_text(encoding='utf-8')
acciones=set(re.findall(r'(?:Boton|Clave)\(TEXT\("([A-Za-z]+)"',control))
for eje in ('Avance','Lateral'):
    assert f'Eje(TEXT("{eje}")' in control
    acciones.update((eje,eje+'Negativo'))
assert acciones==set(valores),acciones.symmetric_difference(valores)
rotulos=[]
for bloque in (control,hud,(src/'Fuero.cpp').read_text(encoding='utf-8')):
    for t in re.findall(r'TEXT\("([^"\n]*)"\)',bloque):
        if '{' in t and t not in ('{','{%s}'):
            rotulos.append(t)
claves=[nombre for t in rotulos for nombre in re.findall(r'\{([A-Za-z]+)\}',t)]
assert set(claves)==acciones,set(claves).symmetric_difference(acciones)
# Las direcciones geográficas no cambian al asignar Interactuar o AvanceNegativo.
assert 'Delta.X>0?TEXT("N"):TEXT("S")' in hud and 'Delta.Y>0?TEXT("E"):TEXT("O")' in hud
for mapa in (valores,dict(zip(sorted(acciones),reversed(sorted(valores.values()))))):
    for s in rotulos:
        for clave,valor in mapa.items():
            s=s.replace('{'+clave+'}',valor)
        assert not ('{' in s or '}' in s),s
print(f'47 OK  Ayuda de teclado · {len(valores)} asignaciones, {len(claves)} referencias cotejadas en textos. Sin motor.')
