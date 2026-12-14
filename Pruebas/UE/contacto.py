"""Datos para el ensayo de marcha en planta. No modifica el mundo ni el contrato de salva."""
from pathlib import Path
import math
import csv
import sys
sys.dont_write_bytecode=True
from implantacion import huellas, vuelo, datos, leer

# Paredes, obstáculos, personas quietas y escaleras. El C++ trabaja en cm, norte antes que este.
def tramo(id,tipo,a,b=None,r=0.):
    if b is None: b=a
    print(id,tipo,a[1]*100.,a[0]*100.,b[1]*100.,b[0]*100.,r*100.)

# Dos bancos junto a la casa consistorial y los objetos exentos de las plazas.
moviles={f['parte'] for f in leer(datos/'Ensayos.json')['fuentes'] if f.get('archivo','').endswith('Moviles_ensayo.glb')}
control={10003,10004}
control.update(10007+i for i,m in enumerate(leer(datos/'mobiliario_lotes.json')) if m['lote'] in moviles)
for n,pols in huellas:
    for pol in pols:
        for a,b in zip(pol,pol[1:]+pol[:1]):
            tramo('D'+str(n),'b' if n in control else 'f',a,b)
for o in vuelo:
    if o['conflicto']:continue
    if o['tipo']=='vehiculo':
        u=math.radians(o['azimut'])
        s,c=math.sin(u),math.cos(u)
        l,w=o['largo']*.5,o['ancho']*.5
        p=[[o['x']+a*s+b*c,o['y']+a*c-b*s] for a,b in [(l,w),(l,-w),(-l,-w),(-l,w)]]
        for a,b in zip(p,p[1:]+p[:1]): tramo(o['id'],'f',a,b)
    else:tramo(o['id'],'f',[o['x'],o['y']],r=.195)
for nombre,p in leer(datos/'EjesOSM.json'):
    if nombre in ('292739224','32451203','32451172','31729919'):continue
    for a,b in zip(p,p[1:]):tramo(nombre,'e',a,b,1.05)
with Path(__file__).with_name('implantacion.csv').open(encoding='utf-8') as f:
    for o in csv.DictReader(f,delimiter=';'):
        n=o['objeto']
        r=float(o['radio_ensayo_m'])
        if n in ('grano','huellas'):
            tramo(n,'i',[float(o['este_local_m']),float(o['norte_local_m'])])
        if r==0 or n in ('mula','elvira') or n.startswith('reunida_'):continue
        tramo(n,'q' if n.startswith('fila_') and int(n[5:])>3 else 'a',[float(o['este_local_m']),float(o['norte_local_m'])],r=r)
