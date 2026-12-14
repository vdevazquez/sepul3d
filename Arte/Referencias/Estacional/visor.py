"""Retiene solo las mediciones necesarias para abrir la lámina local sin servidor."""
from pathlib import Path
import json
aqui=Path(__file__).parent.resolve()
leer=lambda p:json.loads((aqui/p).read_text(encoding="utf-8"))
m=leer('Lectura.json')
c=leer('Control.json')['controles']
info=[]
for p,q in zip(m['piezas'],c):
    assert p['id']==q['id'] and p['seleccion']
    info.append(dict(id=p['id'],p=p['esquinas_xy_m'],e=p['cuspide_xyz_m'][:2],
        vuelta=q['muestras'],n=q['bajo_lona'],pie=q['distancia_pie_al_banco_m'],
        banco=q['cercano'],h=q['menor_cota_libre_tela_m'],area=q['area_planta_m2'],
        claros=[r['ventanas'][len(info)]['claros']for r in m['control_radiometrico']],
        px=m['control_radiometrico'][0]['ventanas'][len(info)]['pixeles']))
bancos=[q['puntos']for q in leer('../mobiliario_moviles.json')[2:4]]
plantilla=(aqui/'plantilla.txt').read_text(encoding='utf-8')
datos=json.dumps(dict(piezas=info,bancos=bancos),ensure_ascii=False,separators=(',',':'))
(aqui/'Terraza.html').write_text(plantilla.replace('%%DATOS%%',datos),encoding='utf-8')
