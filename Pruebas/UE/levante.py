"""Geometría local de la recuperación de partidas en el costado oriental."""
from pathlib import Path
import json,math,hashlib,sys

raiz=Path(__file__).resolve().parents[2]
fuentes=raiz/'Arte/Subida/Frentes/Bordes/Pavimento/AccesoEste'
destino=raiz/'Source/Sepulveda/Nucleo/Levante.inl'
def leer(nombre):
    p=fuentes/nombre
    return json.loads(p.read_text(encoding='utf-8')), hashlib.sha256(p.read_bytes()).hexdigest()
def distancia(a,b,q):
    x,y=b[0]-a[0],b[1]-a[1]
    i,j=q[0]-a[0],q[1]-a[1]
    escala=max(0,min(1,(i*x+j*y)/(x*x+y*y)))
    return math.hypot(i-escala*x,j-escala*y)
def segmentos(poligono):
    for a,b in zip(poligono,poligono[1:]+poligono[:1]):
        assert a!=b
        yield a,b
def libre(q,anillo,radio):
    cerca=False
    for a,b in segmentos(anillo):
        if distancia(a,b,q)<radio:return False
        if (a[1]>q[1])!=(b[1]>q[1]) and q[0]<a[0]+(b[0]-a[0])*(q[1]-a[1])/(b[1]-a[1]):
            cerca=not cerca
    return not cerca
def cpp(q):
    assert len(q)==2 and all(math.isfinite(x) and abs(x)<153 for x in q)
    return '{'+f'{100*q[1]:.9f},{100*q[0]:.9f},0.'+'}'

def producir():
    r,hr=leer('Reserva_estudio.json')
    s,hs=leer('Sitios_levante.json')
    frente,reserva=r['frente_xy'],r['reserva_xy']
    assert len(frente)>=4 and len(reserva)>=4
    assert len(s['p'])>=40 and len(s['m'])>=40 and len(s['previos'])>=2
    for nominal,pol in [(r['area_frente'],frente),(r['area_reserva'],reserva)]:
        area=.5*abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in segmentos(pol)))
        assert abs(area-nominal)<.00001
    marcas=['// Generado por Pruebas/UE/levante.py. Norte, este y altura en cm.',
            '// Reserva '+hr,'// Sitios '+hs]
    for nombre,lista in [('Reserva',reserva),('Frente',frente),('Peatones',s['p']),('Bestias',s['m'])]:
        marcas.append(f'inline constexpr P {nombre}[]='+'{')
        marcas.extend('    '+cpp(a)+',' for a in lista)
        marcas.append('};')
    extremos=list(zip(*reserva))
    marcas.extend(['inline constexpr P Minimo='+cpp(list(map(min,extremos)))+';',
                   'inline constexpr P Maximo='+cpp(list(map(max,extremos)))+';',
                   'inline constexpr Tramo Previos[]={'])
    n=0
    rangos=[]
    for anillo in s['previos']:
        puntos=list(zip(*anillo))
        rangos.append('    {'+str(n)+','+str(len(anillo))+','+cpp(list(map(min,puntos)))+','+cpp(list(map(max,puntos)))+'},')
        for a,b in segmentos(anillo):
            marcas.append('    {'+cpp(a)+','+cpp(b)+'},')
            n+=1
    marcas.extend(['};','inline constexpr Anillo DestinosAnteriores[]={',*rangos,'};'])
    for k,radio in [('p',.275),('m',.57)]:
        for q in s[k]:
            assert libre(q,frente,radio-.0005) and libre(q,reserva,0)
            assert all(libre(q,pol,radio-.0005) for pol in s['previos']),q
    print(f'116 OK  Levante · {len(s["p"])} lugares de Elvira, {len(s["m"])} de la mula y {n} aristas previas.')
    return '\n'.join(marcas)+'\n'

if __name__=='__main__':
    salida=producir()
    if '--comprobar' in sys.argv:assert salida==destino.read_text(encoding='utf-8')
    elif '--ensayo' not in sys.argv:destino.write_text(salida,encoding='utf-8')
