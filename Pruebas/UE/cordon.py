"""Posiciones de reposo de las guías del ramal. No modifica las mallas."""
from pathlib import Path
import argparse
import hashlib
import json

base=Path(__file__).resolve().parents[2]
salida=base/'Source/Sepulveda/Nucleo/Cordon.inl'
opciones=argparse.ArgumentParser()
opciones.add_argument('--comprobar',action='store_true')
arg=opciones.parse_args()
def archivo(nombre):return base/'Pruebas'/'Figuras'/'GLB'/f'{nombre}.json'
origen=['elvira','mula']
datos=[json.loads(archivo(n).read_text())['partes'] for n in origen]
assert [datos[0][i]['nombre'] for i in [3,5]]==['Antebrazo y mano']*2
assert [datos[1][i]['nombre'] for i in [5,11]]==['Brazuelo']*2
def posicion(quien,i,x,y,z):
    m=datos[quien][i]['base']
    xyz=[m[k]*x+m[k+4]*y+m[k+8]*z+m[k+12] for k in range(3)]
    return '{'+','.join(f'{100*v:.9f}' for v in [-xyz[2],xyz[0],xyz[1]])+'}'
cadenas=['// Se regenera con Pruebas/UE/cordon.py. Coordenadas NEU en centímetros.']
for n in origen:
    cadenas.append('// '+n+'.json '+hashlib.sha256(archivo(n).read_bytes()).hexdigest())
cadenas.append('inline constexpr Punto Palma='+posicion(0,3,-.112,-.336,-.042)+';')
cadenas.append('inline constexpr Tope Topes[]={')
def tope(quien,i,x,y,z,radio,inferior,superior,saco=0):
    punto=posicion(quien,i,x,y,z)
    cadenas.append(f'    {{{quien},{i},{saco},{punto},{radio*100:g},{inferior*100:g},{superior*100:g}}},')
# Orígenes de PrototipoWeb/ramal.js. La pose ANM1 transforma cada centro.
tope(0,0,0,0,0,.284,-.88,.7)
tope(0,0,.206,.122,0,.143,-.33,.34)
tope(0,3,0,-.095,0,.106,-.139,.306)
tope(0,3,0,-.221,0,.095,-.096,.194)
tope(0,5,0,-.062,0,.113,-.133,.256)
tope(0,5,0,-.2,0,.087,-.137,.101)
tope(0,5,0,-.291,0,.071,-.08,.122)
tope(1,0,0,1.03,-.465,.345,-.98,.395)
tope(1,0,0,1.03,.459,.363,-1.01,.39)
tope(1,0,0,1.03,0,.412,-.855,.52)
tope(1,0,0,1.14,-.696,.21,-.342,.475)
for k in [-1,1]:tope(1,0,k*.355,1.06,.024,.306,-.39,.415,1 if k<0 else 2)
for i in [5,11]:tope(1,i,0,-.187,0,.169,-.268,.26)
texto='\n'.join(cadenas+['};',''])
if arg.comprobar:
    assert salida.read_text()==texto,'Revisar anclajes de Elvira o la mula'
else:
    salida.write_text(texto)
print('   Ramal · coordenadas de palma y 15 guías de posturas en centímetros.')
