"""Genera un índice compacto de tramos de fachada sin volver a guardar las huellas.
La identidad del anillo y la arista se verifica con la copia de Catastro del proyecto.
"""
from pathlib import Path
import math,csv,json,hashlib
raiz=Path(__file__).resolve().parents[1]
g=raiz/'Arte/Geometria'
web=raiz/'PrototipoWeb'
def tabla(k):
    with (g/(k+'.csv')).open(encoding='utf-8-sig',newline='')as f:
        return list(csv.DictReader(f,delimiter=';'))
def abrir(k):return json.loads(Path(k).read_text(encoding='utf-8'))
def crear():
    partes=abrir(raiz/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
    vistas=[q['id'] for q in abrir(web/'vistas.json')]
    fotos={q['archivo']+'.jpg':q['id'] for q in abrir(web/'vistasFoto.json')}
    registro=tabla('Frentes')
    tomas={f['id']:f for f in tabla('Tomas')}
    lin={}
    for d in tabla('Visibilidad'):
        c=d['camara']
        if c in ('C48','C76'):continue
        assert c in vistas,c
        m=lin.setdefault(d['id'],[])
        if c not in m:m.append(c)
    nombres=sorted(set(f['via_candidata']for f in registro))
    estados=('pendiente','aproximado','verificado')
    puntos=[]
    campos='huecos_por_planta alero material color singulares foto_de_control fecha_foto licencia_foto discrepancias'.split()
    ids=set()
    for f in registro:
        id=f['id']
        assert id not in ids
        ids.add(id)
        i,j,h=map(int,id[1:].split('-'))
        pisos,anillos=partes[i]
        a=anillos[j];p,q=a[h],a[(h+1)%len(a)]
        assert math.isclose(math.dist(p,q),float(f['ancho_m']),abs_tol=.00051),id
        assert int(f['plantas_DGC'])==pisos
        d=[i,j,h,nombres.index(f['via_candidata']),estados.index(f['estado']),float(f['azimut_exterior_deg'])]
        def cm(a):return None if not f[a] else round(float(f[a])*100)-90000
        d.extend([cm('cota_inicial_MDT_m'),cm('cota_final_MDT_m')])
        if f['cota_ensayo2025_A_m'] or f['cota_ensayo2025_B_m']or f['foto_de_control']or id in tomas or id in lin:
            photo=[b for a,b in fotos.items() if a in f['foto_de_control']]
            cam=photo+lin.get(id,[])
            d.extend([cm('cota_ensayo2025_A_m'),cm('cota_ensayo2025_B_m'),cam])
            t=tomas.get(id)
            if t:
                for k,r in enumerate((p,q)):
                    assert abs(float(t['esquina_E'+str(k)])-437250-r[0])<.006
                    assert abs(float(t['esquina_N'+str(k)])-4572050-r[1])<.006
                d.append([round(float(t['E_control_sugerido'])*100)-43725000,
                          round(float(t['N_control_sugerido'])*100)-457205000,
                          float(t['azimut_cam_grados'])])
            else:d.append(None)
            if f['foto_de_control'] or f['estado']!='pendiente' or f['huecos_por_planta']!='pendiente':
                d.append([f[k]for k in campos])
        puntos.append(d)
    assert set(lin).issubset(ids) and set(tomas).issubset(ids)
    entrada={'vias':nombres,'estados':estados,'filas':puntos,
        'registro_sha256':hashlib.sha256((g/'Frentes.csv').read_bytes()).hexdigest()}
    (web/'registro.json').write_text(json.dumps(entrada,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    print(len(registro),'tramos y',len(tomas),'tomas de campo.',len(lin),'tramos con cámara de contraste.')
if __name__=='__main__':crear()
