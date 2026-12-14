"""Cierre de El Salvador. Extrae solo la planta local que requiere migrar perfiles."""
from pathlib import Path
import math
import hashlib
import json
import sys

raiz=Path(__file__).resolve().parents[2]
subida=raiz/'Arte/Subida'
original=raiz/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json'
destino=raiz/'Source/Sepulveda/Nucleo/Recinto.inl'

def datos(p):
    return json.loads(p.read_bytes())

def huella(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def convertir(p):
    return f'P{{{p[1]*100.:.8f},{p[0]*100.:.8f},0.}}'

def generar():
    bruto=subida/'Frentes/Bordes/Recinto.json'
    prismas=subida/datos(subida/'Cierre_ensayo.json')['mobiliario']
    puntos=datos(bruto)
    assert puntos['EPSG']==25830 and puntos['origen_local_m']==[437250,4572050,900]
    assert huella(prismas)==puntos['prismas_sha256']
    frente=puntos['frente_exterior']
    cara=puntos['cara_interior']
    tramos=datos(prismas)
    assert len(tramos)==48 and len(frente)==len(cara)==49
    anillo=puntos['cierre_bruto']
    inicio=anillo.index(frente[0])
    assert anillo[inicio:]+anillo[:inicio]==frente+cara[::-1]
    for i,p in enumerate(tramos):
        assert p['puntos']==frente[i:i+2]+cara[i:i+2][::-1]
        assert p['Zsuperior']>p['Zinferior'] and math.dist(frente[i],frente[i+1])>0.
    # Se incluyen las aristas catastrales que pueden cortar una trayectoria
    # de rescate dentro del ámbito. No se simplifican ni se recortan.
    oeste,sur,este,norte=puntos['limites_xy']
    margen=4.
    ancho=(oeste-margen,sur-margen,este+margen,norte+margen)
    limites=[]
    casas=set()
    for i,(_,anillos) in enumerate(datos(original)):
        for anillo in anillos:
            for a,b in zip(anillo,anillo[1:]+anillo[:1]):
                if max(a[0],b[0])<ancho[0] or min(a[0],b[0])>ancho[2]:continue
                if max(a[1],b[1])<ancho[1] or min(a[1],b[1])>ancho[3]:continue
                if math.dist(a,b)<.00001:continue
                limites.append((i,a,b))
                casas.add(i)
    assert {506,507}<=casas
    lineas=['// Generado por Pruebas/UE/recinto.py. Centímetros relativos, norte y este.',
            '// Derivado del Catastro 40227, edición 21/08/2026. Sin carácter oficial.',
            f'// Recinto.json SHA-256 {huella(bruto)}',f'// Volumenes_Catastro.json SHA-256 {huella(original)}',
            f'inline constexpr P Minimo={convertir([oeste,sur])},Maximo={convertir([este,norte])};',
            f'inline constexpr P Desde={convertir(ancho[:2])},Hasta={convertir(ancho[2:])};']
    for nombre,clave in [('Frente','frente_exterior'),('Bolsa','bolsa_segregada'),('Tapia','cierre_bruto')]:
        lineas.extend([f'inline constexpr P {nombre}[]={{']+[f'    {convertir(p)},' for p in puntos[clave]]+['};'])
    lineas.append('inline constexpr Tramo Parcelas[]={')
    lineas.extend('    {'+convertir(a)+','+convertir(b)+'}, // '+str(i) for i,a,b in limites)
    lineas.append('};')
    txt='\n'.join(lineas)+'\n'
    if '--comprobar' in sys.argv:
        assert destino.read_text(encoding='utf-8')==txt
    else:
        destino.write_text(txt,encoding='utf-8')
    print(f'72 OK  Tapia 0506 y 0507 · {len(tramos)} tramos y {len(limites)} aristas de {len(casas)} partes catastrales para comprobar la salida del recinto.')

if __name__=='__main__':
    generar()
