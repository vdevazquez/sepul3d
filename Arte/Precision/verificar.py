"""Verifica productos locales. No descarga LAZ, no altera archivos."""
import csv, json, statistics, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

D=Path(__file__).resolve().parent
def filas(n):
    with (D/n).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter=';'))
def leer(n):
    return json.loads((D/n).read_text(encoding='utf-8'))
def cifra(v):return round(float(v),3)
def validar():
    resumen=leer('Resumen.json')
    teselas=leer('Teselas_2025.json')
    assert len(teselas)==4 and len(set(t['sha256'] for t in teselas))==4
    assert sum(t['registros'] for t in teselas)==31126700
    assert sum(t['bytes'] for t in teselas)==249812724
    assert all(t['registros']==sum(t['clases']) and all(f.startswith('2025-09-13') for f in t['fechas_utc']) for t in teselas)
    assert sum(t['recorte'] for t in teselas)==sum(resumen['clases'])==resumen['registros']==19049098
    print('4 teselas, fecha GPS, clases y recuentos correctos.')
    rasante=filas('Contraste_rasante.csv')
    for eje,meta in resumen['perfiles'].items():
        puntos=[v for v in rasante if v['tramo']==eje]
        assert len(puntos)==meta['muestras']
        assert np.all(np.diff([float(p['distancia_eje_m']) for p in puntos])>0)
        dif=[]
        for p in puntos:
            assert bool(p['p50_m'])==(int(p['n_radio_075'])>=3 and float(p['distancia_retorno_clase_2_m'])<=.60)
            if p['p50_m']:
                assert float(p['p05_m'])<=float(p['p50_m'])<=float(p['p95_m'])
                delta=float(p['delta_p50_MDT05_m'])
                assert abs(float(p['p50_m'])-float(p['MDT05_m'])-delta)<.00101
                dif.append(abs(delta))
        assert len(dif)==meta['con_apoyo_local']==leer('Comparacion_2m.json')[eje]['n']
        assert cifra(statistics.median(dif))==meta['delta_absoluto_mediano_m']
        assert cifra(np.percentile(dif,95))==meta['delta_absoluto_p95_m']
        assert cifra(max(dif))==meta['delta_absoluto_max_m']
        faltan=[float(v['distancia_eje_m']) for v in puntos if not v['p50_m']]
        assert faltan==(list(np.arange(163.50,169.25,.25)) if eje=='Inicio' else [0,.25,.5,20.])
        print(f'{eje}, {len(dif)} de {len(puntos)} con apoyo. Huecos y discrepancias verificados.')
    partes=filas('Edificacion_2025.csv')
    meta=resumen['edificios']
    assert len(partes)==meta['partes']
    assert all(i['parte']==f'Parte_{n:04d}' for n,i in enumerate(partes))
    assert sum(bool(p['p50_m']) for p in partes)==meta['con_clase_6']
    dif=[float(p['delta_p50_maqueta_m']) for p in partes if int(p['n_interior_035'])>=12]
    assert len(dif)==meta['con_12_o_mas_en_nucleo']
    assert sum(abs(e)>3 for e in dif)==meta['mas_de_3m_en_nucleo']
    assert cifra(np.median(np.abs(dif)))==meta['absoluta_p50_maqueta_mediana_m']
    print(f'{len(partes)} identificadores consecutivos, {len(dif)} con núcleo. Diferencias verificadas.')
    for nombre,campo in [('Suelo_observado_050.tif','con_suelo'),('Superficie_observada_050.tif','con_superficie')]:
        p=D/nombre
        md=json.loads(subprocess.check_output(['gdalinfo','-json',str(p)]))
        assert md['geoTransform']==[436500,.5,0,4572800,0,-.5]
        assert '25830' in md['coordinateSystem']['wkt']
        assert md['bands'][0]['noDataValue']==-9999 and md['size']==[3000,3000]
        with Image.open(p) as im: a=np.asarray(im)
        assert np.isfinite(a).all() and (a!=-9999).sum()==resumen['raster'][campo]
        print(f'{nombre} verificado. Extensión, EPSG, celdas y vacíos correctos.')
    for nombre in ['Perfiles.png','Azogue.png']:
        with Image.open(D/nombre) as im:im.verify()
    print('Ambas láminas se abren correctamente.')
if __name__=='__main__':
    validar()
