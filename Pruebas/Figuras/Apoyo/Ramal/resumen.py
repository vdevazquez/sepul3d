"""Contrasta geometría, fotogramas de WebGL y acciones del ramal en los registros."""
from pathlib import Path
import hashlib,json,math,os
D=Path(__file__).resolve().parent
def leer(n):
    return json.loads((D/(n+'.json')).read_text(encoding='utf-8'))
def sha(p):
    return hashlib.sha256((D/p).read_bytes()).hexdigest()
def serie(nombre,excepciones={}):
    prueba=leer(nombre)
    for k,v in firmas.items():
        assert prueba['firmas'][k]==excepciones.get(k,v),(nombre,k)
    return prueba['casos']
firmas=leer('despues')['firmas']
assert firmas['partida']==sha('../../../Mision/Partidas/05_Camino_del_Trigo.json')
a=serie('antes',{'motor':sha('motorPrevio.js.txt'),'escena':sha('escenaPrevia.js.txt')})
b=serie('despues')
c=serie('frecuencias')
s0=serie('salidaControl',{'figuras':sha('figurasPrevias.js.txt')})
s1=serie('salida')
p=serie('pendientes')['resumen']
i=serie('interrumpir')
t=serie('retomar')
t0=serie('tomaPrevia',{'motor':sha('motorToma.js.txt')})
assert all(q['trayectoria']==r['trayectoria'] for q,r in zip(t0,t,strict=True))
assert len(b)==len(a)==6 and len(c)==12 and len(s0)==len(s1)==30
assert len(i)==18 and len(t)==8
assert all(x['malla']>0 and x['cuerda']>0 and x['disco']>0 and x['vertical']>0 for x in b+c)
assert all(x['oculta']+x['dentro']+x['cruces']+x['encuadre'].get('intrusiones',0)==0 for x in b+c)
assert all(x['margen']>0 and x['lente']>.15 for x in b+c)
assert all(x['cascos']['deslizamientos']==0 for x in s1+t+b+c)
assert all(x['ramal']==x['atado'] and not x['ocultaAtada'] for x in t)
assert all(x['ok'] for q in t for x in q['acciones'])
assert all(x['peligro']==0 for x in i)
assert p['dinamica']==0 and p['libre']>.15
def cruzar(L,sentido):
    return next(x for x in L if x['sentido']==sentido and x['carga']==1 and x['hz']==60 and not x['gentle'])
def lectura(s):
    v,n=cruzar(a,s),cruzar(b,s)
    assert n==cruzar(c,s)
    assert n['encuadre']['cabeza']==0 and n['encuadre']['juntos']==0
    return dict(cuadros=n['muestras'],disco_m=[q['disco'] for q in (v,n)],
        saco_m=[q['Saco 2'] for q in (v,n)],mulaRetirada=[q['oculta'] for q in (v,n)],
        cabeza=[q['encuadre']['cabeza'] for q in (v,n)],torso=[q['encuadre']['torso'] for q in (v,n)],
        ambos=[q['encuadre']['juntos'] for q in (v,n)])
def arranque(x):
    return dict(cuadros=sum(q['muestras'] for q in x),ocultos=sum(q['oculta'] for q in x),
        deslizamientos=sum(q['cascos']['deslizamientos'] for q in x),deriva_m=max(q['cascos']['deriva'] for q in x),
        retroceso_m=max(q['retrocesoEnVuelo'] for q in x))
def seis(x):
    return dict(cuadros=sum(q['muestras'] for q in x),ocultos=sum(q['oculta'] for q in x),
        vertices=sum(q['vertices'] for q in x),aristas=sum(q['aristas'] for q in x),
        verticesInteriores=sum(q['dentro'] for q in x),cruces=sum(q['cruces'] for q in x),
        minimos_m={k:min(q[k] for q in x) for k in ['malla','disco','cuerpo','cuerda','vertical','lente']},
        saltoMaximo_m=max(q['saltoVista'] for q in x),reserva_px=min(q['margen'] for q in x))
resultado=dict(partida=firmas['partida'],nota='Los pares se leen en orden temporal, control seguido de revisión.',
    idaS2=lectura(1),vueltaS2=lectura(-1),seisPasadas=[seis(x) for x in [a,b]],
    frecuenciaS2=seis(c),arranques=[arranque(x) for x in [s0,s1]],
    suelta=dict(cuadros=sum(q['muestras'] for q in t),atados=sum(q['atado'] for q in t),
    acciones=sum(len(q['acciones']) for q in t),giroMaximo_grados=max(q['cambioRumbo'] for q in t),
    saltoMaximoOreja_m=max(q['puntaOreja'] for q in t),saltoMaximoCasco_m=max(q['cascos']['traslacion'] for q in t)),
    interrupcion=dict(inicio_m=max(q['inicio'] for q in i),salto_m=max(q['salto'] for q in i)),pendientes=p)
if not os.environ.get('SIN_FOTOS'):
    h=leer('Altura/datos')
    juegos=[leer(carpeta+'/datos') for carpeta in ['Control','Partida']]
    assert juegos[0]['archivo']!=juegos[1]['archivo']==h['archivo']
    assert all(q['partida']==firmas['partida'] for q in [h,*juegos])
    for n,q in zip(['Control','Partida'],juegos,strict=True):
        for escena in q['casos']:
            for f in escena['fotos']:
                assert sha(n+'/'+f['imagen'])==f['sha256']
    alturas={f['id']:f for f in h['medidas']}
    for f in h['medidas']:
        assert sha('Altura/'+f['imagen'])==f['sha256']
    assert not alturas['cercana']['visible']
    assert alturas['libre']['visible'] and not alturas['libre']['cabezaEnPlano']
    assert alturas['abierta']['visible'] and alturas['abierta']['cabezaEnPlano']
    assert all(alturas[n]['visible'] and alturas[n]['ramal'] and alturas[n]['cabezaEnPlano'] for n in ('ida_s2','vuelta_s2'))
    for escena,nombre in [('retomar','ida_s2'),('reunir','vuelta_s2')]:
        imagen=next(q['fotos'][0] for q in juegos[1]['casos'] if q['nombre']==escena)
        assert all(abs(a-b)<1e-6 for a,b in zip(imagen['camara'],alturas[nombre]['camara'],strict=True))
    for x in juegos[1]['casos']:
        if x['nombre'] in ['ida','vuelta','suave']:
            m=next(q for q in c if q['sentido']==x['sentido'] and q['gentle']==x['suave'] and q['hz']==60)
            assert m['muestras']==x['n'] and m['oculta']==x['oculta']
            assert math.isclose(x['fin'],m['fin'],abs_tol=1e-6)
        assert not x['oculta'] and all(q['mula'] and q['ramal'] for q in x['fotos'])
    resultado['web']={'control':juegos[0]['archivo'],'revision':juegos[1]['archivo'],
        'camaras':len(h['medidas'])+sum(len(e['fotos']) for q in juegos for e in q['casos'])}
    (D/'resumen.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(resultado,ensure_ascii=False,indent=2))
