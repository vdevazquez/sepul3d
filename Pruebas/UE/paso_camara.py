"""Coteja los 18 cruces cortos y sus variantes de movimiento reducido.
Lee las salidas geométricas de vision.cpp. No inicia el motor.
"""
from pathlib import Path
import csv
import hashlib
import io
import itertools
import math
import sys

raiz=Path(__file__).resolve().parents[2]
carpeta=Path(__file__).parent
texto=(carpeta/'Vision.txt').read_text(encoding='utf-8')
for nombre in ('Maqueta','Suelo2025','Borde','Ensayos','Figuras','Movimientos','Puntos'):
    archivo=raiz/'Content'/'Datos'/f'{nombre}.spl'
    with archivo.open('rb') as f:
        sha=hashlib.sha256()
        for bloque in iter(lambda: f.read(1048576), b''):
            sha.update(bloque)
    assert sha.hexdigest()+'  Content/Datos/'+archivo.name in texto, 'Repetir medir.sh, ha cambiado '+archivo.name

encuentros=[l.split() for l in texto.splitlines() if l.startswith('   Encuentro ')]
assert {(p[1],p[3]) for p in encuentros}=={('30','normal'),('60','normal'),('60','reducido'),('120','normal')}
assert len(encuentros)==4
ensayos=0
for p in encuentros:
    d=dict(t.split('=',1) for t in p[4:])
    assert all(int(d[k])==0 for k in ('choques','cortes','oculta','cara_fig','pecho_fig'))
    assert float(d['salto'])*int(p[1])<1260. and float(d['pie_grados'])>3.9
    assert abs(int(d['n'])-10.5*int(p[1]))<=2
    ensayos+=int(d['n'])
print(f'95 OK  Encuentros con la mula en la guía del Trigo. {ensayos} pasos en cuatro variantes. Sin interposición de cara o pecho.')
lineas=[l for l in texto.splitlines() if l.startswith('Paso ')]
assert len(lineas)==36,'Faltan cruces de control'
matriz=set(itertools.product(('ida','vuelta'),(0,1,2),(30,60,120),('normal','reducido')))
cabecera='sentido sacos hz movimiento muestras brazo_min_m cambio_brazo_max_m salto_espacial_max_m ojo_min_m ojo_max_m ojo_mula_xy_min_m pk_ojo_mula_m ojo_mula_z_min_m margen_vertical_min_grados pk_margen_m proximidad_muestras altura_sobre_mula_m margen_vertical_malla_m distancia_testera_m oculta_mula cortes_pie choques_ojo cara_capsula pecho_capsula cara_malla pecho_malla'
tabla=io.StringIO()
csv_t=csv.writer(tabla,delimiter=';',lineterminator='\n')
csv_t.writerow(cabecera.split())
total=0
proximas=0
minimas=[]
for l in lineas:
    inicio,dirn,carga,hz,unidad,modo,*campos=l.split()
    assert inicio=='Paso' and unidad=='Hz' and carga.startswith('carga=')
    clave=(dirn,int(carga.split('=')[1]),int(hz),modo)
    assert clave in matriz,clave
    matriz.remove(clave)
    assert [q.split('=')[0] for q in campos]==('n brazo variacion salto altura ojo_mula_xy pk ojo_mula_z '
        'pie_grados pk proxima altura_cerca vertical_cerca cabeza_cerca oculta cortes choques cara pecho cara_fig pecho_fig').split()
    n,brazo,cambio,salto,h,xy,pk,z,pie,lugar,cerca,altura,vertical,cabeza,*fallos=(q.split('=')[1] for q in campos)
    bajo,alto=map(float,h.split('/'))
    assert int(n)>8*int(hz) and 0<bajo<alto and float(xy)>0 and float(pie)>0,clave
    assert 161<=float(pk)<=177 and 161<=float(lugar)<=177
    assert not any(map(int,fallos)),l
    # Un brazo que se pliega de golpe en la jamba puede dejar libres los dos rayos.
    # La serie de referencia de Azogue admite 12, 6 o 3 cm por cuadro según la frecuencia.
    assert float(salto)*int(hz)<=360.,l
    medidas=[round(float(x)*.01,5) for x in (brazo,cambio,salto,bajo,alto,xy)]
    assert all(map(math.isfinite,medidas)) and math.isfinite(float(z))
    extras=[round(float(x)*.01,5) for x in (altura,vertical,cabeza)]
    assert int(cerca)<=int(n)
    if int(cerca):
        assert float(xy)<=128 and float(altura)>=212 and float(cabeza)>=74 and float(vertical)>0,clave
        proximas+=int(cerca)
        minimas.append(extras)
    else:
        assert float(xy)>=128 and not any(extras)
    csv_t.writerow([*clave,n,*medidas,pk,round(float(z)*.01,5),pie,lugar,cerca,*extras,*fallos])
    total+=int(n)
assert not matriz and proximas>0
f=carpeta/'CamaraAzogue.csv'
if '--comprobar' in sys.argv:
    assert f.read_text(encoding='utf-8-sig')==tabla.getvalue(),'Actualizar CamaraAzogue.csv con paso_camara.py'
else:
    f.write_bytes(tabla.getvalue().encode('utf-8'))
print(f'55 OK  Mula a menos de 1,28 m en planta · {proximas} poses. Altura mínima sobre el apoyo {min(x[0] for x in minimas)} m, margen sobre la parte más alta {min(x[1] for x in minimas)} m y distancia a la testera {min(x[2] for x in minimas)} m. Sin ocultaciones.')
print(f'49 OK  Cámara del Azogue · 36 series con {total} muestras entre PK 161 y 177. Dos visuales por muestra, sin corte de la mula ni de los sacos animados.')
