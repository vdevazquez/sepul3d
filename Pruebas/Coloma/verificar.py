"""Contraste en disco de la cartografía, los folios y los dos HTML generados."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

D=Path(__file__).resolve().parent
A=D.parents[1]/'Arte/Coloma'
M=A/'Manuscrito'
sys.dont_write_bytecode=True
sys.path.insert(0,str(A))
sys.path.insert(0,str(M))
from compilar import web
from publicar import cargar

def leer(f):
    return json.loads(f.read_text(encoding='utf-8'))

def firma(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def area(p):
    # Producto cruzado en cm tras trasladar el origen, área en m² al final.
    assert p[0]==p[-1] and len(p)>=4
    q=[(round((x-435800)*100),round((y-4571200)*100))for x,y in p]
    assert all(0<=x<=235000 and 0<=y<=170000 for x,y in q)
    return abs(sum(x1*y2-x2*y1 for (x1,y1),(x2,y2) in zip(q,q[1:])))/2e4

def cartografia():
    agua=leer(A/'Agua_OSM.json')
    relieve=leer(A/'Relieve_MDT25.json')
    assert agua['epsg']==relieve['epsg']==25830
    assert agua['bbox']==relieve['bbox']==[435800,4571200,438150,4572900]
    assert firma(A/relieve['fuente'])==relieve['sha256']
    bandas=relieve['bandas']
    assert [b['min']for b in bandas]==list(range(900,1061,20))
    assert [b['max']for b in bandas]==list(range(920,1061,20))+[1075]
    superficie=sum(area(g[0])-sum(area(r) for r in g[1:]) for b in bandas for g in b['poligonos'])
    assert abs(superficie-2350*1700)<1
    capas=agua['capas']
    assert set(capas)=={'union','villa','picota','caslilla','duraton'}
    nodos=[capas[k]for k in ['union','villa','picota']]
    flujo=''.join(f"{n['lonlat'][0]} {n['lonlat'][1]}\n"for n in nodos)
    calc=subprocess.check_output(['gdaltransform','-s_srs','EPSG:4326','-t_srs','EPSG:25830'],input=flujo,text=True)
    for n,linea in zip(nodos,calc.splitlines(),strict=True):
        assert [round(float(z),3) for z in linea.split()[:2]]==n['en']
    def vertices(k):
        return {tuple(p)for s in capas[k]['segmentos'] for p in s}
    e,n=capas['union']['en']
    assert capas['union']['id']=='255618882'
    assert vertices('caslilla') & vertices('duraton')=={(e,n)}
    assert capas['caslilla']['segmentos'][-1][-1]==[e,n]
    assert round(436500-e,3)==359.427 and 4571300<n<4572800
    hitos=leer(A/'Hitos.json')
    assert [v['orden'] for v in hitos]==['1','2','2a','2b','3a','3b','4','4a']
    assert [v['capa']for v in hitos]==[None,'picota',None,None,'caslilla','duraton','union',None]
    return dict(superficie_m2=superficie,union_etrs89_30n=[e,n],union_local_en=[round(e-437250,3),round(n-4572050,3)],
                oeste_del_marco_m=round(436500-e,3),hitos=len(hitos),capas_actuales=list(capas))

def folios():
    ficha=cargar()
    assert ficha['derechos']=='Public Domain Mark 1.0'
    assert len(ficha['folios'])==3
    assert [(r['folio'],r['pagina'],r['objeto_pdf']) for r in ficha['folios']]==[('07r',17,48),('11r',25,72),('20v',44,129)]
    assert {k:(v['margen'],v['folio'])for k,v in ficha['articulos'].items()}=={
        '35':('35','07r'),'49':('49','11r'),'98':('97','20v'),'99':('98','20v')}
    for a in ficha['articulos'].values():
        f,=[r for r in ficha['folios'] if r['folio']==a['folio']]
        for tipo in ['zona','renglon']:
            x,y,w,h=a[tipo]
            assert x>=0 and y>=0 and x+w<=f['ancho'] and y+h<=f['alto']
    origen=(M/'Lector.html.in').read_text(encoding='utf-8')
    assert origen.replace('FOLIOS_EMBEBIDOS',json.dumps(ficha,ensure_ascii=False,separators=(',',':')))==(M/'Lector.html').read_text(encoding='utf-8')
    return dict(signatura=ficha['signatura'],folios=[f['folio']for f in ficha['folios']],pasajes=sorted(map(int,ficha['articulos'])))

def validacion():
    geo=cartografia()
    uv=folios()
    assert web()==(A/'Cuaderno.html').read_text(encoding='utf-8')
    lect=leer(D/'Lectura.json')
    assert lect['rutas']==len(lect['casos']) and lect['acciones_revalidadas']==sum(v[-1]for v in lect['casos'])
    assert len(lect['firma_mision'])==lect['partidas_leidas']==len(lect['entradas'])==10
    assert [i['alba']is not None for i in lect['entradas'].values()]==[False]*6+[True]*4
    assert list(lect['entradas'].values())[-1]['alba']==leer(A/'Albas.json')[-1]['base']
    for archivo,sha in lect['firmas'].items():
        if archivo in lect['firma_mision']:
            # El cotejo solo utiliza el objeto s. Cámara, geometría y posición se prueban aparte.
            estado=json.dumps(leer(D/archivo)['s'],ensure_ascii=False,separators=(',',':')).encode('utf-8')
            assert hashlib.sha256(estado).hexdigest()==lect['firma_mision'][archivo],archivo
            if firma(D/archivo)!=sha:
                print('Partida modificada fuera del estado de la misión',archivo)
        else:
            assert firma(D/archivo)==sha,archivo
    visor=leer(D/'Lector.json')
    prueba=leer(D/'Cuaderno.json')
    assert visor['lector']==firma(M/'Lector.html') and prueba['sha256']==firma(A/'Cuaderno.html')
    assert not (visor['errores']or visor['red']or prueba['errores']or prueba['red'])
    assert visor['elegidos']==[98,49,99]
    assert prueba['lecturas']==lect['entradas']
    mandos=leer(D/'Controles.json')
    assert mandos['despues']['sha256']==prueba['sha256'] and not mandos['errores']
    assert mandos['antes']['sha256']==leer(D/'Antecedente/Cuaderno.json')['sha256']
    assert mandos['antes']['pasos']==mandos['despues']['pasos']
    assert mandos['mando']['sin_venta']==mandos['mando']['en_espera']+['sol']
    assert mandos['mando']['venta'][-1]=='nuno'
    archivos=sorted(p for p in A.rglob('*') if p.is_file()and p.suffix not in ['.md','.pyc'])
    return dict(cartografia=geo,lector=uv,rutas=lect['rutas'],acciones=lect['acciones_revalidadas'],pruebas_navegador=len(prueba['casos']),mando=mandos['mando']['origen'],
                firmas={str(p.relative_to(A)):firma(p)for p in archivos})

if __name__=='__main__':
    informe=validacion()
    if '--guardar' in sys.argv:
        (D/'Integridad.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    else:
        assert informe==leer(D/'Integridad.json')
    print(informe['cartografia'],informe['lector'],informe['rutas'],'secuencias',informe['acciones'],'acciones',len(informe['firmas']),'archivos contrastados')
